"""Append a clock mark or a measured usage integer for one end-to-end cell.

    python3 evals/mcp-experiment/e2e/mark.py CELL start
    python3 evals/mcp-experiment/e2e/mark.py CELL stage NAME
    python3 evals/mcp-experiment/e2e/mark.py CELL orch NAME
    python3 evals/mcp-experiment/e2e/mark.py CELL usage '{"input_tokens": 10}'
    python3 evals/mcp-experiment/e2e/mark.py CELL end

Wall times are time.time() seconds. A second start does not reset the clock.
usage accepts only integer fields the caller measured. Booleans and strings fail.
"""

import fcntl
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("EXPLAIN_E2E_RUNS") or (Path(__file__).resolve().parent / "runs"))
USAGE_FIELDS = (
    "input_tokens",
    "output_tokens",
    "cached_tokens",
    "agent_turns",
    "model_calls",
    "sessions",
)


def cell_dir(cell):
    if not cell or "/" in cell or cell.startswith("."):
        raise SystemExit(f"bad cell id {cell!r}")
    folder = ROOT / cell
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _append(path, record):
    with path.open("a", encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        handle.write(json.dumps(record, sort_keys=True) + "\n")
        handle.flush()
        fcntl.flock(handle, fcntl.LOCK_UN)


def _read_jsonl(path):
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def mark_start(cell):
    folder = cell_dir(cell)
    path = folder / "clock.jsonl"
    if any(row.get("kind") == "start" for row in _read_jsonl(path)):
        return False
    _append(path, {"kind": "start", "t": time.time(), "name": "prompt"})
    return True


def mark_event(cell, kind, name):
    if kind not in ("stage", "orch", "end"):
        raise SystemExit(f"bad kind {kind}")
    if not name or not str(name).strip():
        raise SystemExit("missing name")
    _append(cell_dir(cell) / "clock.jsonl", {"kind": kind, "name": name, "t": time.time()})
    return True


def record_usage(cell, payload):
    if not isinstance(payload, dict):
        raise SystemExit("usage payload must be an object")
    unknown = sorted(set(payload) - set(USAGE_FIELDS))
    if unknown:
        raise SystemExit(f"unknown usage fields: {', '.join(unknown)}")
    cleaned = {}
    for key, value in payload.items():
        if isinstance(value, bool) or not isinstance(value, int):
            raise SystemExit(f"{key} must be an integer measured by the runtime, not {value!r}")
        cleaned[key] = value
    path = cell_dir(cell) / "usage.json"
    with path.open("a+", encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        handle.seek(0)
        raw = handle.read()
        current = json.loads(raw) if raw.strip() else {}
        current.update(cleaned)
        handle.seek(0)
        handle.truncate()
        json.dump(current, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        fcntl.flock(handle, fcntl.LOCK_UN)
    return cleaned


def main(argv):
    if len(argv) < 3:
        raise SystemExit("usage: mark.py CELL start|stage|orch|usage|end [NAME|JSON]")
    cell, command = argv[1], argv[2]
    if command == "start":
        mark_start(cell)
        return 0
    if command == "end":
        mark_event(cell, "end", "final")
        return 0
    if command in ("stage", "orch"):
        if len(argv) != 4:
            raise SystemExit(f"usage: mark.py CELL {command} NAME")
        mark_event(cell, command, argv[3])
        return 0
    if command == "usage":
        if len(argv) != 4:
            raise SystemExit("usage: mark.py CELL usage JSON")
        record_usage(cell, json.loads(argv[3]))
        return 0
    raise SystemExit(f"unknown command {command}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
