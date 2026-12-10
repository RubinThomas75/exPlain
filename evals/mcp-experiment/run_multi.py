"""Finish the multi-agent projects: lock, submit scene files, assemble.

Research and ideation were already stored by separate worker sessions.
Bio and math scenes are the locked picture split by beat. Software scenes are
the HTML files the scene builders wrote, with the research name list.
"""

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("EXPLAIN_PROJECTS", str(ROOT / "projects"))
os.environ.setdefault("EXPLAIN_RENDER_SLOTS", "2")
os.environ.pop("EXPLAIN_RENDER_STUB", None)

from evals.mcp_experiment.run_single import scene_html, storyboard_for, wait_job  # noqa: E402
from pipeline.service import Service  # noqa: E402

NAMES = {
    "Ada": "Ana", "Cho": "Cole", "Dev": "Dana", "Eve": "Evan",
    "Fay": "Finn", "Gus": "Gia", "Hana": "Hope",
}


def software_board():
    board = storyboard_for("software")
    for scene in board["scenes"]:
        for old, new in NAMES.items():
            scene["narration"] = scene["narration"].replace(old, new)
            scene["entry_state"] = scene["entry_state"].replace(old, new)
            scene["exit_state"] = scene["exit_state"].replace(old, new)
            scene["beats"][0]["narration"] = scene["beats"][0]["narration"].replace(old, new)
    return board


def run(domain):
    project = f"r2-{domain}-multi"
    svc = Service(root=Path(os.environ["EXPLAIN_PROJECTS"]))
    started = time.time()
    board = software_board() if domain == "software" else storyboard_for(domain)
    locked = svc.lock_storyboard(project, board)
    print("locked", project, locked["scenes"], locked["warnings"])
    jobs = []
    for index, scene_id in enumerate(locked["scenes"]):
        if domain == "software":
            html = (ROOT / "evals/mcp-experiment/multi/software" / f"{scene_id}.html").read_text(encoding="utf-8")
        else:
            html = scene_html(domain, index)
        jobs.append(svc.submit_scene(project, scene_id, html=html))
    renders = []
    for job in jobs:
        status = wait_job(svc, project, job)
        renders.append({"scene": job["scene_id"], "render_s": status["result"]["render_seconds"], "duration_s": status["result"]["duration_s"]})
        print("rendered", project, renders[-1])
    cut = svc.assemble_cut(project, "cut-1")
    payload = {
        "setup": "mcp-multi",
        "domain": domain,
        "started_submit": started,
        "first_cut_s_from_submit": round(time.time() - started, 3),
        "cut_duration_s": cut["duration_s"],
        "renders": renders,
        "video": cut["video"],
    }
    dest = ROOT / "evals/mcp-experiment/logs" / f"{project}-cut1.json"
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(dest, cut["duration_s"])


if __name__ == "__main__":
    run(sys.argv[1])
