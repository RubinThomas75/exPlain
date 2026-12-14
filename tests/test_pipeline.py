"""Store, catalog, MCP, asset cache, and a stubbed render of the scene pipeline."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipeline.catalog import discover  # noqa: E402
from pipeline.errors import PipelineError  # noqa: E402
from pipeline.mcp_server import SERVICE, dispatch, make_server  # noqa: E402
from pipeline.narration import ensure_narration  # noqa: E402
from pipeline.render import write_stub_video  # noqa: E402
from pipeline.review import heuristic_fixes, parse_judge_payload, scene_prompt  # noqa: E402
from pipeline.scene_html import wrap_seek  # noqa: E402
from pipeline.service import Service  # noqa: E402


def _score(plan_id, mark, note):
    return {
        "plan_id": plan_id,
        "clarity": mark,
        "motion": mark,
        "visual": mark,
        "omissions": mark,
        "order": mark,
        "faithfulness": 5,
        "sceneability": mark,
        "note": note,
    }


def _plan(plan_id, visual):
    return {
        "id": plan_id,
        "title": plan_id,
        "angle": "example" if plan_id.endswith("a") else "story",
        "key_ideas": ["first idea", "second idea"],
        "order": ["first idea", "second idea"],
        "leave_out": ["the history"],
        "central_visual": visual,
    }


def _software_storyboard():
    scene = lambda scene_id, narration, entry, exit_state: {
        "id": scene_id,
        "purpose": narration,
        "narration": narration,
        "duration_s": 8,
        "entry_state": entry,
        "exit_state": exit_state,
        "approach": "component",
        "components": ["node"],
        "beats": [{
            "id": scene_id + "-beat",
            "narration": narration,
            "takeaway": narration,
            "components": ["node"],
        }],
    }
    return {
        "title": "A queue",
        "domain": "software",
        "palette": "manim",
        "seed": 1,
        "visual_style": {
            "camera": "locked",
            "palette": "manim",
            "typeface": "Computer Modern",
            "color_bind": {"item": "#58C4DD"},
        },
        "scenes": [
            scene("arrive", "One item arrives at the back of the queue.", "Empty black frame.", "One blue square in a row."),
            scene("leave", "The oldest item leaves from the front.", "One blue square in a row.", "The row is empty."),
        ],
    }


class CatalogTests(unittest.TestCase):
    def test_real_registry_picks_up_metadata_without_a_prompt_list(self):
        items = {item["id"]: item for item in discover(ROOT)}
        self.assertIn("membraneBilayer", items)
        self.assertIn("plot", items)
        self.assertTrue(items["membraneBilayer"]["metadata"])
        self.assertIn("bilayer", items["membraneBilayer"]["description"].lower())
        self.assertTrue(items["membraneBilayer"]["registered"])

    def test_a_dropped_meta_file_is_discovered(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            components = repo / "components" / "widgets"
            components.mkdir(parents=True)
            (repo / "components" / "registry.json").write_text(json.dumps({
                "palettes": ["manim"],
                "modules": {"shared": {"path": "components/shared/core.mjs", "global": "Explain", "components": {"caption": "caption"}}},
                "domains": {},
            }), encoding="utf-8")
            (components / "widget.meta.json").write_text(json.dumps({
                "id": "widget",
                "module": "widgets",
                "name": "Widget",
                "description": "A drop-in test component.",
                "params": [{"name": "size", "type": "px", "description": "Width."}],
                "example": "widget()",
            }), encoding="utf-8")
            items = {item["id"]: item for item in discover(repo)}
        self.assertIn("widget", items)
        self.assertFalse(items["widget"]["registered"])
        self.assertEqual(items["widget"]["example"], "widget()")
        self.assertIn("caption", items)
        self.assertFalse(items["caption"]["metadata"])


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.service = Service(root=root / "projects", repo=ROOT)
        self._saved = {
            key: os.environ.get(key)
            for key in ("EXPLAIN_RENDER_STUB", "EXPLAIN_SLOT_DIR", "EXPLAIN_NARRATION_CACHE")
        }
        os.environ["EXPLAIN_RENDER_STUB"] = "1"
        os.environ["EXPLAIN_SLOT_DIR"] = str(root / "slots")
        os.environ["EXPLAIN_NARRATION_CACHE"] = str(root / "narration")
        self._previous_service_root = SERVICE.root
        SERVICE.root = self.service.root

    def tearDown(self):
        SERVICE.root = self._previous_service_root
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        self.temp.cleanup()

    def _prepare(self, project_id="queue"):
        self.service.create_project(project_id, "Queue")
        self.service.write_brief(
            project_id, "How does a queue work?", "A curious adult", 30,
            "Items enter at the back and leave from the front.", "online",
        )
        self.service.add_research(project_id, "definition", "A queue is first in, first out.", sources=["a textbook"])
        self.service.add_research(project_id, "summary", "A queue serves the oldest item next.", kind="summary")
        self.service.add_ideation_plan(project_id, _plan("line-a", "People in a line."))
        self.service.add_ideation_plan(project_id, _plan("cups-b", "Cups on a belt."))
        self.service.score_ideation(project_id, [
            _score("line-a", 4, "clear"),
            _score("cups-b", 3, "busier"),
        ], "line-a", "The line is what the viewer can follow.")
        return project_id

    def test_any_approach_is_allowed_and_a_wrong_mechanism_cannot_win(self):
        self.service.create_project("angles", "Angles")
        self.service.add_ideation_plan("angles", {
            "id": "compare",
            "title": "A comparison",
            "angle": "comparison",
            "key_ideas": ["One relationship"],
            "order": "Show both, then the difference.",
            "leave_out": [],
            "central_visual": "Two bars, one of them growing.",
        })
        self.service.add_ideation_plan("angles", _plan("other-b", "A second picture."))
        with self.assertRaises(PipelineError):
            self.service.score_ideation("angles", [
                {**_score("compare", 5, "clear"), "faithfulness": 1},
                _score("other-b", 3, "weaker"),
            ], "compare", "The comparison is vivid but the mechanism is wrong.")
        recorded = self.service.score_ideation("angles", [
            {**_score("compare", 5, "clear"), "faithfulness": 1},
            _score("other-b", 3, "weaker"),
        ], "none", "Neither plan is good enough. Request another pass.")
        self.assertTrue(recorded["another_pass"])
        self.assertIsNone(recorded["selected"])

    def test_lock_refuses_to_skip_research_and_ideation(self):
        self.service.create_project("early", "Early")
        with self.assertRaises(PipelineError):
            self.service.lock_storyboard("early", _software_storyboard())

    def test_anatomy_scene_can_follow_diagram_in_local_cut(self):
        project = self._prepare()
        storyboard = _software_storyboard()
        body = storyboard["scenes"][1]
        body.update(approach="anatomy", components=[], beats=[])
        self.service.lock_storyboard(project, storyboard)
        diagram = self.service.submit_scene(project, "arrive", seek_js="void index;")
        anatomy = self.service.submit_scene(project, "leave")
        for job in (diagram, anatomy):
            result = self.service.get_job_status(project, job["job_id"], wait_s=30)
            self.assertEqual(result["status"], "done", result.get("error"))
        spec_path = self.service.root / project / "scenes" / "leave" / "v001" / "anatomy.json"
        spec = json.loads(spec_path.read_text())
        self.assertEqual(spec["shots"][0]["camera"]["focus"], ["full_body"])
        self.assertEqual(spec["shots"][0]["narration"], body["narration"])
        self.service.assemble_cut(project, "mixed")
        cut = self.service.get_cut(project, "mixed")
        self.assertEqual([scene["scene_id"] for scene in cut["scenes"]], ["arrive", "leave"])

    def test_stub_render_revises_one_scene_and_reassembles(self):
        project = self._prepare()
        locked = self.service.lock_storyboard(project, _software_storyboard())
        self.assertEqual(locked["scenes"], ["arrive", "leave"])
        seek = "Explain.drawCircle(world, {x: 200 + 80 * index, y: 360, r: 28, fill: timeline.color_bind.item});"
        jobs = [
            self.service.submit_scene(project, "arrive", seek_js=seek),
            self.service.submit_scene(project, "leave", seek_js=seek),
        ]
        for job in jobs:
            status = self.service.get_job_status(project, job["job_id"], wait_s=30)
            self.assertEqual(status["status"], "done", status.get("error"))
        first = self.service.assemble_cut(project, "cut-1")
        self.assertGreater(first["duration_s"], 0)
        self.assertEqual(first["final_pass"]["boundaries"][0]["flag"], "linked")
        self.service.add_review_note(project, "leave", 1, "The leaving item should shrink.", fixes=[{
            "problem": "The circle stays full size.",
            "change": "Shrink the radius to zero across the beat.",
            "criterion": "clarity",
        }])
        replacement = self.service.replace_scene(project, "leave", seek_js=seek + "\nExplain.drawText(screen, {x: 640, y: 120, text: 'front', size: 32, color: '#ffffff', anchor: 'middle'});")
        status = self.service.get_job_status(project, replacement["job_id"], wait_s=30)
        self.assertEqual(status["status"], "done", status.get("error"))
        revised = self.service.assemble_cut(project, "cut-2", versions={"arrive": 1, "leave": 2})
        self.assertEqual(revised["final_pass"]["narration"][1]["scene_id"], "leave")
        metrics = self.service.get_metrics(project)
        self.assertEqual(metrics["scene_renders"], 3)
        self.assertIn("tts_wall_seconds", status["result"])
        self.assertEqual(metrics["tts_wall_s"], 0)
        self.assertIsNotNone(metrics["time_to_first_watchable_cut_s"])
        self.assertIsNotNone(metrics["review_to_revised_cut_s"])
        self.assertGreater(metrics["render_time_s"], 0)
        notes = self.service.list_review_notes(project, scene_id="leave")
        self.assertEqual(notes["notes"][0]["fixes"][0]["scene_id"], "leave")

    def test_inspect_scene_does_not_double_count_preview_scene(self):
        project = self._prepare("inspect-count")
        self.service.lock_storyboard(project, _software_storyboard())
        seek = "Explain.drawCircle(world, {x: 200, y: 360, r: 28, fill: timeline.color_bind.item});"
        job = self.service.submit_scene(project, "arrive", seek_js=seek)
        status = self.service.get_job_status(project, job["job_id"], wait_s=30)
        self.assertEqual(status["status"], "done", status.get("error"))
        self.service.inspect_scene(project, "arrive", version=1)
        calls = self.service.get_metrics(project)["tool_calls_by_name"]
        self.assertEqual(calls.get("inspect_scene"), 1)
        self.assertEqual(calls.get("preview_scene", 0), 0)
        self.service.preview_scene(project, "arrive", version=1)
        calls = self.service.get_metrics(project)["tool_calls_by_name"]
        self.assertEqual(calls.get("preview_scene"), 1)

    def test_record_usage_stores_only_integers(self):
        self.service.create_project("usage", "Usage")
        stored = self.service.record_usage(
            "usage", input_tokens=10, output_tokens=4, cached_tokens=3, sessions=2, note="measured",
        )
        self.assertEqual(stored["input_tokens"], 10)
        self.assertEqual(stored["cached_tokens"], 3)
        self.assertIsNone(stored["tokens"])
        self.assertEqual(self.service.get_metrics("usage")["usage"]["output_tokens"], 4)
        with self.assertRaises(PipelineError):
            self.service.record_usage("usage", input_tokens=True)
        with self.assertRaises(PipelineError):
            self.service.record_usage("usage", output_tokens="about 4")

    def test_asset_cache_does_not_overwrite_a_hit(self):
        project = self._prepare("assets")
        source = Path(self.temp.name) / "mark.svg"
        source.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
        first = self.service.register_asset(project, "a round mark", 3, "svg", source_path=str(source))
        stamped = (self.service.root / project / "assets" / "cache" / first["key"] / "asset.svg").stat().st_mtime
        other = Path(self.temp.name) / "other.svg"
        other.write_text("<svg xmlns='http://www.w3.org/2000/svg'><g/></svg>", encoding="utf-8")
        second = self.service.register_asset(project, "a round mark", 3, "svg", source_path=str(other))
        self.assertTrue(second["cached"])
        self.assertEqual(first["key"], second["key"])
        stored = self.service.root / project / "assets" / "cache" / first["key"] / "asset.svg"
        self.assertEqual(stored.stat().st_mtime, stamped)
        self.assertNotIn("<g", stored.read_text(encoding="utf-8"))
        with self.assertRaises(PipelineError):
            self.service.register_asset(project, "a square mark", 3, "svg")

    def test_clip_frames_are_cached_for_timestamp_playback(self):
        project = self._prepare("clips")
        clip = Path(self.temp.name) / "clip.mp4"
        write_stub_video(clip, 0.4)
        meta = self.service.register_asset(project, "a short walk", 1, "clip", source_path=str(clip))
        self.assertGreater(meta["count"], 0)
        again = self.service.register_asset(project, "a short walk", 1, "clip")
        self.assertTrue(again["cached"])
        self.assertEqual(again["count"], meta["count"])

    def test_narration_cache_reuses_the_wav(self):
        calls = []

        def synthesize(text, voice, backend, dest):
            calls.append(text)
            with wave.open(str(dest), "wb") as handle:
                handle.setnchannels(1)
                handle.setsampwidth(2)
                handle.setframerate(24000)
                handle.writeframes(b"\x00\x00" * 2400)
            return dest

        beats = [{"narration": "One item arrives."}]
        dest = Path(self.temp.name) / "wavs"
        first = ensure_narration(beats, "af_heart", "auto", dest, synthesize=synthesize)
        second = ensure_narration(beats, "af_heart", "auto", dest / "again", synthesize=synthesize)
        self.assertEqual(first["synthesized"], 1)
        self.assertEqual(second["cached"], 1)
        self.assertEqual(second["synthesized"], 0)
        self.assertEqual(len(calls), 1)

    def test_review_names_the_scene_and_the_version(self):
        fixes = heuristic_fixes(
            "<script>Math.random(); cameraDrift(1);</script>",
            "arrive", 2, actual_s=20, target_s=8, color_bind={"item": "#58C4DD"},
        )
        self.assertTrue(any(item["scene_id"] == "arrive" and item["version"] == 2 for item in fixes))
        self.assertTrue(any("Math.random" in item["problem"] for item in fixes))
        prompt = scene_prompt("What is a queue?", "software", "arrive", 2, "Show the line.", "One item arrives.")
        self.assertIn("arrive", prompt)
        self.assertIn("What is a queue?", prompt)
        parsed = parse_judge_payload('notes\n```json\n{"fixes": [{"change": "Move the label."}]}\n```')
        self.assertEqual(parsed["fixes"][0]["change"], "Move the label.")

    def test_math_lock_uses_the_domain_checker(self):
        try:
            import sympy  # noqa: F401
        except ImportError:
            self.skipTest("sympy is required for the math domain check")
        project = self._prepare("derivative")
        storyboard = _software_storyboard()
        storyboard["domain"] = "math"
        storyboard["concept"] = {"claim": "The derivative of x squared is 3x."}
        storyboard["prereqs"] = [{"id": "slope", "text": "Slope is rise over run.", "treatment": "assumed"}]
        storyboard["misconceptions"] = [{"id": "power", "counter": "The exponent does not stay put."}]
        storyboard["checks"] = {"kind": "derivative", "symbol": "x", "expression": "x**2", "derivative": "3*x"}
        for scene in storyboard["scenes"]:
            scene["components"] = ["equation"]
            scene["beats"][0]["components"] = ["equation"]
        with self.assertRaises(PipelineError) as caught:
            self.service.lock_storyboard(project, storyboard)
        self.assertIn("2*x", str(caught.exception))

    def test_mcp_lists_tools_and_serves_http(self):
        init = dispatch({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}},
        })
        self.assertIn("skills/ideate/SKILL.md", init["result"]["instructions"])
        self.assertIn("skills/research/SKILL.md", init["result"]["instructions"])
        listing = dispatch({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {tool["name"] for tool in listing["result"]["tools"]}
        for required in ("create_project", "lock_storyboard", "list_components", "submit_scene", "assemble_cut", "get_metrics"):
            self.assertIn(required, names)
        created = dispatch({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "create_project", "arguments": {"project_id": "mcp-demo", "title": "MCP"}},
        })
        self.assertFalse(created["result"]["isError"])
        server = make_server("127.0.0.1:0")
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            body = json.dumps({"jsonrpc": "2.0", "id": 4, "method": "tools/list"}).encode()
            request = urllib.request.Request(
                f"http://127.0.0.1:{port}/mcp", data=body,
                headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
            )
            with urllib.request.urlopen(request, timeout=5) as response:
                payload = json.loads(response.read().decode())
            self.assertGreater(len(payload["result"]["tools"]), 10)
        finally:
            server.shutdown()

    def test_shell_mentions_seek_and_components(self):
        html = wrap_seek("Explain.drawCircle(world, {x: 1, y: 1, r: 2, fill: '#fff'});", "shared software")
        self.assertIn("window.__seek", html)
        self.assertIn("<!--EXPLAIN_COMPONENTS shared software-->", html)
        self.assertIn("<!--EXPLAIN_TIMELINE-->", html)

    def test_product_domain_catalog_lock_and_prompt(self):
        catalog = self.service.list_components(domain="product")
        ids = {item["id"] for item in catalog["components"]}
        self.assertIn("surfaceCard", ids)
        self.assertIn("timelineBar", ids)
        self.assertIn("codePanel", ids)
        self.assertIn("caption", ids)
        self.assertNotIn("dnaHelix", ids)

        project = self._prepare("product-flow")
        storyboard = _software_storyboard()
        storyboard["domain"] = "product"
        storyboard["palette"] = "product"
        storyboard["visual_style"]["palette"] = "product"
        storyboard["visual_style"]["typeface"] = "sans-serif"
        storyboard["visual_style"]["color_bind"] = {"assistant": "#1261e6"}
        for scene in storyboard["scenes"]:
            scene["components"] = ["surfaceCard", "messageFlow"]
            scene["beats"][0]["components"] = ["surfaceCard", "messageFlow"]
        locked = self.service.lock_storyboard(project, storyboard)
        self.assertEqual(locked["scenes"], ["arrive", "leave"])
        seek = "ExplainProduct.drawSurfaceCard(world, ExplainProduct.surfaceCard({x: 80, y: 80, title: 'Assistant'}));"
        job = self.service.submit_scene(project, "arrive", seek_js=seek)
        status = self.service.get_job_status(project, job["job_id"], wait_s=30)
        self.assertEqual(status["status"], "done", status.get("error"))
        scene_html = (self.service.root / project / "scenes" / "arrive" / "v001" / "scene.html").read_text(encoding="utf-8")
        self.assertIn("<!--EXPLAIN_COMPONENTS shared software product-->", scene_html)
        prompt = scene_prompt("How does the assistant book repairs?", "arrive", "arrive", 1, "Show booking.", "Books Friday.")
        self.assertNotIn("#f4f7fa", prompt)
        product_prompt = scene_prompt("How does the assistant book repairs?", "product", "arrive", 1, "Show booking.", "Books Friday.")
        self.assertIn("#f4f7fa", product_prompt)

    def test_exporter_accepts_an_asset_directory_flag(self):
        completed = subprocess.run(
            [sys.executable, str(ROOT / "renderers/video/export_video.py"), "--help"],
            check=True, capture_output=True, text=True,
        )
        self.assertIn("--asset-dir", completed.stdout)


if __name__ == "__main__":
    unittest.main()
