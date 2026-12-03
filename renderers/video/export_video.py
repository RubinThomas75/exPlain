"""Export an authored Voice Harness graph and per-beat narration to MP4."""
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
    if plan.get("mode") != "explainer" or plan.get("visual_style") != "visual_scene":
        raise ValueError("Expected a Voice Harness visual_scene explainer.")
    beats = plan["beats"]
    if not 2 <= len(beats) <= 6:
        raise ValueError("Expected two to six beats.")
    if any(not isinstance(beat.get(key), str) or not beat[key].strip()
           for beat in beats for key in ("label", "detail", "narration")):
        raise ValueError("Each beat needs a label, detail, and narration.")
    if any(not 1 <= link["from"] < link["to"] <= len(beats) for link in plan["links"]):
        raise ValueError("Export currently supports forward links between beats.")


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


def render_frames(plan, folder, chrome, frames):
    template = (ROOT / "stage.html").read_text()
    graph = (ROOT / "graph.js").read_text()
    payload = json.dumps(plan).replace("<", "\\u003c")
    stage = folder / "stage.html"
    stage.write_text(template.replace("<!--SCRIPT-->", f"<script>{graph}\n"
                     f"window.__seek = mountExplanation({payload});\n"
                     "window.__seek(0);</script>"))
    run("node", str(ROOT / "render_frames.mjs"), chrome, str(stage), str(frames), str(FPS))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--voice", default="Samantha")
    parser.add_argument("--chrome", default=os.environ.get("CHROME_BIN", CHROME))
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    validate(plan)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        frames = make_audio(plan, folder, args.voice)
        render_frames(plan, folder, args.chrome, frames)
        run("ffmpeg", "-v", "error", "-n", "-framerate", str(FPS),
            "-i", str(folder / "frame-%06d.png"), "-i",
            str(folder / "narration.wav"), "-vf", f"fps={FPS}", "-frames:v", str(frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags",
            "+faststart", str(args.output.resolve()))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        message = error.stderr.decode(errors="replace").strip()
        raise SystemExit(f"{Path(error.cmd[0]).name} exited {error.returncode}: {message}") from error
