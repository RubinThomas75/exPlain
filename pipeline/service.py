"""Project store and the tools the MCP server exposes.

One project directory is the source of truth: brief, research, ideation,
the locked storyboard, versioned scenes, review notes, cuts, and metrics.
Rendering is a subprocess of the existing exporter, started per scene.
"""

import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

from explain.video_domains import check_storyboard

from pipeline.assets import register_asset as cache_asset
from pipeline.assets import stage_assets
from pipeline.catalog import list_components as discover_components
from pipeline.errors import PipelineError
from pipeline.io_util import append_jsonl, file_lock, read_json, write_json
from pipeline.render import (
    concat_videos,
    media_duration,
    write_contact_sheet,
    write_full_frames,
    write_preview,
)
from pipeline.review import gemini_scene_review, heuristic_fixes, scene_prompt
from pipeline.scene_html import modules_for, validate_scene_html, wrap_seek

REPO = Path(__file__).resolve().parents[1]
PROJECT_ID = re.compile(r"^[a-z][a-z0-9-]{0,48}$")
SCENE_ID = re.compile(r"^[a-z][a-z0-9_-]{0,40}$")
# clarity, motion, and visual decide the pick. faithfulness is a gate.
# sceneability is stored and is not part of deciding.
RUBRIC = ("clarity", "motion", "visual", "omissions", "order", "faithfulness", "sceneability")
DECIDING = ("clarity", "motion", "visual")
FAITHFULNESS_GATE = 3
STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "into", "onto", "over",
    "under", "then", "than", "its", "it's", "are", "was", "were", "has", "have",
    "but", "not", "you", "your", "one", "all", "out", "about", "just", "what",
}


def _slug(text):
    slug = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return slug[:40] or "item"


def _tokens(text):
    return {
        word for word in re.findall(r"[a-z0-9]+", str(text).lower())
        if len(word) > 2 and word not in STOPWORDS
    }


