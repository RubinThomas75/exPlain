"""Speech backends for video narration.

KokoroNarrator is the default. SystemNarrator speaks when Kokoro cannot load.
load_narrator is the only place that picks a backend, so another engine
(for example an API voice) can be added by teaching that function a new narrator.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

DEFAULT_VOICE = "af_heart"
BACKENDS = ("auto", "kokoro", "system")
# Kokoro voice ids look like af_heart. The first letter selects the language.
_KOKORO_VOICE = re.compile(r"^[a-z]{2}_[a-z0-9]+$")
_LANG = {
    "a": "en-us",
    "b": "en-gb",
    "e": "es",
    "f": "fr-fr",
    "h": "hi",
    "i": "it",
    "j": "ja",
    "p": "pt-br",
    "z": "cmn",
}
# Names, URLs, and the smallest size that counts as a finished download.
WEIGHTS = (
    (
        "kokoro-v1.0.onnx",
        "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx",
        50_000_000,
    ),
    (
        "voices-v1.0.bin",
        "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin",
        1_000_000,
    ),
)


class NarrationError(Exception):
    """The selected voice could not speak."""


class KokoroUnavailable(NarrationError):
    """Kokoro could not be loaded. Automatic mode may use the system voice."""


class Narrator:
    name = "narrator"

    def synthesize(self, text, dest):
        """Write speech for text and return the audio path."""
        raise NotImplementedError


def cache_dir():
    override = os.environ.get("EXPLAIN_KOKORO_DIR")
    if override:
        return Path(override)
    base = os.environ.get("XDG_CACHE_HOME")
    root = Path(base) if base else Path.home() / ".cache"
    return root / "explain" / "kokoro"


def _one_line(error):
    return " ".join(str(error).split())


def _weights_ready(folder):
    return all(
        (folder / name).is_file() and (folder / name).stat().st_size >= minimum
        for name, _url, minimum in WEIGHTS
    )


def _fetch(url, dest):
    partial = dest.with_name(dest.name + ".partial")
    request = urllib.request.Request(url, headers={"User-Agent": "exPlain"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, partial.open("wb") as out:
            shutil.copyfileobj(response, out)
        partial.replace(dest)
    except Exception:
        partial.unlink(missing_ok=True)
        raise


def download_weights(folder=None):
    """Download any missing Kokoro files and return the directory that holds them."""
    folder = Path(folder) if folder is not None else cache_dir()
    folder.mkdir(parents=True, exist_ok=True)
    for name, url, minimum in WEIGHTS:
        dest = folder / name
        if dest.is_file() and dest.stat().st_size >= minimum:
            continue
        print(f"Downloading {name} to {dest}", file=sys.stderr)
        _fetch(url, dest)
        if dest.stat().st_size < minimum:
            dest.unlink(missing_ok=True)
            raise KokoroUnavailable(
                f"Downloaded {name} was incomplete. "
                "Fix: python3 renderers/video/tts.py --download."
            )
    return folder


def lang_for_voice(voice):
    return _LANG.get((voice or "")[:1], "en-us")


def write_wav(path, samples, sample_rate):
    import numpy as np

    audio = np.asarray(samples, dtype=np.float32).reshape(-1)
    if audio.size == 0:
        raise ValueError("Narration clip is empty")
    pcm = (np.clip(audio, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(int(sample_rate))
        handle.writeframes(pcm.tobytes())


class KokoroNarrator(Narrator):
    name = "kokoro"

    def __init__(self, voice=None, model_dir=None):
        self.voice = voice or DEFAULT_VOICE
        self.model_dir = Path(model_dir) if model_dir else None
        self._engine = None

    def load(self):
        if self._engine is not None:
            return self
        try:
            from kokoro_onnx import Kokoro
        except ImportError as error:
            raise KokoroUnavailable(
                "kokoro-onnx is not installed "
                f"({_one_line(error)}). Fix: pip install -r requirements.txt."
            ) from error
        folder = self.model_dir or cache_dir()
        try:
            if not _weights_ready(folder):
                download_weights(folder)
        except KokoroUnavailable:
            raise
        except Exception as error:
            raise KokoroUnavailable(
                f"could not download Kokoro weights to {folder} ({_one_line(error)}). "
                "Fix: python3 renderers/video/tts.py --download, or set EXPLAIN_KOKORO_DIR "
                "to a directory that already contains kokoro-v1.0.onnx and voices-v1.0.bin."
            ) from error
        try:
            self._engine = Kokoro(
                str(folder / "kokoro-v1.0.onnx"), str(folder / "voices-v1.0.bin")
            )
            voices = set(self._engine.get_voices())
        except Exception as error:
            raise KokoroUnavailable(
                f"Kokoro failed to start ({_one_line(error)}). "
                "Fix: python3 renderers/video/tts.py --download and install espeak-ng "
                f"if its library cannot load. Weights directory: {folder}."
            ) from error
        if self.voice not in voices:
            raise NarrationError(
                f"Kokoro has no voice {self.voice!r}. "
                f"Fix: use a voice such as {DEFAULT_VOICE}, or pass --backend system for a system voice."
            )
        return self

    def synthesize(self, text, dest):
        self.load()
        dest = Path(dest)
        samples, rate = self._engine.create(
            text, voice=self.voice, speed=1.0, lang=lang_for_voice(self.voice),
        )
        write_wav(dest, samples, rate)
        return dest


def system_engine():
    for name in ("say", "espeak-ng", "espeak", "powershell"):
        if shutil.which(name):
            return name
    return None


def _is_kokoro_voice(voice):
    return bool(voice) and _KOKORO_VOICE.fullmatch(voice) is not None


def _system_voice(engine, voice):
    # A Kokoro id such as af_heart is not a macOS or espeak voice.
    if _is_kokoro_voice(voice):
        voice = None
    if engine == "say":
        return voice or "Samantha"
    if engine in ("espeak-ng", "espeak"):
        return voice or "en-us"
    return voice


def _powershell_script(wav_path, text_path, voice):
    wav = str(wav_path).replace("'", "''")
    source = str(text_path).replace("'", "''")
    choose = ""
    if voice:
        choose = f"$s.SelectVoice('{voice.replace(chr(39), chr(39) * 2)}'); "
    return (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.SetOutputToWaveFile('{wav}'); "
        f"{choose}"
        f"$s.Speak([IO.File]::ReadAllText('{source}', [Text.UTF8Encoding]::new($false))); "
        "$s.Dispose()"
    )


def _run(args, input_bytes=None):
    try:
        subprocess.run(
            args, input=input_bytes, check=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as error:
        detail = error.stderr.decode(errors="replace").strip() or f"exited {error.returncode}"
        raise NarrationError(f"{Path(args[0]).name} failed: {_one_line(detail)}") from error
    except OSError as error:
        raise NarrationError(f"{args[0]} could not be started: {error}") from error


class SystemNarrator(Narrator):
    def __init__(self, voice=None):
        self.engine = system_engine()
        if self.engine is None:
            raise NarrationError(
                "No system voice is available. "
                "Fix: on macOS the say command is built in; otherwise install espeak-ng "
                "(brew install espeak-ng, or sudo apt-get install espeak-ng)."
            )
        self.voice = _system_voice(self.engine, voice)
        self.name = self.engine

    @property
    def label(self):
        if self.voice:
            return f"{self.engine}, voice {self.voice}"
        return self.engine

    def synthesize(self, text, dest):
        dest = Path(dest)
        if self.engine == "say":
            target = dest.with_suffix(".aiff")
            _run(["say", "-v", self.voice, "-o", str(target), "--", text])
            return target
        if self.engine in ("espeak-ng", "espeak"):
            _run([self.engine, "-w", str(dest), "-v", self.voice, "--stdin"], input_bytes=text.encode())
            return dest
        text_path = dest.with_suffix(".txt")
        text_path.write_text(text, encoding="utf-8")
        _run(["powershell", "-NoProfile", "-Command", _powershell_script(dest, text_path, self.voice)])
        return dest


def _storyboard_field(plan, key):
    if not isinstance(plan, dict):
        return None
    value = plan.get(key)
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def resolve_narration(plan, voice, backend):
    """CLI voice and backend win. The storyboard may set voice and tts."""
    chosen_voice = voice or _storyboard_field(plan, "voice")
    chosen_backend = backend or _storyboard_field(plan, "tts") or "auto"
    if chosen_backend not in BACKENDS:
        raise ValueError(
            f"Unknown narration backend {chosen_backend!r}. Use auto, kokoro, or system."
        )
    return chosen_voice, chosen_backend


def load_narrator(backend, voice, plan=None):
    voice, backend = resolve_narration(plan, voice, backend)
    if backend == "system":
        return SystemNarrator(voice)
    if backend == "kokoro":
        return KokoroNarrator(voice).load()
    try:
        return KokoroNarrator(voice).load()
    except KokoroUnavailable as error:
        try:
            narrator = SystemNarrator(voice)
        except NarrationError as system_error:
            raise NarrationError(f"{error} {system_error}") from system_error
        reason = _one_line(error)
        if reason and not reason.endswith("."):
            reason += "."
        print(
            "warning: Kokoro narration unavailable: "
            f"{reason} Using the system voice ({narrator.label}).",
            file=sys.stderr,
        )
        return narrator


def main():
    parser = argparse.ArgumentParser(description="Download Kokoro narration weights.")
    parser.add_argument(
        "--download", action="store_true",
        help="Download kokoro-v1.0.onnx and voices-v1.0.bin into the Kokoro cache",
    )
    args = parser.parse_args()
    if not args.download:
        parser.error("Pass --download to fetch the Kokoro weights.")
    print(download_weights())


if __name__ == "__main__":
    try:
        main()
    except (OSError, NarrationError) as error:
        raise SystemExit(str(error)) from error
