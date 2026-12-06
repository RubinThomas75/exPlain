"""Export one eval set (baseline or improved) to MP4s and contact sheets.

Usage:
    python3 evals/export_set.py baseline /tmp/explain-evals/baseline
    python3 evals/export_set.py improved /tmp/explain-evals/improved
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "renderers" / "video"))

from explain.video_domains import check_storyboard  # noqa: E402
from tts import load_narrator  # noqa: E402
import json


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 evals/export_set.py <baseline|improved> <output-dir>")
    which, raw_out = sys.argv[1:]
    source = ROOT / "evals" / which
    if not source.is_dir():
        raise SystemExit(f"No eval set at {source}")
    output = Path(raw_out)
    output.mkdir(parents=True, exist_ok=True)
    chrome = subprocess.check_output(["bash", "-lc", "command -v google-chrome || command -v chromium"], text=True).strip()
    plans = []
    for story in sorted(source.glob("*/storyboard.json")):
        plan = json.loads(story.read_text(encoding="utf-8"))
        errors = check_storyboard(plan)
        if errors:
            raise SystemExit(f"{story}:\n" + "\n".join(errors))
        plans.append((story.parent.name, story, story.parent / "scene.html", plan))

    narrator = load_narrator("kokoro", "af_heart")
    for name, _story, _scene, plan in plans:
        audio = output / name / "audio"
        audio.mkdir(parents=True, exist_ok=True)
        for index, beat in enumerate(plan["beats"], start=1):
            destination = audio / f"{index:03d}.wav"
            if not destination.exists():
                narrator.synthesize(beat["narration"], destination)
                print(f"spoke {which}/{name} beat {index}", flush=True)

    for name, story, scene, _plan in plans:
        folder = output / name
        video = folder / f"{name}.mp4"
        preview = folder / "preview.html"
        if video.exists():
            print(f"keep {video}", flush=True)
        else:
            subprocess.run(
                ["python3", str(ROOT / "renderers/video/export_video.py"),
                 str(story), str(video),
                 "--scene", str(scene),
                 "--narration-dir", str(folder / "audio"),
                 "--chrome", chrome,
                 "--preview", str(preview)],
                check=True, cwd=ROOT,
            )
            print(f"exported {video}", flush=True)
        sheet = folder / "contact.jpg"
        if not sheet.exists():
            # One sheet. 8×6 holds 96 seconds at two stills per second.
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(video),
                 "-vf", "fps=1/2,scale=240:-1,tile=8x6",
                 "-frames:v", "1", str(sheet)],
                check=True,
            )
            print(f"sheet {sheet}", flush=True)


if __name__ == "__main__":
    main()
