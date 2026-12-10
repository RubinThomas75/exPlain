"""Phase correlation catches a shaky camera and accepts a still one."""

import math
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from explain.stability import check_frame_dir, phase_shift, shifts_jitter

FFMPEG = shutil.which("ffmpeg")


def solid(width, height, value=40):
    return [[float(value) for _ in range(width)] for _ in range(height)]


def block(width, height, ox, oy):
    grid = solid(width, height, 10)
    for y in range(8, 24):
        for x in range(12, 40):
            yy = (y + oy) % height
            xx = (x + ox) % width
            grid[yy][xx] = 200
    return grid


class PhaseCorrelationTests(unittest.TestCase):
    def test_recovers_a_known_shift(self):
        width, height = 64, 32
        original = block(width, height, 0, 0)
        moved = block(width, height, 5, 0)
        dx, dy, _peak = phase_shift(original, moved)
        self.assertAlmostEqual(dx, 5, delta=0.6)
        self.assertAlmostEqual(dy, 0, delta=0.6)

    def test_a_held_frame_is_not_jitter(self):
        self.assertEqual(shifts_jitter([(0.1, 0.0), (0.1, 0.0), (-0.2, 0.1)]), [])

    def test_handheld_reversal_fails(self):
        shaky = [(4.0, 0.2), (-4.5, 0.1), (4.2, -0.2), (-3.8, 0.4)]
        self.assertTrue(shifts_jitter(shaky))

    def test_a_steady_pan_passes(self):
        pan = [(3.0, 0.0), (3.1, 0.0), (2.9, 0.1), (3.0, 0.0)]
        self.assertEqual(shifts_jitter(pan), [])

    def test_a_hard_cut_is_not_camera_shake(self):
        cut = [(4.0, 0.0), (-160.0, 80.0), (90.0, -40.0)]
        self.assertEqual(shifts_jitter(cut), [])


def _write_frame(path, raw, width=1280, height=720):
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray",
         "-s", f"{width}x{height}", "-i", "pipe:0", str(path)],
        input=raw, check=True,
    )


def _circle_frame(radius, width=1280, height=720):
    raw = bytearray(width * height)
    cx, cy, stroke = width / 2, height / 2, 4
    y0 = max(0, int(cy - radius - stroke))
    y1 = min(height, int(cy + radius + stroke) + 1)
    x0 = max(0, int(cx - radius - stroke))
    x1 = min(width, int(cx + radius + stroke) + 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            distance = abs(math.hypot(x - cx, y - cy) - radius)
            if distance <= stroke:
                raw[y * width + x] = 230
    return raw


def _marked_frame(width=1280, height=720):
    raw = bytearray(width * height)
    blocks = (
        (40, 40, 180, 120, 210),
        (1000, 40, 200, 100, 180),
        (60, 520, 220, 140, 160),
        (980, 500, 200, 150, 140),
        (480, 300, 160, 90, 200),
    )
    for left, top, wide, tall, value in blocks:
        for y in range(top, top + tall):
            start = y * width + left
            raw[start:start + wide] = bytes([value]) * wide
    return raw


def _shift(raw, ox, oy, width=1280, height=720):
    out = bytearray(width * height)
    for y in range(height):
        source = y - oy
        if not 0 <= source < height:
            continue
        row = raw[source * width:(source + 1) * width]
        if ox >= 0:
            out[y * width + ox:(y + 1) * width] = row[:width - ox]
        else:
            out[y * width:y * width + width + ox] = row[-ox:]
    return out


class FrameDirTests(unittest.TestCase):
    def test_a_growing_centered_shape_passes(self):
        if not FFMPEG:
            self.skipTest("ffmpeg is required")
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for index in range(18):
                _write_frame(folder / f"frame-{index:06d}.png", _circle_frame(40 + index * 10))
            self.assertEqual(check_frame_dir(folder), [])

    def test_injected_handheld_shake_fails(self):
        if not FFMPEG:
            self.skipTest("ffmpeg is required")
        base = _marked_frame()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for index in range(18):
                offset = 8 if (index // 3) % 2 == 0 else 0
                _write_frame(folder / f"frame-{index:06d}.png", _shift(base, offset, 0))
            self.assertTrue(check_frame_dir(folder))


if __name__ == "__main__":
    unittest.main()
