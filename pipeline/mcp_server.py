"""MCP server for the exPlain scene pipeline.

Stdio uses Content-Length framing, the same shape Cursor and other MCP
clients speak:

    python -m pipeline.mcp_server

HTTP accepts one JSON-RPC message per POST and answers with one JSON body.
Clients that send Accept: application/json can use it without an SSE stream.

    python -m pipeline.mcp_server --http 127.0.0.1:8765

A single agent calls the tools in order. A coordinator hands the same tools
to several workers. Role cards live in pipeline/roles/.
"""

import base64
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pipeline.errors import PipelineError
from pipeline.service import Service

PROTOCOL = "2024-11-05"
INSTRUCTIONS = (
    "exPlain scene pipeline. Read pipeline/roles for the director, scene builder, "
    "reviewer, and coordinator. The research lead reads skills/research/SKILL.md, "
    "writes the summary itself, and starts helper sessions only for questions that "
    "need a lookup. There is no fixed research roster and no separate merge session. "
    "Ideation workers read skills/ideate/SKILL.md. "
    "skills/ideate/best-practices.md is optional and is not a template. They do "
    "not read pipeline/roles/ideation-rubric.md. The judge and the reviewer read "
    "that rubric when scoring plans. Call list_components for the catalog. Do not "
    "hardcode component lists into a prompt. The director is the only one who "
    "locks the storyboard and the final cut. For 3D anatomy start with bio_list_references "
    "and bio_get_reference. Follow preflight.next_action. For 16:9 use at most one scene preview and one corrective steer unless detailed review is requested."
)

SERVICE = Service()
_BIO_SERVICE = None


def _bio_service():
    global _BIO_SERVICE
    if _BIO_SERVICE is None:
        from engines.biology.service import BiologyService
        _BIO_SERVICE = BiologyService(root=SERVICE.root, repo=SERVICE.repo)
    else:
        _BIO_SERVICE.root = SERVICE.root
    return _BIO_SERVICE


def _schema(properties, required):
    return {"type": "object", "properties": properties, "required": required, "additionalProperties": False}


def _str():
    return {"type": "string"}


def _num():
    return {"type": "number"}


def _obj():
    return {"type": "object"}


def _arr():
    return {"type": "array"}


