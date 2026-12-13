"""Illustrative Achilles fascicles in Ecorche rest coordinates.

The mesh has open, discontinuous ends. Draw continuous, tapered 3D strands
between its insertion and the lower calf instead of exposing the cut edges.
"""

import numpy as np
from numba import njit
from scipy.interpolate import PchipInterpolator

from engines.biology.stance import spread


def achilles_strands(side, count=350):
    # Illustrative cross sections fitted in mm along the calcaneal tendon and gastrocnemius.
    # Each row gives height, lateral offset, depth, half-width and half-thickness.
    profile = (
        np.array(
            [
                [24, 60, -51, 24, 23],
                [46, 57, -48, 19, 16],
                [85, 56, -43, 13, 8],
                [130, 58, -40, 13, 7],
                [170, 61, -41, 17, 9],
                [215, 65, -46, 30, 14],
                [255, 68, -53, 37, 16],
                [318, 71, -60, 42, 17],
            ]
        )
        * 0.001
    )
    y = np.linspace(profile[0, 0], profile[-1, 0], 100)
    x, z, a, b = PchipInterpolator(profile[:, 0], profile[:, 1:])(y).T
    rng = np.random.default_rng(489)
    angle = rng.uniform(0, 2 * np.pi, (count, 1)) + (y - 0.12) * 2.1
    radius = np.sqrt(rng.random((count, 1)))
    xyz = np.empty((count, len(y), 3), np.float32)
    xyz[:, :, 0] = (-1 if side == "right" else 1) * (x + a * radius * np.cos(angle))
    xyz[:, :, 1] = y
    xyz[:, :, 2] = z + b * radius * np.sin(angle)
    fade_in = ((y - rng.uniform(0.022, 0.050, (count, 1))) / 0.043).clip(0, 1)
    fade_out = ((rng.uniform(0.225, 0.32, (count, 1)) - y) / 0.13).clip(0, 1)
    density = fade_in**2 * (3 - 2 * fade_in) * fade_out**2 * (3 - 2 * fade_out)
    density *= 0.14 + 1.9 * rng.random((count, 1)) ** 3
    return spread(xyz.reshape(-1, 3)).reshape(xyz.shape), density.astype(np.float32)


@njit(cache=True)
def scatter(screen, density, surface, solid_depth, radiance, radius):
    """Integrate optical density along each projected strand, clipping to the body."""
    height, width = surface.shape
    for i in range(len(screen)):
        for j in range(screen.shape[1] - 1):
            x, y, z = screen[i, j]
            dx, dy, dz = screen[i, j + 1] - screen[i, j]
            if z < 0.03 or z + dz < 0.03:
                continue
            steps = max(1, int(max(abs(dx), abs(dy)) * 1.4))
            for k in range(steps):
                f = k / steps
                u, v = x + dx * f, y + dy * f
                if u < 2 or v < 2 or u >= width - 2 or v >= height - 2:
                    continue
                power = density[i, j] * (1 - f) + density[i, j + 1] * f
                for row in range(int(v) - 1, int(v) + 3):
                    for col in range(int(u) - 1, int(u) + 3):
                        if (
                            not np.isfinite(surface[row, col])
                            or z + dz * f > solid_depth[row, col]
                        ):
                            continue
                        falloff = max(
                            0.0, 1 - ((row - v) ** 2 + (col - u) ** 2) / radius**2
                        )
                        radiance[row, col] += power * falloff**2


def illuminate(
    strands, view, focal, image, surface, coverage, solid_depth, color, opacity
):
    xyz, density = strands
    camera = xyz @ view[:3, :3].T + view[:3, 3]
    depth = -camera[:, :, 2]
    scale = focal / np.maximum(0.03, depth)
    h, w = surface.shape
    screen = np.stack(
        (w / 2 + camera[:, :, 0] * scale, h / 2 - camera[:, :, 1] * scale, depth),
        axis=2,
    )
    radiance = np.zeros((h, w), np.float32)
    radius = min(1.95, 0.82 + float(np.median(scale)) * 0.00027)
    scatter(screen, density, surface, solid_depth, radiance, radius)
    mask = radiance > 0
    alpha = opacity * (1 - np.exp(-radiance[mask] * 0.102 * min(1.35, h / 1080)))
    image[mask] += alpha[:, None] * (color * 255 - image[mask])
    coverage[mask] = np.maximum(coverage[mask], alpha)
