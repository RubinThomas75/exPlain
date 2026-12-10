"""Export a custom timestamp-driven HTML scene with narration to MP4."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from media import FPS, encode_video, make_audio, run
from tts import NarrationError

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from components.assemble import inline_components
from explain.stability import check_frame_dir

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def validate(plan):
    beats = plan.get("beats")
    if not isinstance(beats, list) or not beats or any(
        not isinstance(beat, dict) or not isinstance(beat.get("narration"), str)
        or not beat["narration"].strip() for beat in beats
    ):
        raise ValueError("Each plan needs at least one beat with narration.")


def build_stage(plan, scene, frames):
    timeline = {**plan, "fps": FPS, "duration": frames / FPS}
    payload = json.dumps(timeline).replace("<", "\\u003c")
    return scene.replace(
        "<!--EXPLAIN_TIMELINE-->",
        f'<script id="explain-timeline" type="application/json">{payload}</script>',
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scene", type=Path, required=True, help="Self-contained HTML scene exposing window.__seek(seconds)")
    parser.add_argument("--preview", type=Path, help="Also save the standalone HTML with narration timings")
    parser.add_argument(
        "--voice",
        help="Kokoro voice, such as af_heart (the default) or am_michael. "
             "With --backend system, a macOS say voice such as Samantha, or an espeak voice such as en-us",
    )
    parser.add_argument(
        "--backend", choices=("auto", "kokoro", "system"),
        help="Narration engine. auto (the default) uses Kokoro and falls back to the system voice if Kokoro cannot load",
    )
    parser.add_argument(
        "--narration-dir", type=Path,
        help="Skip synthesis and use numbered WAV files (001.wav, 002.wav, ...) in storyboard order",
    )
    parser.add_argument("--chrome", default=os.environ.get("CHROME_BIN", CHROME))
    parser.add_argument(
        "--asset-dir", type=Path,
        help="Copy this directory to assets/ beside the stage so a scene can play cached files by timestamp",
    )
    args = parser.parse_args()
    for destination in (args.output, args.preview):
        if destination is None:
            continue
        if destination.exists() or destination.is_symlink():
            parser.error(f"Output already exists: {destination}")
        if not destination.parent.is_dir():
            parser.error(f"Output directory does not exist: {destination.parent}")
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    scene = inline_components(args.scene.read_text(encoding="utf-8"), REPO)
    if scene.count("<!--EXPLAIN_TIMELINE-->") != 1:
        parser.error("The scene must contain exactly one <!--EXPLAIN_TIMELINE--> marker.")
    if args.preview and (args.preview.resolve() == args.output.resolve()):
        parser.error("The preview must be a separate, new file.")
    validate(plan)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        frames = make_audio(plan, folder, args.voice, args.narration_dir, args.backend)
        html = build_stage(plan, scene, frames)
        stage = folder / "stage.html"
        stage.write_text(html, encoding="utf-8")
        if args.asset_dir is not None:
            if not args.asset_dir.is_dir():
                parser.error(f"Asset directory does not exist: {args.asset_dir}")
            shutil.copytree(args.asset_dir, folder / "assets")
        run("node", str(ROOT / "render_frames.mjs"), args.chrome, str(stage), str(frames), str(FPS))
        jitter = check_frame_dir(folder)
        if jitter:
            raise ValueError("Camera or scene jitter during a hold:\n" + "\n".join(jitter[:8]))
        encode_video(folder, frames, args.output.absolute())
        if args.preview:
            with args.preview.open("x", encoding="utf-8") as preview:
                preview.write(html)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        message = error.stderr.decode(errors="replace").strip()
        raise SystemExit(f"{Path(error.cmd[0]).name} exited {error.returncode}: {message}") from error
    except (OSError, ValueError, NarrationError) as error:
        raise SystemExit(str(error)) from error