class Service:
    def __init__(self, root=None, repo=None):
        self.repo = Path(repo or REPO)
        self.root = Path(root or os.environ.get("EXPLAIN_PROJECTS") or (self.repo / "projects"))
        self.root.mkdir(parents=True, exist_ok=True)

    def _check_project_id(self, project_id):
        if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
            raise PipelineError("project_id must be lowercase letters, numbers, and hyphens.")

    def _check_scene_id(self, scene_id):
        if not isinstance(scene_id, str) or not SCENE_ID.fullmatch(scene_id):
            raise PipelineError("scene_id must be lowercase letters, numbers, hyphens, or underscores.")

    def _dir(self, project_id):
        self._check_project_id(project_id)
        path = self.root / project_id
        if not (path / "project.json").is_file():
            raise PipelineError(f"No project {project_id}.")
        return path

    def _event(self, project_dir, name, locked, **fields):
        payload = {"event": name, "t": time.time(), **fields}
        path = project_dir / "metrics" / "events.jsonl"
        if locked:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(payload) + "\n")
        else:
            append_jsonl(path, payload, project_dir / ".lock")

    def _count(self, project_dir, tool, locked):
        path = project_dir / "metrics" / "calls.json"
        if locked:
            data = read_json(path) if path.is_file() else {}
            data[tool] = int(data.get(tool, 0)) + 1
            write_json(path, data)
        else:
            from pipeline.io_util import bump_count
            bump_count(path, tool, project_dir / ".lock")

    def _storyboard(self, project_dir):
        path = project_dir / "storyboard.json"
        if not path.is_file():
            raise PipelineError("The storyboard is not locked yet.")
        return read_json(path)

    def _scene(self, storyboard, scene_id):
        for scene in storyboard.get("scenes") or []:
            if scene.get("id") == scene_id:
                return scene
        raise PipelineError(f"Scene {scene_id} is not in the locked storyboard.")

    def create_project(self, project_id, title):
        self._check_project_id(project_id)
        if not isinstance(title, str) or not title.strip():
            raise PipelineError("A project needs a title.")
        path = self.root / project_id
        if path.exists():
            raise PipelineError(f"Project {project_id} already exists.")
        path.mkdir(parents=True)
        with file_lock(path / ".lock"):
            write_json(path / "project.json", {"id": project_id, "title": title.strip(), "created": time.time()})
            self._event(path, "project_created", True, title=title.strip())
            self._count(path, "create_project", True)
        return {"project_id": project_id, "path": str(path)}

    def write_brief(self, project_id, question, audience, target_length_s, takeaway, research_source):
        path = self._dir(project_id)
        if research_source not in ("transcript", "online"):
            raise PipelineError("research_source must be transcript or online.")
        try:
            length = float(target_length_s)
        except (TypeError, ValueError) as error:
            raise PipelineError("target_length_s must be a number of seconds.") from error
        if length <= 0:
            raise PipelineError("target_length_s must be positive.")
        for label, value in (("question", question), ("audience", audience), ("takeaway", takeaway)):
            if not isinstance(value, str) or not value.strip():
                raise PipelineError(f"{label} must be text.")
        brief = {
            "question": question.strip(),
            "audience": audience.strip(),
            "target_length_s": length,
            "takeaway": takeaway.strip(),
            "research_source": research_source,
        }
        with file_lock(path / ".lock"):
            write_json(path / "brief.json", brief)
            self._event(path, "brief_written", True)
            self._count(path, "write_brief", True)
        return brief

    def add_research(self, project_id, angle, body, kind="angle", sources=None):
        path = self._dir(project_id)
        if kind not in ("angle", "summary"):
            raise PipelineError("kind must be angle or summary.")
        if not isinstance(angle, str) or not angle.strip():
            raise PipelineError("angle needs a name.")
        if not isinstance(body, str) or not body.strip():
            raise PipelineError("research body is empty.")
        header = f"# {angle.strip()}\n\n"
        if sources:
            header += "Sources: " + "; ".join(str(item) for item in sources) + "\n\n"
        text = header + body.strip() + "\n"
        with file_lock(path / ".lock"):
            if kind == "summary":
                destination = path / "research" / "summary.md"
            else:
                destination = path / "research" / "angles" / f"{_slug(angle)}.md"
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(text, encoding="utf-8")
            self._event(path, "research_added", True, kind=kind, angle=angle.strip())
            self._count(path, "add_research", True)
        return {"kind": kind, "path": str(destination)}

    def add_ideation_plan(self, project_id, plan):
        path = self._dir(project_id)
        plan = self._clean_plan(plan)
        with file_lock(path / ".lock"):
            if (path / "storyboard.lock.json").is_file():
                raise PipelineError("The storyboard is locked. Ideation plans stay as they were at the checkpoint.")
            destination = path / "ideation" / "plans" / f"{plan['id']}.json"
            if destination.exists():
                raise PipelineError(f"Plan {plan['id']} already exists.")
            write_json(destination, plan)
            self._event(path, "ideation_added", True, plan_id=plan["id"])
            self._count(path, "add_ideation_plan", True)
        return {"plan_id": plan["id"]}

    def _clean_plan(self, plan):
        if not isinstance(plan, dict):
            raise PipelineError("A plan must be an object.")
        required = ("id", "title", "angle", "key_ideas", "order", "leave_out", "central_visual")
        missing = [key for key in required if key not in plan]
        if missing:
            raise PipelineError("Plan is missing: " + ", ".join(missing))
        if not isinstance(plan["id"], str) or not SCENE_ID.fullmatch(plan["id"]):
            raise PipelineError("plan id must be a lowercase slug.")
        if not isinstance(plan["angle"], str) or not plan["angle"].strip():
            raise PipelineError("angle needs a short name for the approach. Any approach is allowed.")
        if not isinstance(plan["key_ideas"], list) or not plan["key_ideas"]:
            raise PipelineError("key_ideas must be a list, in the order the viewer meets them.")
        if not isinstance(plan["leave_out"], list):
            raise PipelineError("leave_out must be a list.")
        if not isinstance(plan["central_visual"], str) or not plan["central_visual"].strip():
            raise PipelineError("central_visual must say what the viewer sees and what changes.")
        if isinstance(plan["order"], list):
            if not plan["order"]:
                raise PipelineError("order must say how the explanation develops.")
        elif not isinstance(plan["order"], str) or not plan["order"].strip():
            raise PipelineError("order must say how the explanation develops.")
        return plan

    def score_ideation(self, project_id, scores, selected, rationale):
        path = self._dir(project_id)
        if (path / "storyboard.lock.json").is_file():
            raise PipelineError("The storyboard is locked. The ideation score stays at the checkpoint.")
        if not isinstance(rationale, str) or not rationale.strip():
            raise PipelineError("The judge needs a rationale for the pick.")
        plans = self._plans(path)
        if len(plans) < 2:
            raise PipelineError("Score ideation after at least two plans exist.")
        another_pass = selected in (None, "", "none")
        if not another_pass and selected not in plans:
            raise PipelineError(f"Selected plan {selected} does not exist. Use none to request another ideation pass.")
        if not isinstance(scores, list) or len(scores) < len(plans):
            raise PipelineError("Score every plan.")
        cleaned = []
        seen = set()
        for item in scores:
            if not isinstance(item, dict) or item.get("plan_id") not in plans:
                raise PipelineError("Each score needs the plan_id of an existing plan.")
            if item["plan_id"] in seen:
                raise PipelineError(f"Plan {item['plan_id']} was scored twice.")
            seen.add(item["plan_id"])
            row = {"plan_id": item["plan_id"], "note": str(item.get("note") or "")}
            for key in RUBRIC:
                try:
                    value = int(item[key])
                except (KeyError, TypeError, ValueError) as error:
                    raise PipelineError(f"Score {item['plan_id']}.{key} must be an integer from 1 to 5.") from error
                if not 1 <= value <= 5:
                    raise PipelineError(f"Score {item['plan_id']}.{key} must be from 1 to 5.")
                row[key] = value
            row["deciding"] = sum(row[key] for key in DECIDING)
            row["total"] = row["deciding"]
            cleaned.append(row)
        if seen != set(plans):
            raise PipelineError("Score every plan. Missing: " + ", ".join(sorted(set(plans) - seen)))
        if not another_pass:
            chosen = next(row for row in cleaned if row["plan_id"] == selected)
            if chosen["faithfulness"] < FAITHFULNESS_GATE:
                raise PipelineError(
                    "Faithfulness is a gate. A plan scored 1 or 2 has a wrong mechanism or a faked measurement and cannot be selected. "
                    "Pass selected as none to request another ideation pass."
                )
        payload = {
            "selected": None if another_pass else selected,
            "another_pass": another_pass,
            "rationale": rationale.strip(),
            "scores": cleaned,
            "rubric": list(RUBRIC),
            "deciding": list(DECIDING),
        }
        with file_lock(path / ".lock"):
            write_json(path / "ideation" / "scores.json", payload)
            self._event(path, "ideation_scored", True, selected=selected)
            self._count(path, "score_ideation", True)
        return {"selected": payload["selected"], "another_pass": another_pass, "scores": cleaned}

    def _plans(self, path):
        folder = path / "ideation" / "plans"
        if not folder.is_dir():
            return {}
        return {item.stem: read_json(item) for item in sorted(folder.glob("*.json"))}

    def lock_storyboard(self, project_id, storyboard):
        path = self._dir(project_id)
        with file_lock(path / ".lock"):
            if (path / "storyboard.lock.json").is_file():
                raise PipelineError("Storyboard is already locked. Use update_storyboard.")
            if not (path / "brief.json").is_file():
                raise PipelineError("Write the brief before locking.")
            if not (path / "research" / "summary.md").is_file():
                raise PipelineError("Write research/summary.md with add_research kind=summary before locking.")
            plans = self._plans(path)
            if len(plans) < 2:
                raise PipelineError("Add at least two ideation plans before locking.")
            scores_path = path / "ideation" / "scores.json"
            if not scores_path.is_file():
                raise PipelineError("Score the ideation plans before locking.")
            scores = read_json(scores_path)
            if not scores.get("selected"):
                raise PipelineError("The judge requested another ideation pass. Add a plan that can be selected before locking.")
            storyboard = self._validate_storyboard(storyboard, scores["selected"])
            flat = self._flat_plan(storyboard)
            errors = check_storyboard(flat)
            if errors:
                raise PipelineError("Domain check failed:\n- " + "\n- ".join(errors))
            brief = read_json(path / "brief.json")
            warnings = self._length_warnings(storyboard, brief)
            write_json(path / "storyboard.json", storyboard)
            write_json(path / "storyboard.lock.json", storyboard)
            asset_plan = self._asset_plan(storyboard)
            write_json(path / "assets" / "plan.json", {"assets": asset_plan})
            self._event(path, "storyboard_locked", True, scenes=len(storyboard["scenes"]))
            self._count(path, "lock_storyboard", True)
        return {
            "locked": True,
            "scenes": [scene["id"] for scene in storyboard["scenes"]],
            "selected_plan": scores["selected"],
            "asset_plan": asset_plan,
            "warnings": warnings,
        }

    def update_storyboard(self, project_id, patch):
        path = self._dir(project_id)
        if not isinstance(patch, dict):
            raise PipelineError("patch must be an object.")
        with file_lock(path / ".lock"):
            current = self._storyboard(path)
            updated = self._apply_patch(current, patch)
            scores = read_json(path / "ideation" / "scores.json")
            updated = self._validate_storyboard(updated, scores["selected"])
            errors = check_storyboard(self._flat_plan(updated))
            if errors:
                raise PipelineError("Domain check failed:\n- " + "\n- ".join(errors))
            write_json(path / "storyboard.json", updated)
            write_json(path / "assets" / "plan.json", {"assets": self._asset_plan(updated)})
            self._event(path, "storyboard_updated", True)
            self._count(path, "update_storyboard", True)
        return {"updated": True, "scenes": [scene["id"] for scene in updated["scenes"]]}

    def _apply_patch(self, current, patch):
        if "scenes" in patch and not isinstance(patch["scenes"], list):
            raise PipelineError("scenes patch must be a list of scene objects with ids.")
        updated = dict(current)
        for key, value in patch.items():
            if key == "scenes":
                continue
            updated[key] = value
        if "scenes" in patch:
            by_id = {scene["id"]: dict(scene) for scene in current["scenes"]}
            for item in patch["scenes"]:
                if not isinstance(item, dict) or item.get("id") not in by_id:
                    raise PipelineError("A scene patch must name an existing scene id. Add and remove are locked.")
                by_id[item["id"]].update(item)
            updated["scenes"] = [by_id[scene["id"]] for scene in current["scenes"]]
        return updated

    def _validate_storyboard(self, storyboard, selected):
        if not isinstance(storyboard, dict):
            raise PipelineError("The storyboard must be an object.")
        storyboard = dict(storyboard)
        storyboard["selected_plan"] = selected
        domain = storyboard.get("domain")
        if domain not in ("software", "product", "math", "biology"):
            raise PipelineError("domain must be software, product, math, or biology.")
        look = storyboard.get("visual_style")
        if not isinstance(look, dict):
            raise PipelineError("visual_style must lock camera, palette, typeface, and color_bind.")
        for key in ("camera", "palette", "typeface", "color_bind"):
            if key not in look:
                raise PipelineError(f"visual_style.{key} is required.")
        if look["camera"] not in ("locked", "move"):
            raise PipelineError("visual_style.camera must be locked or move.")
        if not isinstance(look["color_bind"], dict) or not look["color_bind"]:
            raise PipelineError("visual_style.color_bind maps each concept to one #rrggbb color.")
        for name, color in look["color_bind"].items():
            if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
                raise PipelineError(f"color_bind.{name} must be #rrggbb.")
        if "color_bind" not in storyboard:
            storyboard["color_bind"] = look["color_bind"]
        scenes = storyboard.get("scenes")
        if not isinstance(scenes, list) or len(scenes) < 2:
            raise PipelineError("Lock at least two scenes.")
        known = {
            item["id"] for item in discover_components(self.repo, domain=domain) if item["registered"]
        }
        seen = set()
        cleaned = []
        for scene in scenes:
            cleaned.append(self._clean_scene(scene, known, seen))
        storyboard["scenes"] = cleaned
        if "seed" not in storyboard:
            storyboard["seed"] = 1
        if not isinstance(storyboard["seed"], int):
            raise PipelineError("seed must be an integer.")
        storyboard.setdefault("voice", "af_heart")
        storyboard.setdefault("tts", "auto")
        default_palette = "product" if domain == "product" else "manim"
        storyboard.setdefault("palette", look.get("palette", default_palette))
        return storyboard

    def _clean_scene(self, scene, known, seen):
        if not isinstance(scene, dict):
            raise PipelineError("Each scene must be an object.")
        self._check_scene_id(scene.get("id", ""))
        if scene["id"] in seen:
            raise PipelineError(f"Duplicate scene id {scene['id']}.")
        seen.add(scene["id"])
        for key in ("purpose", "narration", "entry_state", "exit_state"):
            if not isinstance(scene.get(key), str) or not scene[key].strip():
                raise PipelineError(f"Scene {scene['id']} needs {key}.")
        try:
            duration = float(scene["duration_s"])
        except (KeyError, TypeError, ValueError) as error:
            raise PipelineError(f"Scene {scene['id']} needs duration_s in seconds.") from error
        if duration <= 0:
            raise PipelineError(f"Scene {scene['id']} duration_s must be positive.")
        approach = scene.get("approach", "component")
        if approach not in ("component", "custom", "generated", "anatomy"):
            raise PipelineError(f"Scene {scene['id']} approach must be component, custom, generated, or anatomy.")
        components = scene.get("components") or []
        if not isinstance(components, list):
            raise PipelineError(f"Scene {scene['id']} components must be a list of catalog ids.")
        unknown = [item for item in components if item not in known]
        if unknown:
            raise PipelineError(
                f"Scene {scene['id']} names unknown components: {', '.join(unknown)}. Call list_components."
            )
        assets = scene.get("assets") or []
        if approach == "generated" and not assets:
            raise PipelineError(f"Scene {scene['id']} is generated but lists no assets.")
        if approach == "component" and not components:
            raise PipelineError(f"Scene {scene['id']} needs catalog component ids, or approach custom.")
        beats = scene.get("beats")
        if not beats:
            beats = [{
                "id": scene["id"],
                "narration": scene["narration"],
                "takeaway": scene["purpose"],
                "components": components,
            }]
        cleaned_beats = []
        for beat in beats:
            if not isinstance(beat, dict) or not str(beat.get("narration") or "").strip():
                raise PipelineError(f"Scene {scene['id']} has a beat without narration.")
            item = dict(beat)
            item.setdefault("takeaway", scene["purpose"])
            item.setdefault("components", components)
            unknown_beat = [name for name in item["components"] if name not in known]
            if unknown_beat:
                raise PipelineError(
                    f"Scene {scene['id']} beat uses unknown components: {', '.join(unknown_beat)}."
                )
            cleaned_beats.append(item)
        scene = dict(scene)
        scene["duration_s"] = duration
        scene["beats"] = cleaned_beats
        scene["components"] = components
        scene["assets"] = assets
        scene["approach"] = approach
        return scene

    def _flat_plan(self, storyboard):
        flat = {key: value for key, value in storyboard.items() if key not in ("scenes", "visual_style")}
        beats = []
        for scene in storyboard["scenes"]:
            for beat in scene["beats"]:
                item = dict(beat)
                item["scene_id"] = scene["id"]
                item["approach"] = scene["approach"]
                beats.append(item)
        flat["beats"] = beats
        flat.setdefault("color_bind", storyboard["visual_style"]["color_bind"])
        return flat

    def _asset_plan(self, storyboard):
        plan = []
        for scene in storyboard["scenes"]:
            for asset in scene.get("assets") or []:
                plan.append({**asset, "scene_id": scene["id"]})
        return plan

    def _length_warnings(self, storyboard, brief):
        total = sum(scene["duration_s"] for scene in storyboard["scenes"])
        target = float(brief["target_length_s"])
        if abs(total - target) / target > 0.25:
            return [f"Planned scene durations add to {total:.0f}s. The brief asked for about {target:.0f}s."]
        return []

    def list_components(self, domain=None, query=None):
        items = discover_components(self.repo, domain=domain, query=query)
        return {"count": len(items), "components": items}

    def register_asset(self, project_id, prompt, seed, kind, source_path=None, label=None):
        path = self._dir(project_id)
        with file_lock(path / ".lock"):
            meta = cache_asset(path, prompt, seed, kind, source_path=source_path, label=label)
            self._count(path, "register_asset", True)
            self._event(path, "asset_registered", True, key=meta["key"], cached=meta["cached"], kind=kind)
        return meta

    def submit_scene(self, project_id, scene_id, html=None, seek_js=None, beats=None, assets=None, modules=None, anatomy_spec=None):
        return self._put_scene(project_id, scene_id, html, seek_js, beats, assets, modules, replace=False, anatomy_spec=anatomy_spec)

    def replace_scene(self, project_id, scene_id, html=None, seek_js=None, beats=None, assets=None, modules=None, anatomy_spec=None):
        return self._put_scene(project_id, scene_id, html, seek_js, beats, assets, modules, replace=True, anatomy_spec=anatomy_spec)

    def _put_scene(self, project_id, scene_id, html, seek_js, beats, assets, modules, replace, anatomy_spec=None):
        self._check_scene_id(scene_id)
        path = self._dir(project_id)
        with file_lock(path / ".lock"):
            storyboard = self._storyboard(path)
            scene = self._scene(storyboard, scene_id)
            plan = self._scene_plan(storyboard, scene, beats)
            spec = None
            if scene["approach"] == "anatomy":
                if html is not None or seek_js is not None or assets or modules or scene["assets"]:
                    raise PipelineError("Submit anatomy scenes with anatomy_spec and narration beats.")
                spec = self._anatomy_spec(scene, plan, anatomy_spec)
            else:
                if anatomy_spec is not None:
                    raise PipelineError("Set the storyboard scene approach to anatomy to use anatomy_spec.")
                document = self._scene_document(storyboard, scene, html, seek_js, modules)
            version = self._next_version(path, scene_id, replace)
            version_dir = path / "scenes" / scene_id / f"v{version:03d}"
            version_dir.mkdir(parents=True)
            refs = assets if assets is not None else scene.get("assets") or []
            if refs:
                described = stage_assets(path, refs, version_dir / "asset_stage")
                plan["assets"] = described
            else:
                plan["assets"] = []
            write_json(version_dir / "plan.json", plan)
            if spec is None:
                (version_dir / "scene.html").write_text(document, encoding="utf-8")
            else:
                write_json(version_dir / "anatomy.json", spec)
            job_id = "job-" + uuid.uuid4().hex[:12]
            meta = {
                "scene_id": scene_id,
                "version": version,
                "job_id": job_id,
                "status": "queued",
            }
            write_json(version_dir / "meta.json", meta)
            job = {
                "id": job_id,
                "kind": "render",
                "status": "queued",
                "project_id": project_id,
                "project_dir": str(path),
                "scene_id": scene_id,
                "version": version,
                "version_dir": str(version_dir),
                "created": time.time(),
                "started": None,
                "finished": None,
                "result": None,
                "error": None,
            }
            write_json(path / "jobs" / f"{job_id}.json", job)
            self._event(path, "scene_submitted" if not replace else "scene_replaced", True, scene_id=scene_id, version=version, job_id=job_id)
            self._count(path, "replace_scene" if replace else "submit_scene", True)
            job_path = path / "jobs" / f"{job_id}.json"
        self._spawn(job_path)
        return {"scene_id": scene_id, "version": version, "job_id": job_id, "status": "queued"}

    def _anatomy_spec(self, scene, plan, spec):
        from engines.biology.references import get_reference
        from engines.biology.spec import validate_spec

        if spec is None:
            spec = get_reference("entrance")["spec"]
            spec["shots"][0]["duration_s"] = scene["duration_s"]
        if not isinstance(spec, dict):
            raise PipelineError("anatomy_spec must be an object.")
        try:
            cleaned = validate_spec({
                "title": plan["title"],
                "style": "studio",
                **spec,
                "voice": plan["voice"],
                "tts": plan["tts"],
                "color_bind": {**plan["color_bind"], **(spec.get("color_bind") or {})},
            })
        except (TypeError, ValueError) as error:
            raise PipelineError(str(error)) from error
        if len(cleaned["shots"]) != len(plan["beats"]):
            raise PipelineError("Anatomy scenes need one narration beat per shot.")
        for shot, beat in zip(cleaned["shots"], plan["beats"]):
            shot["narration"] = beat["narration"]
        return cleaned

    def _scene_document(self, storyboard, scene, html, seek_js, modules):
        if html and seek_js:
            raise PipelineError("Pass html or seek_js, not both.")
        if seek_js:
            document = wrap_seek(seek_js, modules_for(storyboard["domain"], modules))
        elif html:
            document = validate_scene_html(html)
        else:
            raise PipelineError("submit a scene with html or seek_js.")
        return document

    def _scene_plan(self, storyboard, scene, beats):
        chosen = beats if beats is not None else scene["beats"]
        if not isinstance(chosen, list) or not chosen:
            raise PipelineError("A scene needs at least one beat.")
        for beat in chosen:
            if not isinstance(beat, dict) or not str(beat.get("narration") or "").strip():
                raise PipelineError("Every beat needs narration.")
        return {
            "title": storyboard.get("title", scene["id"]),
            "domain": storyboard["domain"],
            "palette": storyboard.get("palette", "manim"),
            "seed": storyboard.get("seed", 1),
            "voice": storyboard.get("voice", "af_heart"),
            "tts": storyboard.get("tts", "auto"),
            "color_bind": storyboard.get("color_bind") or storyboard["visual_style"]["color_bind"],
            "scene_id": scene["id"],
            "purpose": scene["purpose"],
            "entry_state": scene["entry_state"],
            "exit_state": scene["exit_state"],
            "beats": chosen,
        }

    def _next_version(self, path, scene_id, replace):
        folder = path / "scenes" / scene_id
        existing = sorted(folder.glob("v*")) if folder.is_dir() else []
        if not replace:
            if existing:
                raise PipelineError(f"Scene {scene_id} already has a version. Use replace_scene.")
            return 1
        if not existing:
            raise PipelineError(f"Scene {scene_id} has no version to replace. Use submit_scene.")
        numbers = []
        for item in existing:
            try:
                numbers.append(int(item.name[1:]))
            except ValueError:
                continue
        return (max(numbers) if numbers else 0) + 1

    def _spawn(self, job_path):
        log = Path(job_path).with_suffix(".log")
        log.parent.mkdir(parents=True, exist_ok=True)
        handle = log.open("ab")
        try:
            subprocess.Popen(
                [sys.executable, "-m", "pipeline.job_runner", str(job_path)],
                cwd=str(self.repo),
                env=os.environ.copy(),
                stdout=handle,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        finally:
            handle.close()

    def get_job_status(self, project_id, job_id, wait_s=0):
        path = self._dir(project_id)
        try:
            wait = float(wait_s or 0)
        except (TypeError, ValueError) as error:
            raise PipelineError("wait_s must be a number.") from error
        wait = max(0.0, min(wait, 600.0))
        deadline = time.time() + wait
        while True:
            job_path = path / "jobs" / f"{job_id}.json"
            if not job_path.is_file():
                raise PipelineError(f"No job {job_id}.")
            job = read_json(job_path)
            if job.get("status") in ("done", "error") or time.time() >= deadline:
                with file_lock(path / ".lock"):
                    self._count(path, "get_job_status", True)
                return job
            time.sleep(0.25)

    def _version_meta(self, path, scene_id, version):
        folder = path / "scenes" / scene_id
        if version is None:
            metas = []
            if folder.is_dir():
                for item in sorted(folder.glob("v*/meta.json")):
                    metas.append(read_json(item))
            done = [item for item in metas if item.get("status") == "done"]
            if not done:
                raise PipelineError(f"Scene {scene_id} has no finished render yet.")
            return done[-1]
        meta_path = folder / f"v{int(version):03d}" / "meta.json"
        if not meta_path.is_file():
            raise PipelineError(f"Scene {scene_id} has no version {version}.")
        return read_json(meta_path)

    def _prepare_preview(self, project_id, scene_id, version=None):
        path = self._dir(project_id)
        meta = self._version_meta(path, scene_id, version)
        if meta.get("status") != "done":
            return {"ready": False, "status": meta.get("status"), "job_id": meta.get("job_id"), "scene_id": scene_id}
        version_dir = path / "scenes" / scene_id / f"v{int(meta['version']):03d}"
        video = version_dir / "video.mp4"
        preview = version_dir / "preview.mp4"
        sheet = version_dir / "contact.jpg"
        if not preview.is_file():
            write_preview(video, preview)
        if not sheet.is_file():
            write_contact_sheet(video, sheet)
        return {
            "ready": True,
            "scene_id": scene_id,
            "version": meta["version"],
            "video": str(video),
            "preview": str(preview),
            "contact_sheet": str(sheet),
            "duration_s": meta.get("duration_s"),
        }

    def preview_scene(self, project_id, scene_id, version=None):
        preview = self._prepare_preview(project_id, scene_id, version)
        if preview.get("ready"):
            path = self._dir(project_id)
            with file_lock(path / ".lock"):
                self._count(path, "preview_scene", True)
        return preview

    def inspect_scene(self, project_id, scene_id, version=None, full_res=False, question=None):
        preview = self._prepare_preview(project_id, scene_id, version)
        if not preview.get("ready"):
            return preview
        path = self._dir(project_id)
        storyboard = self._storyboard(path)
        scene = self._scene(storyboard, scene_id)
        version_dir = path / "scenes" / scene_id / f"v{int(preview['version']):03d}"
        html = (version_dir / "scene.html").read_text(encoding="utf-8")
        duration = media_duration(version_dir / "video.mp4")
        fixes = heuristic_fixes(
            html, scene_id, preview["version"], duration, scene.get("duration_s"),
            storyboard.get("color_bind") or {},
        )
        judge = {"source": "heuristic"}
        prompt = scene_prompt(
            question or self._question(path),
            storyboard.get("domain", ""),
            scene_id,
            preview["version"],
            scene.get("purpose", ""),
            scene.get("narration", ""),
        )
        try:
            gemini = gemini_scene_review(version_dir / "preview.mp4", prompt)
        except Exception as error:  # noqa: BLE001 - the reviewer still gets the heuristic fixes
            gemini = None
            judge["gemini_error"] = str(error)
        if gemini:
            judge = {"source": "gemini", "model": gemini["model"], "text": gemini["text"]}
            payload = gemini.get("payload") or {}
            for item in payload.get("fixes") or []:
                if isinstance(item, dict) and item.get("change"):
                    item.setdefault("scene_id", scene_id)
                    item.setdefault("version", preview["version"])
                    fixes.append(item)
            if payload.get("scores"):
                judge["scores"] = payload["scores"]
        frames = []
        if full_res:
            frames = write_full_frames(version_dir / "video.mp4", version_dir / "full")
        with file_lock(path / ".lock"):
            self._count(path, "inspect_scene", True)
            self._event(path, "scene_inspected", True, scene_id=scene_id, version=preview["version"], fixes=len(fixes))
        return {
            **preview,
            "duration_s": duration,
            "target_s": scene.get("duration_s"),
            "entry_state": scene.get("entry_state"),
            "exit_state": scene.get("exit_state"),
            "fixes": fixes,
            "judge": judge,
            "full_res_frames": frames,
            "stability": "The exporter's rewind and hold check passed when this version rendered.",
        }

    def _question(self, path):
        brief = path / "brief.json"
        if brief.is_file():
            return read_json(brief).get("question", "")
        return ""

    def add_review_note(self, project_id, scene_id, version, body, fixes=None, author="reviewer"):
        path = self._dir(project_id)
        self._check_scene_id(scene_id)
        if not isinstance(body, str) or not body.strip():
            raise PipelineError("A review note needs a body.")
        if fixes is None:
            fixes = []
        if not isinstance(fixes, list):
            raise PipelineError("fixes must be a list.")
        cleaned = []
        for item in fixes:
            if not isinstance(item, dict) or not str(item.get("change") or "").strip():
                raise PipelineError("Each fix needs a change a builder can apply.")
            cleaned.append({
                "scene_id": item.get("scene_id", scene_id),
                "version": item.get("version", version),
                "problem": str(item.get("problem") or ""),
                "change": str(item["change"]).strip(),
                "criterion": str(item.get("criterion") or ""),
            })
        with file_lock(path / ".lock"):
            notes_path = path / "reviews" / "notes.jsonl"
            existing = []
            if notes_path.is_file():
                existing = [line for line in notes_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            note = {
                "id": len(existing) + 1,
                "scene_id": scene_id,
                "version": int(version),
                "author": author,
                "body": body.strip(),
                "fixes": cleaned,
                "t": time.time(),
            }
            notes_path.parent.mkdir(parents=True, exist_ok=True)
            with notes_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(note) + "\n")
            self._event(path, "review_note", True, scene_id=scene_id, version=int(version), note_id=note["id"])
            self._count(path, "add_review_note", True)
        return note

    def list_review_notes(self, project_id, scene_id=None):
        path = self._dir(project_id)
        notes_path = path / "reviews" / "notes.jsonl"
        notes = []
        if notes_path.is_file():
            for line in notes_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                note = json.loads(line)
                if scene_id is None or note.get("scene_id") == scene_id:
                    notes.append(note)
        with file_lock(path / ".lock"):
            self._count(path, "list_review_notes", True)
        return {"notes": notes}

    def assemble_cut(self, project_id, cut_id, versions=None):
        self._check_scene_id(cut_id)
        path = self._dir(project_id)
        storyboard = self._storyboard(path)
        chosen = []
        videos = []
        for scene in storyboard["scenes"]:
            wanted = None if not versions else versions.get(scene["id"])
            if versions and scene["id"] not in versions:
                wanted = None
            meta = self._version_meta(path, scene["id"], wanted)
            if meta.get("status") != "done":
                raise PipelineError(f"Scene {scene['id']} version {meta.get('version')} is not rendered ({meta.get('status')}).")
            version_dir = path / "scenes" / scene["id"] / f"v{int(meta['version']):03d}"
            video = version_dir / "video.mp4"
            chosen.append({
                "scene_id": scene["id"],
                "version": meta["version"],
                "video": str(video),
                "duration_s": media_duration(video),
                "planned_s": scene["duration_s"],
                "entry_state": scene["entry_state"],
                "exit_state": scene["exit_state"],
                "narration": scene["narration"],
            })
            videos.append(video)
        cut_dir = path / "cuts" / cut_id
        if (cut_dir / "video.mp4").exists():
            raise PipelineError(f"Cut {cut_id} already exists. Choose a new cut id.")
        cut_dir.mkdir(parents=True)
        mixed = any(scene["approach"] == "anatomy" for scene in storyboard["scenes"])
        concat_videos(videos, cut_dir / "video.mp4", normalize=mixed)
        final_pass = self._final_pass(chosen, media_duration(cut_dir / "video.mp4"))
        manifest = {"cut_id": cut_id, "scenes": chosen, "video": str(cut_dir / "video.mp4"), "final_pass": final_pass}
        write_json(cut_dir / "manifest.json", manifest)
        with file_lock(path / ".lock"):
            self._event(path, "cut_assembled", True, cut_id=cut_id, duration_s=final_pass["duration_s"])
            self._count(path, "assemble_cut", True)
        return {"cut_id": cut_id, "video": manifest["video"], "duration_s": final_pass["duration_s"], "final_pass": final_pass}

    def _final_pass(self, scenes, duration):
        boundaries = []
        for left, right in zip(scenes, scenes[1:]):
            overlap = sorted(_tokens(left["exit_state"]) & _tokens(right["entry_state"]))
            boundaries.append({
                "from": left["scene_id"],
                "to": right["scene_id"],
                "exit_state": left["exit_state"],
                "entry_state": right["entry_state"],
                "shared_words": overlap,
                "flag": "linked" if overlap else "check continuity across this cut",
            })
        pacing = []
        for scene in scenes:
            delta = scene["duration_s"] - scene["planned_s"]
            pacing.append({
                "scene_id": scene["scene_id"],
                "planned_s": scene["planned_s"],
                "actual_s": scene["duration_s"],
                "delta_s": round(delta, 2),
                "flag": "pacing" if abs(delta) > max(2.0, 0.2 * scene["planned_s"]) else "ok",
            })
        return {
            "duration_s": duration,
            "narration": [{"scene_id": scene["scene_id"], "narration": scene["narration"]} for scene in scenes],
            "boundaries": boundaries,
            "pacing": pacing,
            "note": "The director owns this cut. Check narration, pacing, and the boundary flags before calling it final.",
        }

    def get_cut(self, project_id, cut_id):
        path = self._dir(project_id)
        manifest_path = path / "cuts" / cut_id / "manifest.json"
        if not manifest_path.is_file():
            raise PipelineError(f"No cut {cut_id}.")
        with file_lock(path / ".lock"):
            self._count(path, "get_cut", True)
        return read_json(manifest_path)

    def get_project(self, project_id):
        path = self._dir(project_id)
        storyboard = read_json(path / "storyboard.json") if (path / "storyboard.json").is_file() else None
        scenes = []
        if storyboard:
            for scene in storyboard["scenes"]:
                versions = []
                folder = path / "scenes" / scene["id"]
                if folder.is_dir():
                    for meta_path in sorted(folder.glob("v*/meta.json")):
                        versions.append(read_json(meta_path))
                scenes.append({"id": scene["id"], "purpose": scene["purpose"], "versions": versions})
        with file_lock(path / ".lock"):
            self._count(path, "get_project", True)
        return {
            "project_id": project_id,
            "title": read_json(path / "project.json").get("title"),
            "brief": (path / "brief.json").is_file(),
            "research_summary": (path / "research" / "summary.md").is_file(),
            "plans": sorted(self._plans(path)),
            "ideation_scored": (path / "ideation" / "scores.json").is_file(),
            "locked": (path / "storyboard.lock.json").is_file(),
            "scenes": scenes,
            "cuts": sorted(item.name for item in (path / "cuts").glob("*") if item.is_dir()) if (path / "cuts").is_dir() else [],
        }

    def record_usage(
        self, project_id, agent_turns=None, tokens=None, model_calls=None, note=None,
        input_tokens=None, output_tokens=None, cached_tokens=None, sessions=None,
    ):
        path = self._dir(project_id)
        usage = {}
        fields = (
            ("agent_turns", agent_turns),
            ("tokens", tokens),
            ("model_calls", model_calls),
            ("input_tokens", input_tokens),
            ("output_tokens", output_tokens),
            ("cached_tokens", cached_tokens),
            ("sessions", sessions),
        )
        for key, value in fields:
            if value is None:
                usage[key] = None
            elif isinstance(value, bool):
                raise PipelineError(f"{key} must be an integer when it is set.")
            else:
                try:
                    usage[key] = int(value)
                except (TypeError, ValueError) as error:
                    raise PipelineError(f"{key} must be an integer when it is set.") from error
        if note is not None and not isinstance(note, str):
            raise PipelineError("note must be a string when it is set.")
        usage["note"] = note
        with file_lock(path / ".lock"):
            write_json(path / "usage.json", usage)
            self._count(path, "record_usage", True)
        return usage

    def get_metrics(self, project_id):
        path = self._dir(project_id)
        events = []
        events_path = path / "metrics" / "events.jsonl"
        if events_path.is_file():
            for line in events_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    events.append(json.loads(line))
        jobs = []
        jobs_dir = path / "jobs"
        if jobs_dir.is_dir():
            for item in sorted(jobs_dir.glob("*.json")):
                jobs.append(read_json(item))
        renders = [job for job in jobs if job.get("kind") == "render" and job.get("status") == "done"]
        failed = [job for job in jobs if job.get("kind") == "render" and job.get("status") == "error"]
        start = events[0]["t"] if events else None
        cuts = [event for event in events if event["event"] == "cut_assembled"]
        reviews = [event for event in events if event["event"] == "review_note"]
        first_cut = cuts[0] if cuts else None
        review_after_cut = None
        revised = None
        if first_cut:
            review_after_cut = next((event for event in reviews if event["t"] >= first_cut["t"]), None)
        if review_after_cut:
            revised = next((event for event in cuts if event["t"] > review_after_cut["t"]), None)
        calls = read_json(path / "metrics" / "calls.json") if (path / "metrics" / "calls.json").is_file() else {}
        usage_path = path / "usage.json"
        if usage_path.is_file():
            usage = read_json(usage_path)
        else:
            usage = {
                "agent_turns": None,
                "tokens": None,
                "model_calls": None,
                "input_tokens": None,
                "output_tokens": None,
                "cached_tokens": None,
                "sessions": None,
                "note": "not measurable: record_usage was not called",
            }
        end = events[-1]["t"] if events else None

        def span(a, b):
            if a is None or b is None:
                return None
            return round(b - a, 3)

        return {
            "project_id": project_id,
            "wall_clock_s": span(start, end),
            "time_to_first_watchable_cut_s": span(start, first_cut["t"] if first_cut else None),
            "review_to_revised_cut_s": span(review_after_cut["t"] if review_after_cut else None, revised["t"] if revised else None),
            "render_time_s": round(sum((job.get("result") or {}).get("render_seconds", 0) for job in renders), 3),
            "cpu_time_s": round(sum((job.get("result") or {}).get("cpu_seconds", 0) for job in renders), 3),
            "tts_wall_s": round(sum((job.get("result") or {}).get("tts_wall_seconds", 0) for job in renders), 3),
            "tts_cpu_s": round(sum((job.get("result") or {}).get("tts_cpu_seconds", 0) for job in renders), 3),
            "scene_renders": len(renders),
            "scene_render_failures": len(failed),
            "tool_calls": sum(int(value) for value in calls.values()),
            "tool_calls_by_name": calls,
            "usage": usage,
            "definitions": {
                "wall_clock_s": "First project event to the latest project event.",
                "time_to_first_watchable_cut_s": "First project event to the first assembled cut of every scene.",
                "review_to_revised_cut_s": "First review note written after that cut, until the next assembled cut.",
                "render_time_s": "Sum of exporter wall times for successful scene renders, including TTS. Unchanged scenes are not included twice.",
                "tts_wall_s": "Part of render_time_s spent in narration synthesis and its ffmpeg normalize, summed over successful renders.",
                "tts_cpu_s": "CPU of this process plus its children during that narration step. Kokoro runs in-process, so it is not in cpu_time_s.",
                "cpu_time_s": "Child-process CPU for the whole successful render, including ffmpeg and Chrome. It does not include in-process Kokoro.",
                "tokens": "Null unless record_usage was given integers the caller actually observed. This process cannot see model tokens.",
            },
        }
