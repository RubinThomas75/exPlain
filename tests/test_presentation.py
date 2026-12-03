import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from explain.presentation import presentation_request, presentation_result


def plan(mode, **fields):
    return {"spoken": "Here is the finding.", "presentation": {"mode": mode, **fields}}


class PresentationValidationTests(unittest.TestCase):
    def test_recommendation_keeps_decision_fields_without_steps(self):
        spoken, result = presentation_result(plan(
            "recommendation", title="Rendering choice", intent="Understand feasibility",
            outcome="A smooth narrated visual", verdict="Feasible with changes",
            recommendation="Use a scene library with controlled playback",
            reasons=["Canvas can animate the reference style", "Playback needs a reliable owner"]))
        self.assertEqual(spoken, "Here is the finding.")
        self.assertEqual(result["mode"], "recommendation")
        self.assertEqual(result["outcome"], "A smooth narrated visual")
        self.assertNotIn("steps", result)

    def test_explainer_requires_supported_connected_relationships(self):
        source = plan("explainer", title="How it moves", kind="flow",
            beats=[{"label": "Request", "detail": "The user asks"},
                   {"label": "Finding", "detail": "The agent investigates"},
                   {"label": "Scene", "detail": "The app presents it"}],
            links=[{"from": 1, "to": 2, "label": "prompts"},
                   {"from": 2, "to": 3, "label": "becomes"}])
        self.assertEqual(presentation_result(source)[1]["mode"], "explainer")
        self.assertEqual(presentation_result(source)[1]["visual_style"], "visual_scene")
        source["presentation"]["links"] = [{"from": 1, "to": 2, "label": "prompts"}]
        self.assertEqual(presentation_result(source)[1], {"mode": "brief", "title": "How it moves",
                                                          "layout": "focus", "points": []})
        source["presentation"]["links"] = [{"from": 3, "to": 1, "label": "reverses"}]
        self.assertEqual(presentation_result(source)[1]["mode"], "brief")

    def test_unrelated_shapes_use_reusable_visual_scene(self):
        for name in ("file_processing", "request_cache", "choice", "codex_narration"):
            with self.subTest(name=name):
                example = json.loads(Path(__file__).with_name("diagram_examples").joinpath(
                    name + ".json").read_text())
                result = presentation_result(example)[1]
                self.assertEqual(result["visual_style"], "visual_scene")
                self.assertEqual(len(result["beats"]), len(example["presentation"]["beats"]))
                self.assertEqual(result["beats"][0]["symbol"], example["presentation"]["beats"][0]["symbol"])

    def test_links_are_one_based_and_may_point_backward(self):
        source = plan("explainer", title="Interrupted scene", kind="flow",
            beats=[{"label": "Finding", "detail": "A result arrives"},
                   {"label": "Scene", "detail": "The app renders it"},
                   {"label": "Speech", "detail": "The user interrupts"}],
            links=[{"from": 1, "to": 2, "label": "becomes"},
                   {"from": 3, "to": 2, "label": "pauses"}])
        result = presentation_result(source)[1]
        self.assertEqual(result["mode"], "explainer")
        self.assertEqual(result["visual_style"], "living_graph")
        self.assertEqual(result["links"], [{"from": 1, "to": 2, "label": "becomes"},
                                           {"from": 3, "to": 2, "label": "pauses"}])
        source["presentation"]["links"][0]["from"] = 0
        self.assertEqual(presentation_result(source)[1]["mode"], "brief",
                         "A 0-based link is rejected, not guessed")

    def test_plan_log_names_the_rejection_without_content(self):
        source = plan("explainer", title="Private title", kind="flow",
                      beats=[{"label": "Secret label", "detail": "Secret detail"}],
                      links=[{"from": 1, "to": 1, "label": "loops"}])
        with patch("sys.stderr", new_callable=io.StringIO) as log:
            presentation_result(source, "announcement")
            presentation_result(source)
        line = log.getvalue().strip()
        self.assertEqual(line.count("presentation_plan"), 1, "Validation without a source is not logged")
        entry = json.loads(line.split(" ", 1)[1])
        self.assertEqual(entry, {"source": "announcement", "requested": "explainer", "shown": "brief",
                                 "style": None, "reason": "explainer: beat count"})
        self.assertNotIn("Secret", line)

    def test_schema_offers_only_requested_scenes(self):
        schema, guidance = presentation_request(("explainer",))
        self.assertEqual(schema["properties"]["presentation"]["properties"]["mode"]["enum"], ["explainer"])
        self.assertNotIn("takeaway slide", guidance)
        full, _ = presentation_request()
        modes = [option["properties"]["mode"]["enum"][0] for option in full["properties"]["presentation"]["anyOf"]]
        self.assertEqual(modes, ["explainer", "recommendation", "brief"])
        for option in full["properties"]["presentation"]["anyOf"]:
            self.assertEqual(option["required"], list(option["properties"]), "Strict schemas require every field")

    def test_takeaway_layouts_and_weak_visual_fallback(self):
        slide = plan("brief", title="Make the screen additive", layout="progression",
                     points=[{"label": "NOW", "text": "Repeated narration"},
                             {"label": "NEXT", "text": "Visual takeaway"}])
        self.assertEqual(presentation_result(slide)[1]["points"][1]["text"], "Visual takeaway")
        slide["presentation"]["points"] = [{"label": "NOW", "text": "Repeated narration"}]
        self.assertEqual(presentation_result(slide)[1], {"mode": "brief", "title": "Make the screen additive",
                                                          "layout": "focus", "points": []})
        self.assertEqual(presentation_result(plan("brief"))[1]["mode"], "brief")
        inventory = plan("brief", title="Three supported types", layout="list",
                         points=[{"label": "Explainer", "text": "Animated relationships"},
                                 {"label": "Recommendation", "text": "Judgments and reasons"},
                                 {"label": "Takeaway", "text": "Concise answer slide"}])
        self.assertEqual(len(presentation_result(inventory)[1]["points"]), 3)
        inventory["presentation"]["points"] = inventory["presentation"]["points"][:1]
        self.assertEqual(presentation_result(inventory)[1]["layout"], "focus")
        weak = plan("recommendation", title="Choice", recommendation="", reasons=[])
        self.assertEqual(presentation_result(weak)[1]["mode"], "brief")
        concise = plan("recommendation", title="Rendering choice", intent="", outcome="",
                       verdict="Feasible", recommendation="Use controlled scenes", reasons=[])
        self.assertEqual(presentation_result(concise)[1]["mode"], "recommendation")
        with self.assertRaises(ValueError):
            presentation_result({"spoken": " "})


if __name__ == "__main__":
    unittest.main()
