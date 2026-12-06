"""Synthesize narration and encode the rendered frames."""

import os
import subprocess
import tempfile
import wave
from pathlib import Path

from tts import load_narrator

FPS = 30
SAMPLE_RATE = 24000


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def beat_frames(samples):
    """Whole video frames for this clip, plus a short pause before the next beat."""
    samples_per_frame = SAMPLE_RATE // FPS
    return (samples + samples_per_frame - 1) // samples_per_frame + 12


def make_audio(plan, folder, voice=None, narration_dir=None, backend=None):
    clips = None
    narrator = None
    if narration_dir is not None:
        clips = [narration_dir / f"{index + 1:03d}.wav" for index in range(len(plan["beats"]))]
        missing = next((clip for clip in clips if not clip.is_file()), None)
        if missing is not None:
            raise ValueError(f"Missing narration clip: {missing}")
    else:
        narrator = load_narrator(backend, voice, plan)
    total_frames = 0
    samples_per_frame = SAMPLE_RATE // FPS
    with wave.open(str(folder / "narration.wav"), "wb") as track:
        track.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        for i, beat in enumerate(plan["beats"]):
            pcm = folder / f"{i}.wav"
            if narrator is None:
                source = clips[i]
            else:
                # Keep the engine's file away from the pcm wav ffmpeg writes.
                source = narrator.synthesize(beat["narration"], folder / f"{i}.source.wav")
            run("ffmpeg", "-v", "error", "-i", str(source), "-ac", "1", "-ar",
                str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(pcm))
            with wave.open(str(pcm), "rb") as clip:
                samples = clip.getnframes()
                if not samples:
                    raise ValueError(f"Narration clip is empty: {source}")
                track.writeframes(clip.readframes(samples))
            # Align narration cues to whole video frames, with a short pause after each beat.
            frames = beat_frames(samples)
            beat["start"] = total_frames / FPS
            beat["frames"] = frames
            total_frames += frames
            track.writeframes(bytes((frames * samples_per_frame - samples) * 2))
    return total_frames


def encode_video(folder, frames, output):
    # Encode next to the destination so publishing can atomically refuse an existing file.
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".explain-") as temp:
        finished = Path(temp) / "video.mp4"
        run("ffmpeg", "-v", "error", "-n", "-framerate", str(FPS),
            "-i", str(folder / "frame-%06d.png"), "-i", str(folder / "narration.wav"),
            "-frames:v", str(frames), "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-movflags", "+faststart", str(finished))
        os.link(finished, output)
