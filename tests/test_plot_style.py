"""Graphs go through plotFunction. Scenes do not ship freehand curves."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HAND_DRAWN = re.compile(r"(?:[LC]\s+-?\d+(?:\.\d+)?\s+-?\d+(?:\.\d+)?\s*){8,}")
FREEHAND_POINTS = re.compile(r"\{\s*x\s*:\s*-?\d+(?:\.\d+)?\s*,\s*y\s*:\s*-?\d+(?:\.\d+)?")


def scenes():
    found = list((ROOT / "examples").glob("*/scene.html"))
    found += list((ROOT / "evals" / "improved").glob("*/scene.html"))
    return found


class PlotStyleTests(unittest.TestCase):
    def test_scenes_do_not_embed_a_freehand_curve(self):
        for path in scenes():
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(HAND_DRAWN.search(text), f"{path} hardcodes a long curve path")
            if "polylinePath" in text and "plotFunction" not in text:
                points = FREEHAND_POINTS.findall(text)
                self.assertLess(len(points), 12, f"{path} draws a curve from freehand points")

    def test_graph_scenes_call_plot_function(self):
        for relative in (
            "examples/plot-x2/scene.html",
            "examples/derivative-x2/scene.html",
            "evals/improved/derivative/scene.html",
            "evals/improved/harmonic/scene.html",
            "evals/improved/neuron/scene.html",
        ):
            text = (ROOT / relative).read_text(encoding="utf-8")
            self.assertIn("plotFunction", text, relative)
            self.assertNotIn("cameraDrift", text, relative)
            self.assertNotIn("idle(", text, relative)


if __name__ == "__main__":
    unittest.main()