TOOLS = [
    ("create_project", "Create an empty project directory.", ["project_id", "title"],
     {"project_id": _str(), "title": _str()}),
    ("write_brief", "Record the question, audience, target length, takeaway, and whether research comes from the transcript or online.",
     ["project_id", "question", "audience", "target_length_s", "takeaway", "research_source"],
     {"project_id": _str(), "question": _str(), "audience": _str(), "target_length_s": _num(), "takeaway": _str(),
      "research_source": {"type": "string", "enum": ["transcript", "online"]}}),
    ("add_research", "Store one research note, or kind=summary for the summary the lead writes for ideation.",
     ["project_id", "angle", "body"],
     {"project_id": _str(), "angle": _str(), "body": _str(), "kind": {"type": "string", "enum": ["angle", "summary"]}, "sources": _arr()}),
    ("add_ideation_plan", "Store one competing explanation plan. Read skills/ideate/SKILL.md first.",
     ["project_id", "plan"], {"project_id": _str(), "plan": _obj()}),
    ("score_ideation", "Judge tool. Read pipeline/roles/ideation-rubric.md, then record clarity, motion, visual, omissions, order, faithfulness, and sceneability from 1 to 5. Select a plan id, or none to request another pass. Do not give that rubric to ideation workers.",
     ["project_id", "scores", "selected", "rationale"],
     {"project_id": _str(), "scores": _arr(), "selected": _str(), "rationale": _str()}),
    ("lock_storyboard", "Director checkpoint. Locks purpose, narration, duration, entry and exit state, and visual style for every scene.",
     ["project_id", "storyboard"], {"project_id": _str(), "storyboard": _obj()}),
    ("update_storyboard", "Patch narration or states on existing scenes after the lock. Cannot add or remove scenes.",
     ["project_id", "patch"], {"project_id": _str(), "patch": _obj()}),
    ("list_components", "Auto-discovered component catalog. A new meta file or registry entry shows up here without a prompt edit.",
     [], {"domain": _str(), "query": _str()}),
    ("register_asset", "Cache a generated image, svg, or clip by prompt and seed. The same key returns the stored file and does not overwrite it.",
     ["project_id", "prompt", "seed", "kind"],
     {"project_id": _str(), "prompt": _str(), "seed": {"type": "integer"}, "kind": {"type": "string", "enum": ["image", "svg", "clip"]},
      "source_path": _str(), "label": _str()}),
    ("submit_scene", "Store scene version 1 and start a render. Pass seek_js or a full html document.",
     ["project_id", "scene_id"],
     {"project_id": _str(), "scene_id": _str(), "html": _str(), "seek_js": _str(), "beats": _arr(), "assets": _arr(), "modules": _arr(), "anatomy_spec": _obj()}),
    ("replace_scene", "Store the next scene version and render it. Earlier versions stay on disk.",
     ["project_id", "scene_id"],
     {"project_id": _str(), "scene_id": _str(), "html": _str(), "seek_js": _str(), "beats": _arr(), "assets": _arr(), "modules": _arr(), "anatomy_spec": _obj()}),
    ("get_job_status", "Read a render job. wait_s blocks until it finishes or the timeout.",
     ["project_id", "job_id"], {"project_id": _str(), "job_id": _str(), "wait_s": _num()}),
    ("preview_scene", "Low-resolution preview and a contact sheet for one finished scene version.",
     ["project_id", "scene_id"], {"project_id": _str(), "scene_id": _str(), "version": {"type": "integer"}}),
    ("inspect_scene", "Contact sheet, optional full-res frames, and concrete fixes tied to the scene and version.",
     ["project_id", "scene_id"],
     {"project_id": _str(), "scene_id": _str(), "version": {"type": "integer"}, "full_res": {"type": "boolean"}, "question": _str()}),
    ("add_review_note", "Record a reviewer's note and the fixes a builder should apply.",
     ["project_id", "scene_id", "version", "body"],
     {"project_id": _str(), "scene_id": _str(), "version": {"type": "integer"}, "body": _str(), "fixes": _arr(), "author": _str()}),
    ("list_review_notes", "List review notes, optionally for one scene.",
     ["project_id"], {"project_id": _str(), "scene_id": _str()}),
    ("assemble_cut", "Concatenate finished scenes in storyboard order and write the cross-scene final pass.",
     ["project_id", "cut_id"], {"project_id": _str(), "cut_id": _str(), "versions": _obj()}),
    ("get_cut", "Read a cut's manifest, including the final-pass notes on pacing and boundaries.",
     ["project_id", "cut_id"], {"project_id": _str(), "cut_id": _str()}),
    ("get_metrics", "Wall clock, time to first cut, review-to-revise, render time, scene render count, and usage.",
     ["project_id"], {"project_id": _str()}),
    ("get_project", "Phase checklist and the version of each scene.",
     ["project_id"], {"project_id": _str()}),
    ("record_usage", "Store usage integers the caller actually measured. Omit a field to leave it unknown. Do not estimate.",
     ["project_id"],
     {"project_id": _str(), "agent_turns": {"type": "integer"}, "tokens": {"type": "integer"}, "model_calls": {"type": "integer"},
      "input_tokens": {"type": "integer"}, "output_tokens": {"type": "integer"}, "cached_tokens": {"type": "integer"},
      "sessions": {"type": "integer"}, "note": _str()}),
    ("bio_list_references", "Find studio anatomy compositions by optional keywords. Returns lightweight IDs and use cases without images or an atlas download.",
     [], {"query": _str()}),
    ("bio_get_reference", "Fetch one rendered anatomy image, its editable bio_create_scene spec, target shot_id, timestamp and visual checks.",
     ["reference_id"], {"reference_id": _str()}),
    ("bio_search_anatomy", "Search structures, aliases, and joint landmarks in the 3D biology body atlas (e.g., achilles tendon, biceps, elbow, gastrocnemius).",
     [],
     {"query": _str(), "layer": _str(), "side": _str(), "limit": {"type": "integer"}, "atlas": _str()}),
    ("bio_create_scene", "Create a 3D anatomy scene. Returns 16:9 preflight (render for matched references, preview_once for adaptations, steer for crops). spec.shots is a nonempty array. Each shot accepts camera.focus, camera.keep_in_view, view inside camera, duration_s, transition_s, narration and reveal (mesh names). Default style particles shows a shared body. For a detailed surface with rim lighting and fine grain, use scene style studio. Choose system selective, skeletal, muscular or combined per scene or shot. Example shot: {\"camera\":{\"focus\":\"humerus\"},\"reveal\":[\"humerus\",\"biceps\"]}. continue_from inherits pose and visible anatomy.",
     ["project_id", "scene_id", "spec"],
     {"project_id": _str(), "scene_id": _str(), "spec": _obj(), "continue_from": _str()}),
    ("bio_steer_scene", "Steer by shot_id. Replace reveal with a list of mesh names or set system to selective, muscular, skeletal or combined. Camera edits include (view='lateral', keep_in_view_add=['elbow'], transition_scale=1.8, etc.).",
     ["project_id", "scene_id", "changes"],
     {"project_id": _str(), "scene_id": _str(), "changes": {"anyOf": [_obj(), _arr()]}, "base_version": {"type": "integer"}}),
    ("bio_preview_keyframes", "Default to one 960x540 scene preview for adaptations. Returns an inline contact sheet. Detailed review only on request. Set review_shot to a shot ID for transition samples and the settled frame. Add reference_id to compare with the reference and its checks. Custom timestamps replace automatic sampling and cannot accompany review_shot.",
     ["project_id", "scene_id"],
     {"project_id": _str(), "scene_id": _str(), "version": {"type": "integer"}, "timestamps": _arr(), "review_shot": _str(), "reference_id": _str(), "width": {"type": "integer"}, "height": {"type": "integer"}}),
    ("bio_render_scene", "Render a 3D biology scene to MP4 via parallel FFmpeg streaming and record end_camera for follow-up continuity.",
     ["project_id", "scene_id"],
     {"project_id": _str(), "scene_id": _str(), "version": {"type": "integer"}, "fps": {"type": "integer"}, "width": {"type": "integer"},
      "height": {"type": "integer"}, "audio": {"type": "boolean"}, "workers": {"type": "integer"}}),
]


