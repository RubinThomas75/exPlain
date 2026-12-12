"""Copy a cell's project text into the run directory, without media bytes.

    python3 evals/mcp-experiment/e2e/archive_cell.py CELL PROJECT_ID
"""

import json
import os
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from pipeline.service import Service  # noqa: E402

SKIP_SUFFIXES = {".mp4", ".wav", ".png", ".jpg", ".jpeg", ".webp"}


def archive(cell, project_id, projects_root=None):
    root = Path(projects_root or os.environ.get("EXPLAIN_PROJECTS") or "/tmp/explain-e2e")
    source = root / project_id
    if not source.is_dir():
        raise SystemExit(f"no project at {source}")
    runs = Path(os.environ.get("EXPLAIN_E2E_RUNS") or (Path(__file__).resolve().parent / "runs"))
    dest = runs / cell / "project"
    if dest.exists():
        shutil.rmtree(dest)
    for path in source.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        if "narration" in path.parts or "frames" in path.parts:
            continue
        target = dest / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    service = Service(repo=REPO, root=root)
    metrics = service.get_metrics(project_id)
    out = runs / cell / "pipeline-metrics.json"
    out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(out)
    return metrics


def main(argv):
    if len(argv) not in (3, 4):
        raise SystemExit("usage: archive_cell.py CELL PROJECT_ID [PROJECTS_ROOT]")
    archive(argv[1], argv[2], projects_root=argv[3] if len(argv) == 4 else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
