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


def spans(clock, kind):
    rows = [row for row in clock if row.get("kind") == kind]
    out = []
    for earlier, later in zip(rows, rows[1:]):
        out.append({
            "name": earlier.get("name"),
            "seconds": round(later["t"] - earlier["t"], 3),
        })
    return out


def summary(cell):
    clock, usage, calls = load(cell)
    starts = [row for row in clock if row.get("kind") == "start"]
    ends = [row for row in clock if row.get("kind") == "end"]
    total = None
    if starts and ends:
        total = round(ends[-1]["t"] - starts[0]["t"], 3)
    by_tool = {}
    for call in calls:
        name = call.get("tool") or "?"
        by_tool[name] = by_tool.get(name, 0) + 1
    return {
        "cell": cell,
        "wall_s": total,
        "orch": spans(clock, "orch"),
        "stages": spans(clock, "stage"),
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
