"""Clock and usage marks for the end-to-end harness."""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_mark(runs):
    os.environ["EXPLAIN_E2E_RUNS"] = runs
    path = ROOT / "evals" / "mcp-experiment" / "e2e" / "mark.py"
    spec = importlib.util.spec_from_file_location("e2e_mark", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ClockTests(unittest.TestCase):
    def test_start_does_not_reset_and_usage_rejects_estimates(self):
        with tempfile.TemporaryDirectory() as temp:
            mark = load_mark(temp)
            self.assertTrue(mark.mark_start("bio-today"))
            self.assertFalse(mark.mark_start("bio-today"))
            mark.mark_event("bio-today", "stage", "brief")
            mark.record_usage("bio-today", {"input_tokens": 12, "output_tokens": 3})
            with self.assertRaises(SystemExit):
                mark.record_usage("bio-today", {"input_tokens": True})
            with self.assertRaises(SystemExit):
                mark.record_usage("bio-today", {"tokens_guess": 10})
            stored = json.loads((Path(temp) / "bio-today" / "usage.json").read_text(encoding="utf-8"))
            self.assertEqual(stored, {"input_tokens": 12, "output_tokens": 3})
            clock = (Path(temp) / "bio-today" / "clock.jsonl").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(clock), 2)
            self.assertEqual(json.loads(clock[0])["kind"], "start")


if __name__ == "__main__":
    unittest.main()
