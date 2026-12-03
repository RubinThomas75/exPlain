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
            # Align scene cuts to whole video frames, with a short pause after each beat.
            samples_per_frame = SAMPLE_RATE // FPS
            frames = (samples + samples_per_frame - 1) // samples_per_frame + 12
            beat["start"] = total_frames / FPS
            beat["frames"] = frames
            total_frames += frames
            track.writeframes(bytes((frames * samples_per_frame - samples) * 2))
    return total_frames


def render_frames(plan, folder, chrome):
    template = (ROOT / "stage.html").read_text()
    graph = (ROOT / "graph.js").read_text()
    payload = json.dumps(plan).replace("<", "\\u003c")
    stage = folder / "stage.html"
    segments = []
    for i, beat in enumerate(plan["beats"]):
        stage.write_text(template.replace("<!--SCRIPT-->", f"<script>{graph}\n"
                         f"window.seekExplanation = mountExplanation({payload});\n"
                         f"window.seekExplanation({beat['start']});</script>"))
        image = folder / f"frame-{i}.png"
        run(chrome, "--headless", "--no-first-run", "--disable-background-networking",
            "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1280,720",
            f"--user-data-dir={folder / 'chrome'}", f"--screenshot={image}", stage.as_uri())
        segments.extend((f"file '{image.name}'", "option framerate 30", f"duration {beat['frames'] / FPS:.9f}"))
    segments.extend((f"file '{image.name}'", "option framerate 30"))
    (folder / "frames.txt").write_text("\n".join(segments) + "\n")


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
        render_frames(plan, folder, args.chrome)
        run("ffmpeg", "-v", "error", "-n", "-f", "concat", "-safe", "0",
            "-i", str(folder / "frames.txt"), "-i",
            str(folder / "narration.wav"), "-vf", f"fps={FPS}", "-frames:v", str(frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags",
            "+faststart", str(args.output.resolve()))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        message = error.stderr.decode(errors="replace").strip()
        raise SystemExit(f"{Path(error.cmd[0]).name} exited {error.returncode}: {message}") from error
