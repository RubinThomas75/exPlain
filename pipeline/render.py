"""Run the existing exporter on one scene, and derive previews from the mp4.

Chrome rendering stays in renderers/video/export_video.py. This module only
prepares narration, invokes that program, and reads the file it writes.
"""

import fcntl
import os
import resource
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from pipeline.errors import PipelineError
from pipeline.narration import ensure_narration

REPO = Path(__file__).resolve().parents[1]
EXPORT = REPO / "renderers" / "video" / "export_video.py"


@contextmanager
def render_slot():
    """Cap concurrent scene renders on this machine."""
    directory = Path(os.environ.get("EXPLAIN_SLOT_DIR", Path.home() / ".cache" / "explain" / "slots"))
    directory.mkdir(parents=True, exist_ok=True)
    try:
        count = max(1, int(os.environ.get("EXPLAIN_RENDER_SLOTS", "2")))
    except ValueError:
        count = 2
    handle = None
    while handle is None:
        for index in range(count):
            candidate = (directory / f"slot-{index}").open("a+")
            try:
                fcntl.flock(candidate, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                candidate.close()
                continue
            handle = candidate
            break
        if handle is None:
            time.sleep(0.25)
    try:
        yield
    finally:
        fcntl.flock(handle, fcntl.LOCK_UN)
        handle.close()


def media_duration(path):
    output = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    )
    return float(output.strip())


def _chrome():
    if os.environ.get("CHROME_BIN"):
        return os.environ["CHROME_BIN"]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def write_stub_video(path, seconds=1.0):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", f"color=c=black:s=320x180:d={seconds}",
            "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=24000",
            "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
            str(path),
        ],
        check=True,
    )


def _cpu_times():
    """Child-process CPU and this process's CPU, in seconds."""
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    own = resource.getrusage(resource.RUSAGE_SELF)
    return (children.ru_utime + children.ru_stime, own.ru_utime + own.ru_stime)


def render_version(version_dir, repo=None):
    """Render plan.json + scene.html in a version directory. Returns timing."""
    version_dir = Path(version_dir)
    plan_path = version_dir / "plan.json"
    scene_path = version_dir / "scene.html"
    output = version_dir / "video.mp4"
    log_path = version_dir / "render.log"
    if output.exists():
        raise PipelineError(f"Refusing to overwrite {output}.")
    started = time.time()
    cpu_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    clock = time.perf_counter()
    tts_wall = 0.0
    tts_cpu = 0.0
    if os.environ.get("EXPLAIN_RENDER_STUB") == "1":
        write_stub_video(output, 1.0)
        narration = {"cached": 0, "synthesized": 0, "engine": "stub"}
        log_path.write_text("stub render\n", encoding="utf-8")
    elif (version_dir / "anatomy.json").is_file():
        from engines.biology.renderer import render_video
        from pipeline.io_util import read_json

        result = render_video(read_json(version_dir / "anatomy.json"), output, make_keyframes=False)
        result["narration"] = result["audio"]
        return result
    else:
        import json
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        narration_dir = version_dir / "narration"
        tts_clock = time.perf_counter()
        tts_cpu_before = _cpu_times()
        narration = ensure_narration(
            plan["beats"], plan.get("voice") or "af_heart", plan.get("tts") or "auto", narration_dir,
        )
        tts_wall = time.perf_counter() - tts_clock
        tts_cpu_after = _cpu_times()
        tts_cpu = (tts_cpu_after[0] - tts_cpu_before[0]) + (tts_cpu_after[1] - tts_cpu_before[1])
        command = [
            sys.executable, str(EXPORT), str(plan_path), str(output),
            "--scene", str(scene_path),
            "--narration-dir", str(narration_dir),
            "--backend", "auto",
        ]
        voice = plan.get("voice")
        if voice:
            command.extend(["--voice", voice])
        asset_dir = version_dir / "asset_stage"
        if asset_dir.is_dir() and any(asset_dir.iterdir()):
            command.extend(["--asset-dir", str(asset_dir)])
        chrome = _chrome()
        if chrome:
            command.extend(["--chrome", chrome])
        completed = subprocess.run(command, cwd=str(repo or REPO), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        log_path.write_bytes(completed.stdout + b"\n" + completed.stderr)
        if completed.returncode != 0:
            tail = completed.stderr.decode(errors="replace")[-2000:]
            raise PipelineError(tail.strip() or f"export exited {completed.returncode}")
    elapsed = time.perf_counter() - clock
    cpu_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (cpu_after.ru_utime - cpu_before.ru_utime) + (cpu_after.ru_stime - cpu_before.ru_stime)
    duration = media_duration(output)
    return {
        "render_seconds": round(elapsed, 3),
        "cpu_seconds": round(cpu, 3),
        "tts_wall_seconds": round(tts_wall, 3),
        "tts_cpu_seconds": round(tts_cpu, 3),
        "duration_s": round(duration, 3),
        "narration": narration,
        "started": started,
        "finished": time.time(),
        "video": str(output),
    }


def write_preview(video, dest, height=360):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    temporary = dest.with_suffix(".part.mp4")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(video),
            "-vf", f"scale=-2:{height}",
            "-c:v", "libx264", "-crf", "32", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart",
            str(temporary),
        ],
        check=True,
    )
    temporary.replace(dest)
    return dest


