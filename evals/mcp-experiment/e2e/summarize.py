"""Print stage spans from a cell clock. Spans use wall-clock unix seconds.

    python3 evals/mcp-experiment/e2e/summarize.py CELL
"""

import json
import os
import sys
from pathlib import Path


STAGE_START_NAMES = {
    "brief": ("brief-start",),
    "research": ("research-start",),
    "ideation": ("ideation-start",),
    "pick": ("pick-start", "judge-start"),
    "visual-plan": ("visual-plan-start",),
    "storyboard": ("storyboard-start",),
    "build": ("build-start",),
    "first-cut": ("first-cut-start",),
    "review": ("review-start",),
    "revised-cut": ("revised-cut-start",),
}


def runs_root():
    return Path(os.environ.get("EXPLAIN_E2E_RUNS") or (Path(__file__).resolve().parent / "runs"))


def load(cell):
    folder = runs_root() / cell
    clock = []
    path = folder / "clock.jsonl"
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                clock.append(json.loads(line))
    usage = {}
    usage_path = folder / "usage.json"
    if usage_path.is_file():
        usage = json.loads(usage_path.read_text(encoding="utf-8"))
    calls = []
    call_path = folder / "mcp-calls.jsonl"
    if call_path.is_file():
        for line in call_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                calls.append(json.loads(line))
    return clock, usage, calls


def _stage_start_mark(clock, stage_name, after_t, before_t):
    candidates = set(STAGE_START_NAMES.get(stage_name, (f"{stage_name}-start",)))
    matches = [
        row for row in clock
        if row.get("kind") == "orch"
        and row.get("name") in candidates
        and after_t <= row["t"] <= before_t
    ]
    return matches[0] if matches else None


def stage_breakdown(clock):
    """Separate active stage spans (orch *-start -> stage *) from inter-stage handoff gaps."""
    marks = [row for row in clock if row.get("kind") in ("start", "stage")]
    stages = []
    gaps = []
    for earlier, later in zip(marks, marks[1:]):
        if later.get("kind") != "stage":
            continue
        stage_name = later.get("name")
        span_s = round(later["t"] - earlier["t"], 3)
        start_mark = _stage_start_mark(clock, stage_name, earlier["t"], later["t"])
        if start_mark is not None:
            gap_s = round(start_mark["t"] - earlier["t"], 3)
            active_s = round(later["t"] - start_mark["t"], 3)
            gaps.append({
                "from": earlier.get("name"),
                "to": start_mark.get("name"),
                "stage": stage_name,
                "seconds": gap_s,
            })
        else:
            gap_s = 0.0
            active_s = span_s
        stages.append({
            "name": stage_name,
            "seconds": span_s,
            "active_s": active_s,
            "handoff_gap_s": gap_s,
        })
    return stages, gaps


def stage_durations(clock):
    """Stage marks are completion times. Each duration ends at that mark."""
    stages, _ = stage_breakdown(clock)
    return stages


def _mark(clock, kind, name):
    found = [row for row in clock if row.get("kind") == kind and row.get("name") == name]
    return found[-1]["t"] if found else None


def summary(cell):
    clock, usage, calls = load(cell)
    starts = [row for row in clock if row.get("kind") == "start"]
    ends = [row for row in clock if row.get("kind") == "end"]
    start = starts[0]["t"] if starts else None
    final = _mark(clock, "stage", "revised-cut")
    first = _mark(clock, "stage", "first-cut")
    review = _mark(clock, "stage", "review")
    ideation = _mark(clock, "stage", "ideation")
    pick = _mark(clock, "stage", "pick")
    total = None
    terminal_stage = None
    if start is not None and final is not None:
        total = round(final - start, 3)
        terminal_stage = "revised-cut"
    elif start is not None and ends:
        total = round(ends[-1]["t"] - start, 3)
        terminal_stage = "end"
    elif start is not None and pick is not None:
        total = round(pick - start, 3)
        terminal_stage = "pick"
    by_tool = {}
    failed_calls = 0
    for call in calls:
        name = call.get("tool") or "?"
        by_tool[name] = by_tool.get(name, 0) + 1
        if call.get("ok") is False:
            failed_calls += 1

    def span(a, b):
        if a is None or b is None:
            return None
        return round(b - a, 3)

    stages, gaps = stage_breakdown(clock)
    return {
        "cell": cell,
        "wall_s": total,
        "terminal_stage": terminal_stage,
        "prompt_to_ideation_s": span(start, ideation),
        "ideation_to_pick_s": span(ideation, pick),
        "prompt_to_pick_s": span(start, pick),
        "time_to_first_cut_s": span(start, first),
        "review_to_revised_s": span(review, final),
        "stages": stages,
        "handoff_gaps": gaps,
        "handoff_gap_total_s": round(sum(item["seconds"] for item in gaps), 3),
        "usage": usage,
        "mcp_calls": len(calls),
        "mcp_calls_failed": failed_calls,
        "mcp_calls_by_tool": by_tool,
        "mcp_call_wall_s": round(sum(float(call.get("wall_s") or 0) for call in calls), 3),
    }


def main(argv):
    if len(argv) != 2:
        raise SystemExit("usage: summarize.py CELL")
    json.dump(summary(argv[1]), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
