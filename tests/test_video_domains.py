"""Domain storyboard gates, component registry, and seek-rule checks."""

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from components.assemble import inline_components
from explain.video_domains import check_storyboard, registry

ROOT = Path(__file__).resolve().parents[1]
EXPORT_RE = re.compile(r"^export\s+(?:async\s+)?(?:function|const)\s+(\w+)", re.M)


def storyboard(name):
    return json.loads((ROOT / "examples" / name / "storyboard.json").read_text(encoding="utf-8"))


def exports(module_path):
    return set(EXPORT_RE.findall((ROOT / module_path).read_text(encoding="utf-8")))


class StoryboardSchemaTests(unittest.TestCase):
    def test_examples_pass(self):
        for name in ("how-explain-works", "smart-home-assistant", "derivative-x2", "sodium-potassium-pump"):
            with self.subTest(name=name):
                plan = storyboard(name)
                self.assertEqual(check_storyboard(plan), [])

    def test_software_storyboard_only_needs_narration(self):
        self.assertEqual(check_storyboard({"beats": [{"narration": "One beat."}]}), [])
        self.assertTrue(check_storyboard({"beats": [{"narration": " "}]}))
        plan = storyboard("how-explain-works")
        plan["beats"][0]["components"] = ["documentSheet", "not-a-panel"]
        self.assertTrue(any("not-a-panel" in error for error in check_storyboard(plan)))

    def test_product_storyboard_allows_product_and_software_components(self):
        self.assertEqual(check_storyboard({"domain": "product", "beats": [{"narration": "User opens the app."}]}), [])
        plan = storyboard("smart-home-assistant")
        plan["beats"][0]["components"] = ["surfaceCard", "codePanel", "caption"]
        self.assertEqual(check_storyboard(plan), [])
        plan["beats"][0]["components"] = ["surfaceCard", "dnaHelix"]
        self.assertTrue(any("dnaHelix" in error for error in check_storyboard(plan)))
        bad_color = storyboard("smart-home-assistant")
        bad_color["color_bind"]["assistant"] = "blue"
        self.assertTrue(any("#rrggbb" in error for error in check_storyboard(bad_color)))

    def test_math_rejects_a_wrong_derivative_and_unknown_components(self):
        plan = storyboard("derivative-x2")
        plan["checks"]["derivative"] = "3*x"
        self.assertTrue(any("not 3*x" in error for error in check_storyboard(plan)))
        plan = storyboard("derivative-x2")
        plan["beats"][0]["components"] = ["axes", "fluxCapacitor"]
        self.assertTrue(any("fluxCapacitor" in error for error in check_storyboard(plan)))

    def test_series_partial_sums_and_a_biology_storyboard_without_a_pump(self):
        plan = storyboard("derivative-x2")
        plan["checks"] = {
            "kind": "series", "term": "1/k", "index": "k",
            "partial_sums": ["1", "3/2", "5/2"],
        }
        self.assertTrue(any("not 5/2" in error for error in check_storyboard(plan)))
        plan = storyboard("sodium-potassium-pump")
        del plan["stoichiometry"]
        self.assertEqual(check_storyboard(plan), [])

    def test_biology_rejects_a_missing_license(self):
        plan = storyboard("sodium-potassium-pump")
        del plan["license"]
        self.assertTrue(any("license" in error for error in check_storyboard(plan)))

    def test_unknown_domain_is_rejected(self):
        plan = {"domain": "alchemy", "beats": [{"narration": "Lead into gold."}]}
        self.assertTrue(any("Unknown domain" in error for error in check_storyboard(plan)))


