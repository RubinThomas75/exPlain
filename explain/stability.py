"""Frame-to-frame camera stability.

Phase correlation on a downsampled grayscale pair. A held frame should not
reverse direction by more than a couple of pixels. A smooth pan may translate,
but it does not jitter back and forth.

A shape that grows, scales, or moves on its own is not camera shake. Two
concentric outlines agree at every point around a ring, so a single
whole-frame correlation picks one point on that ring and the next pair often
picks the opposite side. That showed up as an alternating shift of about the
amount the outline grew (roughly 8–9 pixels for the alveolus). The check
below keeps a shift only when the structured parts of the frame all move
together, the way a camera moves the background and the fixed marks with it.

The transform is pure NumPy-free so the unit test runs with the standard library.
"""

import math
import subprocess
from pathlib import Path


def _fft(values):
    n = len(values)
    if n == 1:
        return values
    even = _fft(values[0::2])
    odd = _fft(values[1::2])
    out = [0j] * n
    half = n // 2
    for k in range(half):
        angle = -2 * math.pi * k / n
        weight = complex(math.cos(angle), math.sin(angle)) * odd[k]
        out[k] = even[k] + weight
        out[k + half] = even[k] - weight
    return out


def _ifft(values):
    n = len(values)
    conjugated = [complex(value).conjugate() for value in values]
    transformed = _fft(conjugated)
    return [value.conjugate() / n for value in transformed]


def _fft2(grid):
    rows = [_fft(list(row)) for row in grid]
    height = len(rows)
    width = len(rows[0])
    cols = []
    for x in range(width):
        column = _fft([rows[y][x] for y in range(height)])
        cols.append(column)
    return [[cols[x][y] for x in range(width)] for y in range(height)]


def _ifft2(grid):
    height = len(grid)
    width = len(grid[0])
    conjugated = [[complex(grid[y][x]).conjugate() for x in range(width)] for y in range(height)]
    transformed = _fft2(conjugated)
    return [[transformed[y][x].conjugate() / (width * height) for x in range(width)] for y in range(height)]


def phase_shift(a, b):
    """Return (dx, dy, peak) in pixels of the arrays. Subpixel via a parabola."""
    height = len(a)
    width = len(a[0])
    fa = _fft2([[complex(a[y][x]) for x in range(width)] for y in range(height)])
    fb = _fft2([[complex(b[y][x]) for x in range(width)] for y in range(height)])
    cross = []
    for y in range(height):
        row = []
        for x in range(width):
            value = fa[y][x] * fb[y][x].conjugate()
            mag = abs(value)
            row.append(value / mag if mag > 1e-8 else 0j)
        cross.append(row)
    corr = _ifft2(cross)
    peak = -1.0
    px = py = 0
    for y in range(height):
        for x in range(width):
            mag = abs(corr[y][x])
            if mag > peak:
                peak = mag
                px, py = x, y

    def refine(index, limit, getter):
        left = getter((index - 1) % limit)
        mid = getter(index)
        right = getter((index + 1) % limit)
        denom = left - 2 * mid + right
        delta = 0.5 * (left - right) / denom if abs(denom) > 1e-8 else 0.0
        delta = max(-0.5, min(0.5, delta))
        wrapped = index + delta
        if wrapped > limit / 2:
            wrapped -= limit
        return wrapped

    dx = refine(px, width, lambda i: abs(corr[py][i]))
    dy = refine(py, height, lambda i: abs(corr[i][px]))
    # Positive dx means the second image's content sits to the right of the first.
    return -dx, -dy, peak


def _variance(tile):
    count = 0
    total = 0.0
    for row in tile:
        for value in row:
            total += value
            count += 1
    if not count:
        return 0.0
    mean = total / count
    acc = 0.0
    for row in tile:
        for value in row:
            delta = value - mean
            acc += delta * delta
    return acc / count


