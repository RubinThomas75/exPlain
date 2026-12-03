"""Export a custom timestamp-driven HTML scene with narration to MP4."""
import argparse
import json
import os
import subprocess
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FPS = 30
SAMPLE_RATE = 24000


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def validate(plan):
    beats = plan.get("beats")
    if not isinstance(beats, list) or not beats or any(
        not isinstance(beat, dict) or not isinstance(beat.get("narration"), str)
        or not beat["narration"].strip() for beat in beats
    ):
        raise ValueError("Each plan needs at least one beat with narration.")


def make_audio(plan, folder, voice):
    total_frames = 0
    with wave.open(str(folder / "narration.wav"), "wb") as track:
        track.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        for i, beat in enumerate(plan["beats"]):
            source, pcm = folder / f"{i}.aiff", folder / f"{i}.wav"
            run("say", "-v", voice, "-o", str(source), "--", beat["narration"])
            run("ffmpeg", "-v", "error", "-i", str(source), "-ac", "1", "-ar",
                str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(pcm))
            with wave.open(str(pcm), "rb") as clip:
                samples = clip.getnframes()
                track.writeframes(clip.readframes(samples))
            # Align narration cues to whole video frames, with a short pause after each beat.
            samples_per_frame = SAMPLE_RATE // FPS
            frames = (samples + samples_per_frame - 1) // samples_per_frame + 12
            beat["start"] = total_frames / FPS
            beat["frames"] = frames
            total_frames += frames
            track.writeframes(bytes((frames * samples_per_frame - samples) * 2))
    return total_frames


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
    parser.add_argument("--voice", default="Samantha")
    parser.add_argument("--chrome", default=os.environ.get("CHROME_BIN", CHROME))
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    scene = args.scene.read_text()
    if scene.count("<!--EXPLAIN_TIMELINE-->") != 1:
        parser.error("The scene must contain exactly one <!--EXPLAIN_TIMELINE--> marker.")
    if args.preview and (args.preview.exists() or args.preview.resolve() == args.output.resolve()):
        parser.error("The preview must be a separate, new file.")
    validate(plan)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        frames = make_audio(plan, folder, args.voice)
        html = build_stage(plan, scene, frames)
        stage = folder / "stage.html"
        stage.write_text(html)
        run("node", str(ROOT / "render_frames.mjs"), args.chrome, str(stage), str(frames), str(FPS))
        run("ffmpeg", "-v", "error", "-n", "-framerate", str(FPS),
            "-i", str(folder / "frame-%06d.png"), "-i",
            str(folder / "narration.wav"), "-vf", f"fps={FPS}", "-frames:v", str(frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags",
            "+faststart", str(args.output.resolve()))
        if args.preview:
            with args.preview.open("x") as preview:
                preview.write(html)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        message = error.stderr.decode(errors="replace").strip()
        raise SystemExit(f"{Path(error.cmd[0]).name} exited {error.returncode}: {message}") from error
