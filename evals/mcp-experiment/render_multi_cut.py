"""Lock an existing r2 multi project and render its scenes one at a time."""

import importlib.util
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ["EXPLAIN_PROJECTS"] = str(ROOT / "projects")
os.environ["EXPLAIN_RENDER_SLOTS"] = "1"

spec = importlib.util.spec_from_file_location("run_single", ROOT / "evals/mcp-experiment/run_single.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

from pipeline.service import Service  # noqa: E402


def main(domain):
    project = f"r2-{domain}-multi"
    svc = Service(root=ROOT / "projects")
    if domain == "software" and not (svc.root / project / "research" / "summary.md").exists():
        svc.add_research(
            project, "summary",
            "On Ada through Hana, looking for Eve, the mids are Dev, then Fay, then Eve. "
            "The Fay step discards three names, not an even half. The loop can do that only "
            "because the list is sorted. Source: worked-example and loop notes.",
            kind="summary",
        )
        svc.score_ideation(project, [
            {"plan_id": "name-cards", "clarity": 5, "motion": 5, "visual": 5, "omissions": 4,
             "order": 5, "faithfulness": 5, "sceneability": 5, "note": "The discards match the real mids."},
            {"plan_id": "code-motion", "clarity": 3, "motion": 4, "visual": 3, "omissions": 4,
             "order": 3, "faithfulness": 5, "sceneability": 5, "note": "The lines move, and this audience needed the cards first."},
        ], "name-cards", "The cards show the real discards. The loop can follow.")
    started = time.time()
    locked = svc.lock_storyboard(project, mod.storyboard_for(domain))
    print("locked", locked["scenes"], flush=True)
    jobs = [svc.submit_scene(project, sid, html=mod.scene_html(domain, i)) for i, sid in enumerate(locked["scenes"])]
    renders = []
    for job in jobs:
        status = mod.wait_job(svc, project, job)
        renders.append({
            "scene": job["scene_id"],
            "render_s": status["result"]["render_seconds"],
            "cpu_s": status["result"]["cpu_seconds"],
            "duration_s": status["result"]["duration_s"],
        })
        print("rendered", renders[-1], flush=True)
    cut = svc.assemble_cut(project, "cut-1")
    payload = {
        "domain": domain, "started": started, "finished_cut1": time.time(),
        "renders": renders, "cut_s": cut["duration_s"], "video": cut["video"],
    }
    Path(f"/tmp/explain-rerun/{domain}-multi-cut1.json").write_text(json.dumps(payload, indent=2) + "\n")
    print("CUT", cut["duration_s"])


if __name__ == "__main__":
    main(sys.argv[1])