def _tiles(image, rows, cols):
    height = len(image)
    width = len(image[0])
    tile_h = height // rows
    tile_w = width // cols
    for row in range(rows):
        for col in range(cols):
            yield [
                line[col * tile_w:(col + 1) * tile_w]
                for line in image[row * tile_h:(row + 1) * tile_h]
            ]


def _magnitude(dx, dy):
    return math.hypot(dx, dy)


def global_shift(prev, nxt):
    """Return a camera translation in downsampled pixels, or (0, 0).

    Tiles that disagree, or a moving object in front of structure that stays
    put, are content motion. A camera shift is the one the confident tiles
    share, with no other structured tile pointing another way.
    """
    samples = []
    for left, right in zip(_tiles(prev, 2, 4), _tiles(nxt, 2, 4)):
        if _variance(left) < 40 and _variance(right) < 40:
            continue
        dx, dy, peak = phase_shift(left, right)
        samples.append((dx, dy, peak))
    usable = [sample for sample in samples if sample[2] >= 0.3 and _magnitude(sample[0], sample[1]) >= 0.3]
    if len(usable) < 2:
        return 0.0, 0.0
    best = max(sample[2] for sample in usable)
    strong = [sample for sample in usable if sample[2] >= max(0.45, 0.72 * best)]
    if len(strong) < 2:
        return 0.0, 0.0
    mean_x = sum(sample[0] for sample in strong) / len(strong)
    mean_y = sum(sample[1] for sample in strong) / len(strong)
    mean_mag = _magnitude(mean_x, mean_y)
    if mean_mag < 0.25:
        return 0.0, 0.0
    align_x = sum(sample[0] / _magnitude(sample[0], sample[1]) for sample in strong) / len(strong)
    align_y = sum(sample[1] / _magnitude(sample[0], sample[1]) for sample in strong) / len(strong)
    if _magnitude(align_x, align_y) < 0.85:
        return 0.0, 0.0
    for dx, dy, _peak in usable:
        dot = (dx * mean_x + dy * mean_y) / (_magnitude(dx, dy) * mean_mag)
        if dot < 0.25:
            return 0.0, 0.0
    xs = sorted(sample[0] for sample in strong)
    ys = sorted(sample[1] for sample in strong)
    mid = len(xs) // 2
    return xs[mid], ys[mid]


def shifts_jitter(shifts, min_px=2.0, max_px=24.0):
    """Handheld reversals.

    Both steps must be large enough to see and small enough to be camera
    shake. A cut that jumps by a hundred pixels is a new picture, not jitter.
    """
    found = []

    def handheld(value):
        return min_px <= abs(value) <= max_px

    for index in range(1, len(shifts)):
        ax, ay = shifts[index - 1]
        bx, by = shifts[index]
        if ax * bx < 0 and handheld(ax) and handheld(bx):
            found.append(f"frame {index} horizontal jitter {ax:.2f}px -> {bx:.2f}px")
        if ay * by < 0 and handheld(ay) and handheld(by):
            found.append(f"frame {index} vertical jitter {ay:.2f}px -> {by:.2f}px")
    return found


def check_frame_dir(folder, sample=3, min_px=2.0):
    """Phase-correlate rendered PNG frames. Returns a list of jitter findings."""
    folder = Path(folder)
    frames = sorted(folder.glob("frame-*.png"))
    if len(frames) < 4:
        return []
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-framerate", "30", "-i", str(folder / "frame-%06d.png"),
        "-vf", f"select=not(mod(n\\,{sample})),scale=128:64,format=gray",
        "-vsync", "vfr", "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1",
    ])
    stride = 128 * 64
    count = len(raw) // stride
    images = []
    for index in range(count):
        blob = raw[index * stride:(index + 1) * stride]
        images.append([list(blob[y * 128:(y + 1) * 128]) for y in range(64)])
    shifts = []
    scale_x = 1280 / 128
    scale_y = 720 / 64
    for prev, nxt in zip(images, images[1:]):
        dx, dy = global_shift(prev, nxt)
        shifts.append((dx * scale_x, dy * scale_y))
    return shifts_jitter(shifts, min_px=min_px)
