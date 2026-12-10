"""Print stage spans from a cell clock. Spans use wall-clock unix seconds.

    python3 evals/mcp-experiment/e2e/summarize.py CELL
"""

import json
import sys
from pathlib import Path


def load(cell):
    folder = Path(__file__).resolve().parent / "runs" / cell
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


def stage_durations(clock):
    """Stage marks are completion times. Each duration ends at that mark."""
    marks = [row for row in clock if row.get("kind") in ("start", "stage")]
    out = []
    for earlier, later in zip(marks, marks[1:]):
        if later.get("kind") != "stage":
            continue
        out.append({
            "name": later.get("name"),
            "seconds": round(later["t"] - earlier["t"], 3),
        })
    return out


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
    total = None
    if start is not None and final is not None:
        total = round(final - start, 3)
    elif start is not None and ends:
        total = round(ends[-1]["t"] - start, 3)
    by_tool = {}
    for call in calls:
        name = call.get("tool") or "?"
        by_tool[name] = by_tool.get(name, 0) + 1
    def span(a, b):
        if a is None or b is None:
            return None
        return round(b - a, 3)

    return {
        "cell": cell,
        "wall_s": total,
        "time_to_first_cut_s": span(start, first),
        "review_to_revised_s": span(review, final),
        "stages": stage_durations(clock),
        "usage": usage,
        "mcp_calls": len(calls),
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
