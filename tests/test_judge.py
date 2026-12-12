"""The optional video judge fills its prompt and does not require an API key."""

import os
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals" / "judge"))

import run_judge  # noqa: E402


class JudgePromptTests(unittest.TestCase):
    def test_prompt_file_keeps_the_sample_grades_and_the_math_note(self):
        text = (ROOT / "evals/judge/prompt.md").read_text(encoding="utf-8")
        self.assertIn("smoothness, elegance, creativity, clarity, narration sync, and visual design", text)
        self.assertIn("{QUESTION}", text)
        self.assertIn("{DOMAIN_NOTE}", text)
        filled = run_judge.fill_prompt("What is DNA?", "biology")
        self.assertIn("What is DNA?", filled)
        self.assertNotIn("{QUESTION}", filled)
        self.assertNotIn("term morphing", filled)
        math = run_judge.fill_prompt("Why does the harmonic series diverge?", "math")
        self.assertIn("term morphing", math)
        product = run_judge.fill_prompt("How does a personal assistant book a repair?", "product")
        self.assertIn("product-domain", product)
        self.assertNotIn("term morphing", product)

    def test_missing_key_is_a_blank_string(self):
        saved = {name: os.environ.pop(name, None) for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY")}
        try:
            self.assertEqual(run_judge.api_key(), "")
        finally:
            for name, value in saved.items():
                if value is not None:
                    os.environ[name] = value


if __name__ == "__main__":
    unittest.main()
