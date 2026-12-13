"""Export one today-workflow scene and write measured render and TTS times.

The picture and the storyboard come from the caller. This only runs the
existing exporter, through pipeline.render.render_version, and records the
timings that function returns.

    python3 evals/mcp-experiment/e2e/export_today.py CELL PLAN SCENE OUT
"""

import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from pipeline.render import render_version  # noqa: E402


def export(cell, plan_path, scene_path, out_path, work_root=None):
    plan_path = Path(plan_path)
    scene_path = Path(scene_path)
    out_path = Path(out_path)
    work_root = Path(work_root or f"/tmp/explain-e2e/today/{cell}")
    work_root.mkdir(parents=True, exist_ok=True)
    attempt = 1
    while (work_root / f"attempt-{attempt:03d}").exists():
        attempt += 1
    version = work_root / f"attempt-{attempt:03d}"
    version.mkdir()
    shutil.copyfile(plan_path, version / "plan.json")
    shutil.copyfile(scene_path, version / "scene.html")
    result = render_version(version, repo=REPO)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(result["video"], out_path)
    timing = {
        "attempt": attempt,
        "out": str(out_path),
        "render_seconds": result["render_seconds"],
        "cpu_seconds": result["cpu_seconds"],
        "tts_wall_seconds": result["tts_wall_seconds"],
        "tts_cpu_seconds": result["tts_cpu_seconds"],
        "duration_s": result["duration_s"],
        "narration": result["narration"],
        "started": result["started"],
        "finished": result["finished"],
    }
    log = work_root / "timings.jsonl"
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(timing) + "\n")
    print(json.dumps(timing, indent=2))
    return timing


def main(argv):
    if len(argv) != 5:
        raise SystemExit("usage: export_today.py CELL PLAN SCENE OUT")
    export(argv[1], argv[2], argv[3], argv[4])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
