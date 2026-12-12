"""Call one pipeline tool through the HTTP MCP server and log the call.

    python3 evals/mcp-experiment/e2e/mcp_call.py CELL TOOL '{"project_id":"..."}'
    python3 evals/mcp-experiment/e2e/mcp_call.py CELL TOOL < payload.json

EXPLAIN_MCP_URL defaults to http://127.0.0.1:8765. The log stores the tool
name, byte count, wall seconds, and ok. It does not store the request body.
"""

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from mark import _append, cell_dir


def call(cell, tool, arguments, url=None):
    import os

    url = (url or os.environ.get("EXPLAIN_MCP_URL") or "http://127.0.0.1:8765").rstrip("/")
    body = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }).encode("utf-8")
    request = urllib.request.Request(
        url + "/mcp",
        data=body,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    ok = False
    error = None
    try:
        with urllib.request.urlopen(request, timeout=3600) as response:
            raw = response.read()
        ok = True
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        error = f"http {exc.code}"
    except urllib.error.URLError as exc:
        raw = b""
        error = str(exc.reason)
    elapsed = round(time.perf_counter() - started, 3)
    payload = None
    err_text = None
    if raw:
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            ok = False
            error = error or "invalid json"
            err_text = raw.decode("utf-8", errors="replace")
    if isinstance(payload, dict):
        if payload.get("error"):
            ok = False
            err_obj = payload["error"]
            err_text = err_obj.get("message") if isinstance(err_obj, dict) else str(err_obj)
            error = error or (err_text or "jsonrpc error")[:500]
        else:
            result = payload.get("result")
            if isinstance(result, dict) and result.get("isError"):
                ok = False
                text = ""
                for item in result.get("content") or []:
                    text += item.get("text") or ""
                err_text = text or json.dumps(payload)
                error = error or err_text[:500]
    _append(cell_dir(cell) / "mcp-calls.jsonl", {
        "t": time.time(),
        "tool": tool,
        "bytes": len(body),
        "wall_s": elapsed,
        "ok": ok and error is None,
        "error": error,
    })
    if error and not raw:
        print(error, file=sys.stderr)
        return 1
    if not ok:
        print(err_text or error or json.dumps(payload), file=sys.stderr)
        return 1
    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


def main(argv):
    if len(argv) not in (3, 4):
        raise SystemExit("usage: mcp_call.py CELL TOOL [JSON]")
    cell, tool = argv[1], argv[2]
    if len(argv) == 4:
        arguments = json.loads(argv[3])
    else:
        raw = sys.stdin.read()
        arguments = json.loads(raw) if raw.strip() else {}
    if not isinstance(arguments, dict):
        raise SystemExit("tool arguments must be a JSON object")
    return call(cell, tool, arguments)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
