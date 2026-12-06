"""Narration backends, fallback, and per-beat timing."""

import io
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
import wave
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

VIDEO = Path(__file__).resolve().parents[1] / "renderers" / "video"
sys.path.insert(0, str(VIDEO))

import media
import tts

ROOT = Path(__file__).resolve().parents[1]


def only(*names):
    found = set(names)

    def which(name):
        return f"/usr/bin/{name}" if name in found else None

    return which


def write_pcm(path, samples, value=0, rate=24000):
    frame = int(value).to_bytes(2, "little", signed=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(frame * samples)
    return path


class Tone:
    def synthesize(self, text, dest):
        return write_pcm(dest, 1000, 1000)


class NarrationSelectionTests(unittest.TestCase):
    def test_requirements_declare_kokoro(self):
        self.assertIn("kokoro-onnx", (ROOT / "requirements.txt").read_text(encoding="utf-8"))

    def test_cli_overrides_storyboard_voice_and_backend(self):
        plan = {"voice": "am_michael", "tts": "system"}
        self.assertEqual(tts.resolve_narration(plan, "af_bella", "kokoro"), ("af_bella", "kokoro"))
        self.assertEqual(tts.resolve_narration(plan, None, None), ("am_michael", "system"))
        self.assertEqual(tts.resolve_narration({}, None, None), (None, "auto"))

    def test_unknown_backend_is_rejected(self):
        with self.assertRaises(ValueError):
            tts.resolve_narration({"tts": "openai"}, None, None)

    def test_blank_storyboard_fields_are_ignored(self):
        self.assertEqual(tts.resolve_narration({"voice": "  ", "tts": ""}, None, None), (None, "auto"))

    def test_language_follows_the_voice_prefix(self):
        self.assertEqual(tts.lang_for_voice("af_heart"), "en-us")
        self.assertEqual(tts.lang_for_voice("bf_emma"), "en-gb")
        self.assertEqual(tts.lang_for_voice("zf_xiaobei"), "cmn")
        self.assertEqual(tts.lang_for_voice("Samantha"), "en-us")
        self.assertEqual(tts.lang_for_voice(None), "en-us")

    def test_default_kokoro_voice_is_af_heart(self):
        self.assertEqual(tts.KokoroNarrator(None).voice, "af_heart")

    def test_missing_package_explains_how_to_install(self):
        real_import = __import__

        def fake_import(name, *args, **kwargs):
            if name == "kokoro_onnx":
                raise ImportError("No module named 'kokoro_onnx'")
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", fake_import):
            with self.assertRaises(tts.KokoroUnavailable) as caught:
                tts.KokoroNarrator("af_heart").load()
        self.assertIn("pip install -r requirements.txt", str(caught.exception))

    def test_unknown_voice_does_not_fall_back(self):
        module = types.ModuleType("kokoro_onnx")

        class FakeKokoro:
            def __init__(self, model_path, voices_path):
                pass

            def get_voices(self):
                return ["af_heart"]

        module.Kokoro = FakeKokoro
        with patch.dict(sys.modules, {"kokoro_onnx": module}):
            with patch.object(tts, "_weights_ready", return_value=True):
                with redirect_stderr(io.StringIO()) as err:
                    with self.assertRaises(tts.NarrationError) as caught:
                        tts.load_narrator("auto", "Samantha", None)
        self.assertNotIsInstance(caught.exception, tts.KokoroUnavailable)
        self.assertIn("Samantha", str(caught.exception))
        self.assertEqual(err.getvalue(), "")

    def test_auto_uses_kokoro_when_it_loads(self):
        with patch.object(tts.KokoroNarrator, "load", lambda self: self):
            with redirect_stderr(io.StringIO()) as err:
                narrator = tts.load_narrator(None, None, {"voice": "am_michael", "tts": "auto"})
        self.assertEqual(err.getvalue(), "")
        self.assertIsInstance(narrator, tts.KokoroNarrator)
        self.assertEqual(narrator.voice, "am_michael")

    def test_forced_kokoro_does_not_fall_back(self):
        def boom(self):
            raise tts.KokoroUnavailable("kokoro-onnx is not installed (missing). Fix: pip install -r requirements.txt.")

        with patch.object(tts.KokoroNarrator, "load", boom):
            with redirect_stderr(io.StringIO()) as err:
                with self.assertRaises(tts.KokoroUnavailable):
                    tts.load_narrator("kokoro", None, {"tts": "system"})
        self.assertEqual(err.getvalue(), "")

    def test_auto_warns_once_and_uses_the_system_voice(self):
        def boom(self):
            raise tts.KokoroUnavailable(
                "kokoro-onnx is not installed\n(No module named 'kokoro_onnx').\n"
                "Fix: pip install -r requirements.txt."
            )

        with patch.object(tts.KokoroNarrator, "load", boom):
            with patch("tts.shutil.which", only("espeak-ng")):
                with redirect_stderr(io.StringIO()) as err:
                    narrator = tts.load_narrator("auto", "af_heart", None)
        warning = err.getvalue()
        self.assertEqual(warning.count("\n"), 1)
        self.assertTrue(warning.startswith("warning: Kokoro narration unavailable:"))
        self.assertIn("Fix: pip install -r requirements.txt.", warning)
        self.assertIn("Using the system voice (espeak-ng, voice en-us).", warning)
        self.assertNotIn("\n(", warning)
        self.assertEqual(narrator.engine, "espeak-ng")
        self.assertEqual(narrator.voice, "en-us")

    def test_auto_fails_when_neither_backend_can_speak(self):
        def boom(self):
            raise tts.KokoroUnavailable("kokoro-onnx is not installed (missing). Fix: pip install -r requirements.txt.")

        with patch.object(tts.KokoroNarrator, "load", boom):
            with patch("tts.shutil.which", only()):
                with redirect_stderr(io.StringIO()) as err:
                    with self.assertRaises(tts.NarrationError) as caught:
                        tts.load_narrator("auto", None, None)
        self.assertIn("pip install -r requirements.txt", str(caught.exception))
        self.assertIn("No system voice", str(caught.exception))
        self.assertEqual(err.getvalue(), "")

    def test_system_backend_skips_kokoro(self):
        with patch.object(tts.KokoroNarrator, "load", side_effect=AssertionError("loaded kokoro")):
            with patch("tts.shutil.which", only("espeak-ng")):
                narrator = tts.load_narrator("system", "en+f3", {"tts": "kokoro", "voice": "af_heart"})
        self.assertEqual(narrator.voice, "en+f3")
        self.assertEqual(narrator.engine, "espeak-ng")


class SystemVoiceTests(unittest.TestCase):
    def test_engine_order_prefers_say_then_espeak_then_powershell(self):
        with patch("tts.shutil.which", only("say", "espeak-ng", "powershell")):
            self.assertEqual(tts.system_engine(), "say")
        with patch("tts.shutil.which", only("espeak", "powershell")):
            self.assertEqual(tts.system_engine(), "espeak")
        with patch("tts.shutil.which", only("powershell")):
            self.assertEqual(tts.system_engine(), "powershell")
        with patch("tts.shutil.which", only()):
            self.assertIsNone(tts.system_engine())

    def test_say_voice_defaults_and_ignores_kokoro_ids(self):
        with patch("tts.shutil.which", only("say")):
            self.assertEqual(tts.SystemNarrator(None).voice, "Samantha")
            self.assertEqual(tts.SystemNarrator("Alex").voice, "Alex")
            self.assertEqual(tts.SystemNarrator("af_heart").voice, "Samantha")

    def test_espeak_voice_defaults_to_en_us(self):
        with patch("tts.shutil.which", only("espeak-ng")):
            self.assertEqual(tts.SystemNarrator(None).voice, "en-us")
            self.assertEqual(tts.SystemNarrator("af_bella").voice, "en-us")

    def test_missing_system_engine_explains_the_fix(self):
        with patch("tts.shutil.which", only()):
            with self.assertRaises(tts.NarrationError) as caught:
                tts.SystemNarrator(None)
        self.assertIn("espeak-ng", str(caught.exception))

    def test_say_command_passes_the_voice_and_text(self):
        seen = []

        def fake_run(args, input_bytes=None):
            seen.append((args, input_bytes))

        with patch("tts.shutil.which", only("say")):
            narrator = tts.SystemNarrator("Alex")
            with patch("tts._run", fake_run):
                path = narrator.synthesize("Hello -- there", Path("/tmp/beat.source.wav"))
        self.assertEqual(path, Path("/tmp/beat.source.aiff"))
        self.assertEqual(
            seen[0][0],
            ["say", "-v", "Alex", "-o", "/tmp/beat.source.aiff", "--", "Hello -- there"],
        )

    def test_espeak_reads_text_on_stdin(self):
        seen = []

        def fake_run(args, input_bytes=None):
            seen.append((args, input_bytes))

        with patch("tts.shutil.which", only("espeak-ng")):
            narrator = tts.SystemNarrator(None)
            with patch("tts._run", fake_run):
                path = narrator.synthesize("Hello", Path("/tmp/beat.wav"))
        self.assertEqual(path, Path("/tmp/beat.wav"))
        self.assertEqual(seen[0][0][:5], ["espeak-ng", "-w", "/tmp/beat.wav", "-v", "en-us"])
        self.assertEqual(seen[0][1], b"Hello")

    def test_powershell_writes_utf8_text_for_windows_speech(self):
        seen = []

        def fake_run(args, input_bytes=None):
            seen.append(args)

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "beat.wav"
            with patch("tts.shutil.which", only("powershell")):
                narrator = tts.SystemNarrator("Microsoft Zira")
                with patch("tts._run", fake_run):
                    self.assertEqual(narrator.synthesize("A reader’s question", dest), dest)
            self.assertEqual((dest.with_suffix(".txt")).read_text(encoding="utf-8"), "A reader’s question")
        command = seen[0]
        self.assertEqual(command[0], "powershell")
        self.assertIn("SetOutputToWaveFile", command[-1])
        self.assertIn("SelectVoice('Microsoft Zira')", command[-1])


class TimingTests(unittest.TestCase):
    def setUp(self):
        if shutil.which("ffmpeg") is None:
            self.skipTest("ffmpeg is not installed")

    def test_beat_frame_count_includes_the_pause(self):
        self.assertEqual(media.beat_frames(1), 13)
        self.assertEqual(media.beat_frames(800), 13)
        self.assertEqual(media.beat_frames(801), 14)

    def test_synthesized_beats_are_padded_to_whole_frames(self):
        plan = {"beats": [{"narration": "One"}, {"narration": "Two"}]}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with patch("media.load_narrator", return_value=Tone()):
                frames = media.make_audio(plan, folder)
            with wave.open(str(folder / "0.wav")) as clip:
                self.assertEqual(clip.getframerate(), media.SAMPLE_RATE)
                samples = clip.getnframes()
            self.assertEqual(plan["beats"][0]["frames"], media.beat_frames(samples))
            self.assertEqual(plan["beats"][0]["start"], 0)
            self.assertAlmostEqual(plan["beats"][1]["start"], plan["beats"][0]["frames"] / media.FPS)
            self.assertEqual(frames, plan["beats"][0]["frames"] + plan["beats"][1]["frames"])
            samples_per_frame = media.SAMPLE_RATE // media.FPS
            with wave.open(str(folder / "narration.wav")) as track:
                self.assertEqual(track.getnframes(), frames * samples_per_frame)
                pcm = track.readframes(track.getnframes())
            pad_start = samples * 2
            pad_end = plan["beats"][0]["frames"] * samples_per_frame * 2
            self.assertEqual(pcm[pad_start:pad_end], bytes(pad_end - pad_start))

    def test_cli_voice_overrides_the_storyboard(self):
        seen = {}

        def load(self):
            seen["voice"] = self.voice
            return self

        def speak(self, text, dest):
            return write_pcm(dest, 800)

        plan = {"voice": "am_michael", "tts": "kokoro", "beats": [{"narration": "Hi"}]}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "again").mkdir()
            with patch.object(tts.KokoroNarrator, "load", load):
                with patch.object(tts.KokoroNarrator, "synthesize", speak):
                    media.make_audio(plan, folder)
                    self.assertEqual(seen["voice"], "am_michael")
                    media.make_audio(plan, folder / "again", "af_bella")
        self.assertEqual(seen["voice"], "af_bella")

    def test_numbered_clips_skip_synthesis_and_are_measured(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clips = root / "clips"
            work = root / "work"
            clips.mkdir()
            work.mkdir()
            write_pcm(clips / "001.wav", 1000, rate=22050)
            plan = {"beats": [{"narration": "Hello"}], "tts": "kokoro"}
            with patch("media.load_narrator", side_effect=AssertionError("synthesized")):
                frames = media.make_audio(plan, work, narration_dir=clips)
            with wave.open(str(work / "0.wav")) as clip:
                self.assertEqual(clip.getframerate(), media.SAMPLE_RATE)
                samples = clip.getnframes()
            self.assertEqual(plan["beats"][0]["frames"], media.beat_frames(samples))
            self.assertEqual(frames, plan["beats"][0]["frames"])
            self.assertGreater(samples, 0)

    def test_missing_numbered_clip_names_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clips = root / "clips"
            clips.mkdir()
            write_pcm(clips / "001.wav", 400)
            plan = {"beats": [{"narration": "One"}, {"narration": "Two"}]}
            with self.assertRaises(ValueError) as caught:
                media.make_audio(plan, root / "work", narration_dir=clips)
        self.assertIn("002.wav", str(caught.exception))

    def test_empty_clip_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clips = root / "clips"
            work = root / "work"
            clips.mkdir()
            work.mkdir()
            write_pcm(clips / "001.wav", 0)
            plan = {"beats": [{"narration": "Hello"}]}
            with self.assertRaises((ValueError, subprocess.CalledProcessError)):
                media.make_audio(plan, work, narration_dir=clips)

    def test_system_voice_is_measured_like_any_other_clip(self):
        if shutil.which("espeak-ng") is None:
            self.skipTest("espeak-ng is not installed")
        plan = {"beats": [{"narration": "A reader’s question, measured once."}]}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with patch("tts.shutil.which", only("espeak-ng")):
                frames = media.make_audio(plan, folder, backend="system", voice="en-us")
            with wave.open(str(folder / "0.wav")) as clip:
                samples = clip.getnframes()
            self.assertEqual(plan["beats"][0]["frames"], media.beat_frames(samples))
            self.assertEqual(frames, plan["beats"][0]["frames"])
            self.assertGreater(samples, media.SAMPLE_RATE // 10)


class DownloadTests(unittest.TestCase):
    def test_finished_weights_are_not_downloaded_again(self):
        small = (
            ("kokoro-v1.0.onnx", "https://example.test/model", 4),
            ("voices-v1.0.bin", "https://example.test/voices", 4),
        )
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name, _url, minimum in small:
                (folder / name).write_bytes(b"x" * minimum)
            with patch.object(tts, "WEIGHTS", small):
                with patch.object(tts, "_fetch", side_effect=AssertionError("downloaded")):
                    self.assertEqual(tts.download_weights(folder), folder)

    def test_short_download_is_deleted(self):
        small = (
            ("kokoro-v1.0.onnx", "https://example.test/model", 8),
            ("voices-v1.0.bin", "https://example.test/voices", 8),
        )

        def fetch(url, dest):
            dest.write_bytes(b"tiny")

        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(tts, "WEIGHTS", small):
                with patch.object(tts, "_fetch", fetch):
                    with self.assertRaises(tts.KokoroUnavailable):
                        tts.download_weights(Path(tmp))
            self.assertFalse((Path(tmp) / "kokoro-v1.0.onnx").exists())

    def test_failed_fetch_removes_the_partial_file(self):
        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self, n=-1):
                raise TimeoutError("stalled")

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "kokoro-v1.0.onnx"
            with patch("tts.urllib.request.urlopen", return_value=Response()):
                with self.assertRaises(TimeoutError):
                    tts._fetch("https://example.test/model", dest)
            self.assertFalse(dest.exists())
            self.assertFalse(dest.with_name(dest.name + ".partial").exists())

    def test_download_failure_names_the_fix(self):
        try:
            import kokoro_onnx  # noqa: F401
        except ImportError:
            self.skipTest("kokoro-onnx is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(tts, "download_weights", side_effect=TimeoutError("timed out")):
                with self.assertRaises(tts.KokoroUnavailable) as caught:
                    tts.KokoroNarrator("af_heart", model_dir=tmp).load()
        message = str(caught.exception)
        self.assertIn("tts.py --download", message)
        self.assertIn(tmp, message)


class KokoroIntegrationTests(unittest.TestCase):
    def setUp(self):
        if shutil.which("ffmpeg") is None:
            self.skipTest("ffmpeg is not installed")
        if not tts._weights_ready(tts.cache_dir()):
            self.skipTest("Kokoro weights are not downloaded")

    def test_kokoro_measures_each_beat_and_keeps_a_stable_length(self):
        plan = {
            "voice": "af_heart",
            "beats": [
                {"narration": "Hello from Kokoro."},
                {"narration": "A second beat follows."},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            frames = media.make_audio(plan, folder)
            total = 0
            for index, beat in enumerate(plan["beats"]):
                with wave.open(str(folder / f"{index}.wav")) as clip:
                    self.assertEqual(clip.getframerate(), media.SAMPLE_RATE)
                    samples = clip.getnframes()
                self.assertEqual(beat["frames"], media.beat_frames(samples))
                self.assertAlmostEqual(beat["start"], total / media.FPS)
                total += beat["frames"]
            self.assertEqual(frames, total)
            narrator = tts.KokoroNarrator("af_heart")
            first = narrator.synthesize("Hello from Kokoro.", folder / "again-a.wav")
            second = narrator.synthesize("Hello from Kokoro.", folder / "again-b.wav")
            with wave.open(str(first)) as one, wave.open(str(second)) as two:
                self.assertEqual(one.getnframes(), two.getnframes())
                self.assertGreater(one.getnframes(), 1000)


class WavWriterTests(unittest.TestCase):
    def test_write_wav_clips_and_stores_pcm(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("numpy is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tone.wav"
            tts.write_wav(path, np.array([0.0, 0.5, -1.0, 2.0], dtype=np.float32), 24000)
            with wave.open(str(path)) as handle:
                self.assertEqual(handle.getnchannels(), 1)
                self.assertEqual(handle.getframerate(), 24000)
                self.assertEqual(handle.getnframes(), 4)
                stored = np.frombuffer(handle.readframes(4), dtype="<i2")
        expected = (np.clip(np.array([0.0, 0.5, -1.0, 2.0], dtype=np.float32), -1.0, 1.0) * 32767.0).astype("<i2")
        self.assertTrue(np.array_equal(stored, expected))

    def test_empty_audio_is_rejected(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("numpy is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                tts.write_wav(Path(tmp) / "empty.wav", np.array([], dtype=np.float32), 24000)


if __name__ == "__main__":
    unittest.main()
