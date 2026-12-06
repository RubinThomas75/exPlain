"""Phase correlation catches a shaky camera and accepts a still one."""

import unittest

from explain.stability import phase_shift, shifts_jitter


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


if __name__ == "__main__":
    unittest.main()