def write_contact_sheet(video, dest):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "fps=1/2,scale=320:-1,tile=6x4", str(dest)],
        check=True,
    )
    return dest


def write_full_frames(video, dest_dir, count=4):
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    duration = media_duration(video)
    stamps = [duration * (index + 1) / (count + 1) for index in range(count)]
    paths = []
    for index, stamp in enumerate(stamps, start=1):
        path = dest_dir / f"full-{index:02d}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{stamp:.3f}", "-i", str(video), "-frames:v", "1", str(path)],
            check=True,
        )
        paths.append(str(path))
    return paths


def compress_under(source, dest, limit_bytes):
    """Re-encode until dest is under limit_bytes, or keep the smallest try."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    best = None
    for crf in (23, 28, 32, 36):
        attempt = dest.with_suffix(f".crf{crf}.mp4")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(source),
                "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart",
                str(attempt),
            ],
            check=True,
        )
        size = attempt.stat().st_size
        if best is None or size < best[0]:
            best = (size, attempt, crf)
        if size <= limit_bytes:
            attempt.replace(dest)
            for other in dest.parent.glob(dest.stem + ".crf*.mp4"):
                other.unlink(missing_ok=True)
            return {"path": str(dest), "bytes": size, "crf": crf, "under_limit": True}
    best[1].replace(dest)
    for other in dest.parent.glob(dest.stem + ".crf*.mp4"):
        other.unlink(missing_ok=True)
    return {"path": str(dest), "bytes": best[0], "crf": best[2], "under_limit": best[0] <= limit_bytes}


def concat_videos(paths, dest, normalize=False):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    listing = dest.parent / (dest.stem + ".concat.txt")
    lines = []
    for path in paths:
        escaped = str(Path(path).resolve()).replace("'", "'\\''")
        lines.append(f"file '{escaped}'")
    listing.write_text("\n".join(lines) + "\n", encoding="utf-8")
    temporary = dest.with_suffix(".part.mp4")
    if normalize:
        inputs, filters, streams = [], [], []
        for index, path in enumerate(paths):
            inputs.extend(["-i", str(path)])
            filters.append(
                f"[{index}:v]scale=1280:720:force_original_aspect_ratio=decrease,"
                f"pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,setpts=PTS-STARTPTS[v{index}];"
                f"[{index}:a]aformat=sample_rates=24000:channel_layouts=mono,asetpts=PTS-STARTPTS[a{index}];"
            )
            streams.append(f"[v{index}][a{index}]")
        graph = "".join(filters + streams) + f"concat=n={len(paths)}:v=1:a=1[v][a]"
        source = inputs + ["-filter_complex", graph, "-map", "[v]", "-map", "[a]"]
    else:
        source = ["-f", "concat", "-safe", "0", "-i", str(listing)]
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", *source,
            "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
            str(temporary),
        ],
        check=True,
    )
    temporary.replace(dest)
    return dest
