"""Clock and usage marks for the end-to-end harness."""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_mark(runs):
    os.environ["EXPLAIN_E2E_RUNS"] = runs
    path = ROOT / "evals" / "mcp-experiment" / "e2e" / "mark.py"
    spec = importlib.util.spec_from_file_location("e2e_mark", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ClockTests(unittest.TestCase):
    def test_start_does_not_reset_and_usage_rejects_estimates(self):
        with tempfile.TemporaryDirectory() as temp:
            mark = load_mark(temp)
            self.assertTrue(mark.mark_start("bio-today"))
            self.assertFalse(mark.mark_start("bio-today"))
            mark.mark_event("bio-today", "stage", "brief")
            mark.record_usage("bio-today", {"input_tokens": 12, "output_tokens": 3})
            with self.assertRaises(SystemExit):
                mark.record_usage("bio-today", {"input_tokens": True})
            with self.assertRaises(SystemExit):
                mark.record_usage("bio-today", {"tokens_guess": 10})
            stored = json.loads((Path(temp) / "bio-today" / "usage.json").read_text(encoding="utf-8"))
            self.assertEqual(stored, {"input_tokens": 12, "output_tokens": 3})
            clock = (Path(temp) / "bio-today" / "clock.jsonl").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(clock), 2)
            self.assertEqual(json.loads(clock[0])["kind"], "start")

    def test_summarize_separates_handoff_gaps_supports_pick_and_honors_env(self):
        with tempfile.TemporaryDirectory() as temp:
            prev = os.environ.get("EXPLAIN_E2E_RUNS")
            os.environ["EXPLAIN_E2E_RUNS"] = temp
            try:
                folder = Path(temp) / "math-cell"
                folder.mkdir(parents=True)
                rows = [
                    {"kind": "start", "name": "prompt", "t": 100.0},
                    {"kind": "stage", "name": "brief", "t": 100.5},
                    {"kind": "orch", "name": "research-start", "t": 102.5},
                    {"kind": "stage", "name": "research", "t": 122.5},
                    {"kind": "orch", "name": "ideation-start", "t": 132.5},
                    {"kind": "stage", "name": "ideation", "t": 152.5},
                    {"kind": "orch", "name": "judge-start", "t": 153.5},
                    {"kind": "stage", "name": "pick", "t": 168.5},
                ]
                (folder / "clock.jsonl").write_text(
                    "\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8"
                )
                path = ROOT / "evals" / "mcp-experiment" / "e2e" / "summarize.py"
                spec = importlib.util.spec_from_file_location("e2e_summarize", path)
                summarize = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(summarize)
                result = summarize.summary("math-cell")
            finally:
                if prev is None:
                    os.environ.pop("EXPLAIN_E2E_RUNS", None)
                else:
                    os.environ["EXPLAIN_E2E_RUNS"] = prev

            self.assertEqual(result["wall_s"], 68.5)
            self.assertEqual(result["terminal_stage"], "pick")
            self.assertEqual(result["prompt_to_ideation_s"], 52.5)
            self.assertEqual(result["ideation_to_pick_s"], 16.0)
            self.assertEqual(result["handoff_gap_total_s"], 13.0)
            by_name = {s["name"]: s for s in result["stages"]}
            self.assertEqual(by_name["research"]["active_s"], 20.0)
            self.assertEqual(by_name["research"]["handoff_gap_s"], 2.0)
            self.assertEqual(by_name["ideation"]["active_s"], 20.0)
            self.assertEqual(by_name["ideation"]["handoff_gap_s"], 10.0)
            self.assertEqual(by_name["pick"]["active_s"], 15.0)
            self.assertEqual(by_name["pick"]["handoff_gap_s"], 1.0)

    def test_mcp_call_logs_is_error_as_ok_false(self):
        import io
        import sys
        import threading
        from http.server import BaseHTTPRequestHandler, HTTPServer

        class ErrorHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                _ = self.rfile.read(length)
                payload = json.dumps({
                    "jsonrpc": "2.0",
                    "id": 1,
                    "result": {
                        "isError": True,
                        "content": [{"type": "text", "text": "No project missing."}],
                    },
                }).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, fmt, *args):
                return

        server = HTTPServer(("127.0.0.1", 0), ErrorHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        with tempfile.TemporaryDirectory() as temp:
            prev = os.environ.get("EXPLAIN_E2E_RUNS")
            os.environ["EXPLAIN_E2E_RUNS"] = temp
            e2e_dir = str(ROOT / "evals" / "mcp-experiment" / "e2e")
            sys.path.insert(0, e2e_dir)
            try:
                if "mark" in sys.modules:
                    del sys.modules["mark"]
                spec = importlib.util.spec_from_file_location("e2e_mcp_call", Path(e2e_dir) / "mcp_call.py")
                mcp_call = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mcp_call)
                old_stderr = sys.stderr
                sys.stderr = io.StringIO()
                try:
                    rc = mcp_call.call("err-cell", "get_project", {"project_id": "missing"}, url=f"http://127.0.0.1:{port}")
                finally:
                    sys.stderr = old_stderr
                self.assertEqual(rc, 1)
                rows = [
                    json.loads(line)
                    for line in (Path(temp) / "err-cell" / "mcp-calls.jsonl").read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                self.assertEqual(len(rows), 1)
                self.assertFalse(rows[0]["ok"])
                self.assertIn("No project missing.", rows[0]["error"])
            finally:
                server.shutdown()
                server.server_close()
                sys.path.remove(e2e_dir)
                if prev is None:
                    os.environ.pop("EXPLAIN_E2E_RUNS", None)
                else:
                    os.environ["EXPLAIN_E2E_RUNS"] = prev


if __name__ == "__main__":
    unittest.main()