def tool_specs():
    specs = []
    for name, description, required, properties in TOOLS:
        specs.append({
            "name": name,
            "description": description,
            "inputSchema": _schema(properties, required),
        })
    return specs


def call_tool(name, arguments):
    arguments = arguments or {}
    known = {item[0] for item in TOOLS}
    if name not in known:
        raise PipelineError(f"Unknown tool {name}.")
    target = _bio_service() if name.startswith("bio_") else SERVICE
    method = getattr(target, name)
    return method(**arguments)


def _tool_content(name, payload):
    """Keep the JSON block first for text clients. Attach trusted render outputs only."""
    images = []
    if name == "bio_get_reference":
        images.append(("reference", payload["image"]))
    elif name == "bio_preview_keyframes":
        if "reference" in payload:
            images.append(("reference", payload["reference"]["image"]))
        images.append(("contact_sheet", payload["contact_sheet"]))
        if "review_shot" in payload:
            images.append(("settled", payload["keyframes"][-1]["path"]))
    if images:
        payload = {**payload, "image_order": [role for role, _ in images]}
    content = [{"type": "text", "text": json.dumps(payload, indent=2)}]
    for _, path in images:
        data = Path(path).read_bytes()
        content.append({
            "type": "image", "mimeType": "image/jpeg" if path.endswith(".jpg") else "image/png",
            "data": base64.b64encode(data).decode("ascii"),
        })
    return content


def dispatch(message):
    """Handle one JSON-RPC message. Notifications return None."""
    if not isinstance(message, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}
    method = message.get("method")
    msg_id = message.get("id")
    params = message.get("params") or {}
    if msg_id is None and method and method.startswith("notifications/"):
        return None
    try:
        if method == "initialize":
            client_protocol = (params.get("protocolVersion") or PROTOCOL)
            result = {
                "protocolVersion": client_protocol if client_protocol.startswith("202") else PROTOCOL,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "explain-pipeline", "version": "1.0.0"},
                "instructions": INSTRUCTIONS,
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": tool_specs()}
        elif method == "tools/call":
            try:
                payload = call_tool(params.get("name"), params.get("arguments") or {})
                result = {"content": _tool_content(params["name"], payload), "isError": False}
            except PipelineError as error:
                result = {"content": [{"type": "text", "text": str(error)}], "isError": True}
            except TypeError as error:
                result = {"content": [{"type": "text", "text": f"Bad arguments: {error}"}], "isError": True}
        else:
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Unknown method {method}"}}
    except Exception as error:  # noqa: BLE001
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32603, "message": str(error)}}
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _read_stdio():
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if line == b"":
            return None
        if line in (b"\r\n", b"\n"):
            break
        key, value = line.decode("ascii").split(":", 1)
        headers[key.strip().lower()] = value.strip()
    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None
    body = sys.stdin.buffer.read(length)
    return json.loads(body.decode("utf-8"))


def _write_stdio(payload):
    if payload is None:
        return
    data = json.dumps(payload).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(data)}\r\n\r\n".encode("ascii") + data)
    sys.stdout.buffer.flush()


def serve_stdio():
    while True:
        message = _read_stdio()
        if message is None:
            return 0
        _write_stdio(dispatch(message))


def make_server(address):
    host, port = address.rsplit(":", 1)

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            print(f"explain-pipeline {self.address_string()} {fmt % args}", file=sys.stderr)

        def do_GET(self):
            if self.path.split("?", 1)[0] != "/health":
                self.send_error(404)
                return
            body = b'{"ok":true,"server":"explain-pipeline"}\n'
            self._send(200, body)

        def do_POST(self):
            path = self.path.split("?", 1)[0]
            if path not in ("/mcp", "/"):
                self.send_error(404)
                return
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b""
            try:
                message = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                self._send(400, b'{"error":"invalid json"}\n')
                return
            payload = dispatch(message)
            if payload is None:
                self._send(202, b"")
                return
            self._send(200, json.dumps(payload).encode("utf-8"))

        def _send(self, status, body):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer((host, int(port)), Handler)
    print(f"explain-pipeline listening on http://{host}:{port}/mcp", file=sys.stderr)
    return server


def serve_http(address):
    make_server(address).serve_forever()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "--http":
        if len(argv) != 2:
            raise SystemExit("usage: python -m pipeline.mcp_server --http HOST:PORT")
        serve_http(argv[1])
        return 0
    if argv:
        raise SystemExit("usage: python -m pipeline.mcp_server [--http HOST:PORT]")
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
