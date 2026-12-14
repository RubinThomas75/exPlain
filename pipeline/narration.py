"""Narration clips cached by voice and text.

A scene rebuild that only moves a label reuses the wav. The key is the spoken
text and the voice, not the HTML.
"""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VIDEO = REPO / "renderers" / "video"


def cache_dir():
    override = os.environ.get("EXPLAIN_NARRATION_CACHE")
    if override:
        return Path(override)
    return Path.home() / ".cache" / "explain" / "narration"


def clip_key(text, voice, backend="auto"):
    payload = f"{backend}\n{voice}\n{text}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _normalize(source, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(source), "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", str(dest)],
        check=True,
    )


def _narrator(voice, backend):
    if str(VIDEO) not in sys.path:
        sys.path.insert(0, str(VIDEO))
    from tts import load_narrator

    narrator = load_narrator(backend or "auto", voice, {"voice": voice, "tts": backend or "auto"})
    return narrator, getattr(narrator, "name", "narrator")


def ensure_narration(beats, voice, backend, dest, synthesize=None):
    """Write 001.wav, 002.wav, ... and return how many clips were reused."""
    voice = voice or "af_heart"
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    store = cache_dir()
    store.mkdir(parents=True, exist_ok=True)
    cached = 0
    synthesized = 0
    speaker = None
    narrator = None
    for index, beat in enumerate(beats, start=1):
        text = beat["narration"].strip()
        target = dest / f"{index:03d}.wav"
        key = clip_key(text, voice, backend or "auto")
        stored = store / f"{key}.wav"
        if stored.is_file() and stored.stat().st_size > 0:
            shutil.copyfile(stored, target)
            cached += 1
            continue
        source = dest / f"{index:03d}.source.wav"
        if synthesize is not None:
            produced = synthesize(text, voice, backend, source)
            speaker = speaker or "test"
        else:
            if narrator is None:
                narrator, speaker = _narrator(voice, backend)
            produced = narrator.synthesize(text, source)
        with tempfile.TemporaryDirectory(dir=store) as temporary:
            normalized = Path(temporary) / "clip.wav"
            _normalize(produced, normalized)
            normalized.replace(stored)
        shutil.copyfile(stored, target)
        synthesized += 1
    return {"cached": cached, "synthesized": synthesized, "engine": speaker or "cache"}
