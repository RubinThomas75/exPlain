"""Project-scoped biology engine service backing the bio_* MCP tools.

Keeps versioned declarative scene specs, steering history, fast keyframe previews,
and session camera continuity (end_camera -> continue_from) isolated under:
    projects/<project_id>/bio_scenes/<scene_id>/v001/
"""

from __future__ import annotations

import copy
import json
import os
import re
import tempfile
import time
from pathlib import Path
from typing import Any

from engines.biology.atlas import Atlas, load_atlas_index
from engines.biology.references import preflight
from engines.biology.spec import compile_timeline, steer_spec, validate_spec
from pipeline.errors import PipelineError
from pipeline.io_util import file_lock, read_json, write_json

REPO = Path(__file__).resolve().parents[2]
PROJECT_ID = re.compile(r"^[a-z][a-z0-9-]{0,48}$")
SCENE_ID = re.compile(r"^[a-z][a-z0-9_-]{0,40}$")


class BiologyService:
    def __init__(self, root: Path | str | None = None, repo: Path | str | None = None):
        self.repo = Path(repo or REPO)
        self.root = Path(root or os.environ.get("EXPLAIN_PROJECTS") or (self.repo / "projects"))
        self.root.mkdir(parents=True, exist_ok=True)
        self._atlas_cache: dict[str, Atlas] = {}

    def _atlas(self, atlas_id: str = "ecorche") -> Atlas:
        if atlas_id not in self._atlas_cache:
            self._atlas_cache[atlas_id] = load_atlas_index(atlas_id, download=True)
        return self._atlas_cache[atlas_id]

    def _project_dir(self, project_id: str, auto_create: bool = True) -> Path:
        if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
            raise PipelineError("project_id must be lowercase letters, numbers, and hyphens.")
        path = self.root / project_id
        if not (path / "project.json").is_file():
            if not auto_create:
                raise PipelineError(f"No project {project_id}.")
            path.mkdir(parents=True, exist_ok=True)
            write_json(path / "project.json", {"id": project_id, "title": project_id, "created": time.time()})
        return path

    def _check_scene_id(self, scene_id: str) -> None:
        if not isinstance(scene_id, str) or not SCENE_ID.fullmatch(scene_id):
            raise PipelineError("scene_id must be lowercase letters, numbers, hyphens, or underscores.")

    def _latest_version(self, project_dir: Path, scene_id: str) -> int:
        folder = project_dir / "bio_scenes" / scene_id
        if not folder.is_dir():
            return 0
        nums = []
        for item in folder.glob("v*"):
            try:
                nums.append(int(item.name[1:]))
            except ValueError:
                continue
        return max(nums) if nums else 0

    def _version_dir(self, project_dir: Path, scene_id: str, version: int | None = None) -> tuple[int, Path]:
        ver = int(version) if version is not None else self._latest_version(project_dir, scene_id)
        if ver <= 0:
            raise PipelineError(f"Biology scene '{scene_id}' does not exist yet.")
        vdir = project_dir / "bio_scenes" / scene_id / f"v{ver:03d}"
        if not (vdir / "spec.json").is_file():
            raise PipelineError(f"Biology scene '{scene_id}' has no version {ver}.")
        return ver, vdir

    def bio_list_references(self, query: str = "") -> dict[str, Any]:
        from engines.biology.references import list_references

        return list_references(query)

    def bio_get_reference(self, reference_id: str) -> dict[str, Any]:
        from engines.biology.references import get_reference

        return get_reference(reference_id)

    def bio_search_anatomy(
        self,
        query: str = "",
        layer: str | None = None,
        side: str | None = None,
        limit: int = 25,
        atlas: str = "ecorche",
    ) -> dict[str, Any]:
        return self._atlas(atlas).search(query=query, layer=layer, side=side, limit=int(limit))

    def bio_create_scene(
        self,
        project_id: str,
        scene_id: str,
        spec: dict[str, Any],
        continue_from: str | None = None,
    ) -> dict[str, Any]:
        self._check_scene_id(scene_id)
        project_dir = self._project_dir(project_id, auto_create=True)
        atlas = self._atlas(str((spec or {}).get("atlas", "ecorche")))

        incoming = copy.deepcopy(spec or {})
        incoming.pop("previous_shot", None)
        inherited_from = None
        if continue_from:
            prev_ver, prev_dir = self._version_dir(project_dir, continue_from)
            prev_meta = read_json(prev_dir / "meta.json")
            end_cam = prev_meta.get("end_camera")
            if not end_cam:
                prev_spec = read_json(prev_dir / "spec.json")
                end_cam = compile_timeline(prev_spec, atlas).end_camera.to_dict()
            incoming["start_camera"] = end_cam
            prev_spec = read_json(prev_dir / "spec.json")
            incoming.setdefault("side", prev_spec.get("side", "right"))
            incoming.setdefault("style", prev_spec.get("style", "classic"))
            incoming["previous_shot"] = {
                "style": prev_spec.get("style", "classic"),
                "side": prev_spec["side"], "color_bind": prev_spec["color_bind"],
                "shots": [prev_spec["shots"][-1]],
            }
            # Ensure shot 0 smoothly transitions from the previous scene's final camera pose
            if incoming.get("shots") and float(incoming["shots"][0].get("transition_s", 0)) <= 0:
                incoming["shots"][0] = {**incoming["shots"][0], "transition_s": 2.4}
            inherited_from = {"scene_id": continue_from, "version": prev_ver}

        try:
            cleaned = validate_spec(incoming, atlas=atlas)
        except ValueError as error:
            raise PipelineError(str(error)) from error

        timeline = compile_timeline(cleaned, atlas)
        with file_lock(project_dir / ".lock"):
            version = self._latest_version(project_dir, scene_id) + 1
            vdir = project_dir / "bio_scenes" / scene_id / f"v{version:03d}"
            vdir.mkdir(parents=True)
            write_json(vdir / "spec.json", cleaned)
            meta = {
                "scene_id": scene_id,
                "version": version,
                "engine": "biology-3d",
                "atlas": cleaned["atlas"],
                "preflight": preflight(cleaned, timeline),
                "side": cleaned["side"],
                "duration_s": round(timeline.duration_s, 3),
                "shots": [s.id for s in timeline.shots],
                "start_camera": timeline.start_camera.to_dict(),
                "end_camera": timeline.end_camera.to_dict(),
                "continued_from": inherited_from,
                "created": time.time(),
            }
            write_json(vdir / "meta.json", meta)
        return meta

    def bio_steer_scene(
        self,
        project_id: str,
        scene_id: str,
        changes: dict[str, Any] | list[dict[str, Any]],
        base_version: int | None = None,
    ) -> dict[str, Any]:
        self._check_scene_id(scene_id)
        project_dir = self._project_dir(project_id, auto_create=False)
        ver, vdir = self._version_dir(project_dir, scene_id, base_version)
        current_spec = read_json(vdir / "spec.json")
        current_spec.setdefault("style", "classic")
        atlas = self._atlas(current_spec.get("atlas", "ecorche"))

        try:
            steered_spec, notes = steer_spec(current_spec, changes, atlas=atlas)
        except ValueError as error:
            raise PipelineError(str(error)) from error

        timeline = compile_timeline(steered_spec, atlas)
        with file_lock(project_dir / ".lock"):
            new_ver = self._latest_version(project_dir, scene_id) + 1
            new_dir = project_dir / "bio_scenes" / scene_id / f"v{new_ver:03d}"
            new_dir.mkdir(parents=True)
            write_json(new_dir / "spec.json", steered_spec)
            meta = {
                "scene_id": scene_id,
                "version": new_ver,
                "steered_from_version": ver,
                "steering_notes": notes,
                "engine": "biology-3d",
                "atlas": steered_spec["atlas"],
                "preflight": preflight(steered_spec, timeline),
                "side": steered_spec["side"],
                "duration_s": round(timeline.duration_s, 3),
                "shots": [s.id for s in timeline.shots],
                "start_camera": timeline.start_camera.to_dict(),
                "end_camera": timeline.end_camera.to_dict(),
                "created": time.time(),
            }
            write_json(new_dir / "meta.json", meta)
        return meta

    def bio_preview_keyframes(
        self,
        project_id: str,
        scene_id: str,
        version: int | None = None,
        timestamps: list[float] | None = None,
        width: int = 1280,
        height: int = 720,
        review_shot: str | None = None,
        reference_id: str | None = None,
    ) -> dict[str, Any]:
        from engines.biology.references import review_times
        from engines.biology.renderer import render_keyframes

        project_dir = self._project_dir(project_id, auto_create=False)
        ver, vdir = self._version_dir(project_dir, scene_id, version)
        spec = read_json(vdir / "spec.json")
        if width <= 0 or height <= 0:
            raise PipelineError("Preview dimensions must be positive.")
        reference = self.bio_get_reference(reference_id) if reference_id is not None else None
        if reference and not review_shot:
            raise PipelineError("Specify review_shot to pair a shot with a reference.")
        review = {}
        if review_shot is not None:
            if timestamps is not None:
                raise PipelineError("Use review_shot or timestamps, not both.")
            timeline = compile_timeline(spec, self._atlas(spec["atlas"]), aspect=width / height)
            shot = next((s for s in timeline.shots if s.id == review_shot), None)
            if shot is None:
                raise PipelineError(f"Unknown review_shot {review_shot}.")
            timestamps = review_times(shot)
            review["review_shot"] = review_shot
            if reference:
                review["reference"] = {k: reference[k] for k in ("id", "image", "checks")}
        # Separate previews of the same version can run concurrently.
        preview_dir = Path(tempfile.mkdtemp(prefix="preview-", dir=vdir))
        result = render_keyframes(spec, preview_dir, timestamps=timestamps, width=int(width), height=int(height))
        if review_shot is not None:
            # The target may deliberately be outside the frame during the approach.
            review["settled_in_frame"] = result["keyframes"][-1]["framing"]["all_in_frame"]
        return {
            "scene_id": scene_id,
            "version": ver,
            **result,
            **review,
        }

    def bio_render_scene(
        self,
        project_id: str,
        scene_id: str,
        version: int | None = None,
        fps: int = 30,
        width: int = 1280,
        height: int = 720,
        audio: bool = True,
        workers: int | None = None,
    ) -> dict[str, Any]:
        from engines.biology.renderer import render_video

        project_dir = self._project_dir(project_id, auto_create=False)
        ver, vdir = self._version_dir(project_dir, scene_id, version)
        spec = read_json(vdir / "spec.json")
        out_mp4 = vdir / "video.mp4"
        result = render_video(
            spec,
            out_mp4,
            fps=int(fps),
            width=int(width),
            height=int(height),
            workers=workers,
            audio=bool(audio),
        )
        with file_lock(project_dir / ".lock"):
            meta = read_json(vdir / "meta.json")
            meta["video"] = result["video"]
            meta["end_camera"] = result["end_camera"]
            meta["duration_s"] = result["duration_s"]
            meta["render_seconds"] = result["render_seconds"]
            meta["effective_fps"] = result["effective_fps"]
            write_json(vdir / "meta.json", meta)
        return {
            "scene_id": scene_id,
            "version": ver,
            **result,
        }
