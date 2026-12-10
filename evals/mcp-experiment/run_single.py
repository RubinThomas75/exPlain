"""Run one concept through the scene pipeline as a single agent.

The scene HTML is the today scene with the beat index fixed, so each scene is
one beat of that picture. Research and ideation are written here, then the
tools do the lock, the renders, and the cut.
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

from pipeline.service import Service  # noqa: E402

PROMPTS = json.loads((ROOT / "evals/mcp-experiment/prompts.json").read_text(encoding="utf-8"))
BY_ID = {item["id"]: item for item in PROMPTS["prompts"]}

ENTRIES = {
    "air": ("Empty black frame.", "An enlarged alveolus with oxygen markers inside."),
    "wall": ("An enlarged alveolus with oxygen markers inside.", "Markers have crossed a white bilayer into the blood side."),
    "heme": ("Markers have crossed a white bilayer into the blood side.", "A red cell shows four filled hemoglobin sites."),
    "path": ("A red cell shows four filled hemoglobin sites.", "The same picture, with the path named air, wall, blood, hemoglobin."),
    "half": ("Empty black frame.", "A bar of length one, the first half colored."),
    "pieces": ("A bar of length one, the first half colored.", "Half, quarter, and eighth colored, a white remainder."),
    "leftover": ("Half, quarter, and eighth colored, a white remainder.", "A red leftover labeled under the end of the bar."),
    "approach": ("A red leftover labeled under the end of the bar.", "The bar plus a curve of partial sums approaching one."),
    "sorted": ("Empty black frame.", "Eight sorted names, Eve marked as the target."),
    "first-cut": ("Eight sorted names, Eve marked as the target.", "Ada through Dev grey, the rest still in play."),
    "found": ("Ada through Dev grey, the rest still in play.", "Only Eve still in play."),
    "loop": ("Only Eve still in play.", "The same names, with the loop written underneath."),
}


def scene_html(domain, index):
    html = (ROOT / "evals/mcp-experiment/today" / domain / "scene.html").read_text(encoding="utf-8")
    needle = "const index = clock.index;"
    if needle not in html:
        raise SystemExit(f"{domain} scene has no index assignment")
    return html.replace(needle, f"const index = {index};", 1)


def storyboard_for(domain):
    source = json.loads((ROOT / "evals/mcp-experiment/today" / domain / "storyboard.json").read_text(encoding="utf-8"))
    brief = BY_ID[domain]
    scenes = []
    for index, beat in enumerate(source["beats"]):
        entry, exit_state = ENTRIES[beat["id"]]
        scenes.append({
            "id": beat["id"],
            "purpose": beat["takeaway"],
            "narration": beat["narration"],
            "duration_s": 28,
            "entry_state": entry,
            "exit_state": exit_state,
            "approach": "custom",
            "components": beat["components"],
            "beats": [beat],
        })
    board = {
        "title": source["title"],
        "domain": source["domain"],
        "palette": "manim",
        "seed": source["seed"],
        "voice": "af_heart",
        "tts": "auto",
        "visual_style": {
            "camera": "locked",
            "palette": "manim",
            "typeface": "Computer Modern",
            "color_bind": source["color_bind"],
        },
        "color_bind": source["color_bind"],
        "scenes": scenes,
    }
    for key in ("style", "concept", "license", "sources", "principles", "objectives", "misconceptions", "scale", "time_scale", "prereqs", "checks"):
        if key in source:
            board[key] = source[key]
    board["brief_echo"] = brief["prompt"]
    return board


def plans(domain):
    if domain == "bio":
        return (
            {
                "id": "one-sac", "title": "One alveolus", "angle": "example",
                "key_ideas": ["Air reaches an alveolus", "Oxygen crosses a thin wall", "Hemoglobin binds four"],
                "order": ["Show the sac", "Cross the wall", "Fill four sites", "Name the path"],
                "leave_out": ["Partial-pressure numbers", "Carbon dioxide", "Breathing muscles"],
                "central_visual": "One enlarged alveolus, a bilayer, markers crossing, four sites on a red cell.",
            },
            {
                "id": "doorway", "title": "A crowded doorway", "angle": "analogy",
                "key_ideas": ["A crowd in a room", "A door that does not push", "Seats on a bus"],
                "order": ["The room", "The door", "The seats"],
                "leave_out": ["The actual membrane"],
                "central_visual": "People walking through a doorway because the hall is less crowded.",
                "what_it_costs": "Molecules do not choose, so the analogy keeps apologizing.",
            },
            "one-sac",
            "The sac and the wall are drawable with the membrane component. The doorway keeps explaining that it is not really a door.",
        )
    if domain == "math":
        return (
            {
                "id": "unit-bar", "title": "A bar of length one", "angle": "example",
                "key_ideas": ["Color half", "Color half of what remains", "The leftover shrinks to nothing"],
                "order": ["The first half", "Quarter and eighth", "The leftover", "Partial sums on a graph"],
                "leave_out": ["Ratio tests", "Other series"],
                "central_visual": "A bar of length one filled by halves, then the partial sums climbing toward one.",
            },
            {
                "id": "unknown-s", "title": "Solve for the sum", "angle": "derivation",
                "key_ideas": ["Call the sum s", "s equals one half plus half of s", "So s is one"],
                "order": ["Name s", "Write the equation", "Solve"],
                "leave_out": ["The picture of the leftover"],
                "central_visual": "The equation s = 1/2 + s/2 sliding to s = 1.",
                "what_it_costs": "The audience knows fractions, not an unknown infinite sum.",
            },
            "unit-bar",
            "The bar shows the leftover. The algebra is a later trick.",
        )
    return (
        {
            "id": "name-cards", "title": "Eight sorted names", "angle": "example",
            "key_ideas": ["The list is sorted", "The middle name discards a half", "Eve is what remains"],
            "order": ["Show the names", "Discard the left", "Discard the right", "Write the loop"],
            "leave_out": ["Big-O notation", "Recursion"],
            "central_visual": "Eight name cards, discarded halves in grey, Eve in yellow.",
        },
        {
            "id": "code-first", "title": "The loop first", "angle": "derivation",
            "key_ideas": ["lo and hi", "mid", "move an end"],
            "order": ["Show the code", "Then a list"],
            "leave_out": ["A worked name"],
            "central_visual": "The three assignments that move lo and hi.",
            "what_it_costs": "The audience was asked to see a half thrown away, not to read a loop cold.",
        },
        "name-cards",
        "The cards make the discarded half obvious. The loop is the last scene.",
    )


def wait_job(svc, project, job, timeout=900):
    status = svc.get_job_status(project, job["job_id"], wait_s=timeout)
    if status.get("status") != "done":
        raise SystemExit(f"{project} {job['scene_id']} failed: {status.get('error')}")
    return status


def run(domain):
    brief = BY_ID[domain]
    project = f"r2-{domain}-single"
    svc = Service(root=Path(os.environ["EXPLAIN_PROJECTS"]))
    started = time.time()
    if (svc.root / project).exists():
        raise SystemExit(f"{project} already exists")
    svc.create_project(project, brief["prompt"][:70])
    svc.write_brief(project, brief["prompt"], brief["audience"], brief["target_length_s"], brief["takeaway"], "transcript")
    svc.add_research(project, "from the prompt", "The session asks for about two minutes, for the stated audience, ending on the stated takeaway. No extra sources beyond that prompt and the domain library.", sources=["session prompt"])
    svc.add_research(project, "summary", brief["takeaway"] + " Built from the session prompt. " + brief["prompt"], kind="summary")
    first, second, selected, why = plans(domain)
    svc.add_ideation_plan(project, first)
    svc.add_ideation_plan(project, second)
    strong = {"clarity": 5, "motion": 5, "visual": 5, "omissions": 4, "order": 5, "faithfulness": 5, "sceneability": 5, "note": "The change carries the idea."}
    weak = {"clarity": 3, "motion": 3, "visual": 3, "omissions": 3, "order": 3, "faithfulness": 4, "sceneability": 3, "note": "Harder to follow."}
    svc.score_ideation(project, [dict(strong, plan_id=first["id"]), dict(weak, plan_id=second["id"])], selected, why)
    locked = svc.lock_storyboard(project, storyboard_for(domain))
    print("locked", locked["scenes"], locked["warnings"])
    jobs = []
    for index, scene_id in enumerate(locked["scenes"]):
        jobs.append(svc.submit_scene(project, scene_id, html=scene_html(domain, index)))
    renders = []
    for job in jobs:
        status = wait_job(svc, project, job)
        renders.append({"scene": job["scene_id"], "version": job["version"], "render_s": status["result"]["render_seconds"], "duration_s": status["result"]["duration_s"]})
        print("rendered", renders[-1])
    cut = svc.assemble_cut(project, "cut-1")
    print("cut1", cut["duration_s"])
    # The reviewer fix is applied by the caller via replace_scene. Record the first cut time.
    metrics = {
        "setup": "mcp-single",
        "domain": domain,
        "started": started,
        "first_cut_at": time.time(),
        "first_cut_s": round(time.time() - started, 3),
        "cut_duration_s": cut["duration_s"],
        "renders": renders,
        "video": cut["video"],
    }
    dest = ROOT / "evals/mcp-experiment/logs" / f"{project}-cut1.json"
    dest.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(dest)
    return metrics


if __name__ == "__main__":
    run(sys.argv[1])
