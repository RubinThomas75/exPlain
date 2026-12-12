"""Render the worked examples far enough to pass the exporter's rewind check.

Narration is a short silent clip per beat so the check does not need a system voice.
Chrome still seeks to the first frame, away, and back, and refuses a scene that changes.
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHROME = shutil.which("google-chrome") or shutil.which("google-chrome-stable") or shutil.which("chromium")
FFMPEG = shutil.which("ffmpeg")


def silent_clips(folder, count, seconds=0.3):
    for index in range(count):
        destination = folder / f"{index + 1:03d}.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "anullsrc=channel_layout=mono:sample_rate=24000",
             "-t", str(seconds), "-c:a", "pcm_s16le", str(destination)],
            check=True)


class RewindTests(unittest.TestCase):
    def test_examples_survive_seek_and_rewind(self):
        if not CHROME or not FFMPEG:
            self.skipTest("chrome and ffmpeg are required")
        examples = ("how-explain-works", "smart-home-assistant", "derivative-x2", "sodium-potassium-pump")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in examples:
                with self.subTest(name=name):
                    plan = json_beats(ROOT / "examples" / name / "storyboard.json")
                    clips = root / name
                    clips.mkdir()
                    silent_clips(clips, plan)
                    output = root / f"{name}.mp4"
                    preview = root / f"{name}.html"
                    subprocess.run(
                        ["python3", str(ROOT / "renderers/video/export_video.py"),
                         str(ROOT / "examples" / name / "storyboard.json"), str(output),
                         "--scene", str(ROOT / "examples" / name / "scene.html"),
                         "--narration-dir", str(clips),
                         "--chrome", CHROME,
                         "--preview", str(preview)],
                        check=True, cwd=ROOT)
                    self.assertGreater(output.stat().st_size, 1000)
                    preview_text = preview.read_text(encoding="utf-8")
                    self.assertIn("explain-timeline", preview_text)
                    self.assertNotIn("<!--EXPLAIN_TIMELINE-->", preview_text)


def json_beats(path):
    import json
    return len(json.loads(path.read_text(encoding="utf-8"))["beats"])


if __name__ == "__main__":
    unittest.main()
