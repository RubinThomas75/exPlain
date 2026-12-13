"""Render one queued scene. Invoked as its own process so agents can disconnect.

    python -m pipeline.job_runner projects/<id>/jobs/<job>.json
"""

import sys
import time
import traceback
from pathlib import Path

from pipeline.errors import PipelineError
from pipeline.io_util import append_jsonl, file_lock, read_json, write_json
from pipeline.render import render_slot, render_version


def _update(job_path, project_dir, version_dir, status, **fields):
    with file_lock(project_dir / ".lock"):
        job = read_json(job_path)
        job["status"] = status
        job.update(fields)
        write_json(job_path, job)
        meta_path = version_dir / "meta.json"
        meta = read_json(meta_path)
        meta["status"] = status
        result = fields.get("result") or {}
        for key in ("render_seconds", "cpu_seconds", "tts_wall_seconds", "tts_cpu_seconds", "duration_s", "narration"):
            if key in result:
                meta[key] = result[key]
        if fields.get("error"):
            meta["error"] = fields["error"]
        if status == "done":
            meta.pop("error", None)
        write_json(meta_path, meta)


def main(argv):
    if len(argv) != 2:
        raise SystemExit("usage: python -m pipeline.job_runner JOB.json")
    job_path = Path(argv[1])
    job = read_json(job_path)
    project_dir = Path(job["project_dir"])
    version_dir = Path(job["version_dir"])
    _update(job_path, project_dir, version_dir, "running", started=time.time())
    try:
        with render_slot():
            result = render_version(version_dir)
    except (PipelineError, OSError, Exception) as error:  # noqa: BLE001
        message = str(error).strip() or traceback.format_exc(limit=4)
        _update(job_path, project_dir, version_dir, "error", finished=time.time(), error=message)
        append_jsonl(
            project_dir / "metrics" / "events.jsonl",
            {"event": "scene_render_failed", "t": time.time(), "scene_id": job["scene_id"], "version": job["version"], "job_id": job["id"]},
            project_dir / ".lock",
        )
        return 1
    _update(job_path, project_dir, version_dir, "done", finished=time.time(), result=result, error=None)
    append_jsonl(
        project_dir / "metrics" / "events.jsonl",
        {
            "event": "scene_rendered",
            "t": time.time(),
            "scene_id": job["scene_id"],
            "version": job["version"],
            "job_id": job["id"],
            "render_seconds": result["render_seconds"],
            "tts_wall_seconds": result.get("tts_wall_seconds"),
            "duration_s": result["duration_s"],
        },
        project_dir / ".lock",
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv))
    except Exception as error:  # noqa: BLE001
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(1) from error