class RegistryTests(unittest.TestCase):
    def test_registry_matches_modules_docs_and_skill(self):
        reg = registry()
        skill = (ROOT / "skills/explain/SKILL.md").read_text(encoding="utf-8")
        api = (ROOT / "skills/explain/references/components.md").read_text(encoding="utf-8")
        for domain, meta in reg["domains"].items():
            self.assertIn(domain, skill)
            self.assertTrue((ROOT / meta["pipeline"]).is_file(), meta["pipeline"])
        for name, module in reg["modules"].items():
            self.assertTrue((ROOT / module["path"]).is_file())
            exported = exports(module["path"])
            for component_id, function_name in module["components"].items():
                self.assertIn(function_name, exported, f"{name}.{function_name}")
                self.assertIn(component_id, api)
                self.assertIn(function_name, api)
        palettes = subprocess.check_output(
            ["node", "--input-type=module", "-e",
             "import { PALETTES } from './components/shared/core.mjs';"
             "console.log(Object.keys(PALETTES).sort().join(','))"],
            cwd=ROOT, text=True).strip()
        self.assertEqual(palettes.split(","), sorted(reg["palettes"]))

    def test_scenes_import_only_through_the_marker_and_avoid_random(self):
        for relative in (
            "components/shared/core.mjs",
            "components/math/math.mjs",
            "components/biology/biology.mjs",
            "components/software/software.mjs",
            "components/product/product.mjs",
            "examples/derivative-x2/scene.html",
            "examples/sodium-potassium-pump/scene.html",
            "examples/how-explain-works/scene.html",
            "examples/smart-home-assistant/scene.html",
        ):
            text = (ROOT / relative).read_text(encoding="utf-8")
            self.assertNotIn("Math.random", text, relative)
            self.assertNotIn("Date.now", text, relative)
        derivative = (ROOT / "examples/derivative-x2/scene.html").read_text(encoding="utf-8")
        pump = (ROOT / "examples/sodium-potassium-pump/scene.html").read_text(encoding="utf-8")
        self.assertIn("x * x", derivative)
        self.assertEqual(storyboard("derivative-x2")["checks"]["expression"], "x**2")
        self.assertIn("stoich.na_out", pump)
        self.assertEqual(storyboard("sodium-potassium-pump")["stoichiometry"], {"na_out": 3, "k_in": 2, "atp": 1})

    def test_assembler_inlines_modules_and_leaves_marker_free_scenes_alone(self):
        untouched = "<html><body><!--EXPLAIN_TIMELINE--><script></script></body></html>"
        self.assertEqual(inline_components(untouched, ROOT), untouched)
        software = inline_components(
            (ROOT / "examples/how-explain-works/scene.html").read_text(encoding="utf-8"), ROOT)
        self.assertIn("const Explain =", software)
        self.assertIn("const ExplainSoftware =", software)
        self.assertNotIn("<!--EXPLAIN_COMPONENTS", software)
        scene = (ROOT / "examples/derivative-x2/scene.html").read_text(encoding="utf-8")
        inlined = inline_components(scene, ROOT)
        self.assertEqual(inlined.count("<!--EXPLAIN_TIMELINE-->"), 1)
        self.assertNotIn("<!--EXPLAIN_COMPONENTS", inlined)
        self.assertIn("const Explain =", inlined)
        self.assertIn("const ExplainMath =", inlined)
        script = inlined.split("<script>", 1)[1].split("</script>", 1)[0]
        with tempfile.TemporaryDirectory() as temp:
            script_path = Path(temp) / "inlined.js"
            script_path.write_text(script, encoding="utf-8")
            subprocess.check_call(["node", "--check", str(script_path)])
        biology = inline_components((ROOT / "examples/sodium-potassium-pump/scene.html").read_text(encoding="utf-8"), ROOT)
        self.assertIn("const ExplainBiology =", biology)
        product = inline_components((ROOT / "examples/smart-home-assistant/scene.html").read_text(encoding="utf-8"), ROOT)
        self.assertIn("const Explain =", product)
        self.assertIn("const ExplainSoftware =", product)
        self.assertIn("const ExplainProduct =", product)
        self.assertNotIn("<!--EXPLAIN_COMPONENTS", product)
        product_script = product.split("<script>", 1)[1].split("</script>", 1)[0]
        with tempfile.TemporaryDirectory() as temp:
            script_path = Path(temp) / "product-inlined.js"
            script_path.write_text(product_script, encoding="utf-8")
            subprocess.check_call(["node", "--check", str(script_path)])

    def test_component_functions_are_deterministic(self):
        subprocess.check_call(["node", str(ROOT / "tests/component_determinism.mjs")], cwd=ROOT)


if __name__ == "__main__":
    unittest.main()
