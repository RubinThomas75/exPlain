"""Deterministic particle envelope and depth-tested solids in atlas coordinates."""

import math

import numpy as np
from numba import njit
from PIL import Image
from scipy import ndimage


def body_cloud(vertices):
    """Smooth over gaps between individual meshes before sampling the outer skin."""
    step = 0.005
    origin = vertices.min(axis=0) - 6 * step
    cells = np.rint((vertices - origin) / step).astype(np.int32)
    occupied = np.zeros(cells.max(axis=0) + 7, dtype=bool)
    occupied[tuple(cells.T)] = True
    inflated = ndimage.binary_dilation(occupied, iterations=4)
    # Close open torso cavities without bridging the gap between limbs.
    for section in inflated.transpose(1, 0, 2):
        section[:] = ndimage.binary_fill_holes(section)
    volume = ndimage.binary_erosion(ndimage.binary_fill_holes(inflated), iterations=3)
    field = ndimage.gaussian_filter(volume.astype(np.float32), sigma=1.45)
    boundary = np.where((field > 0.24) & (field < 0.56))
    normal = -np.column_stack([g[boundary] for g in np.gradient(field)])
    strength = np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-5)
    normal /= strength
    surface = (
        np.column_stack(boundary) + normal * (field[boundary][:, None] - 0.4) / strength
    )
    rng = np.random.default_rng(193)
    index = rng.integers(len(surface), size=545000)
    points = surface[index] + rng.normal(0, 0.47, (len(index), 3))
    return np.column_stack(
        (origin + step * points, normal[index], rng.random(len(index)))
    ).astype(np.float32)


@njit(cache=True)
def _splat(cloud, view, focal, distance, image, coverage):
    height, width = coverage.shape
    for point in cloud:
        x, y, z, nx, ny, nz, seed = point
        depth = -(view[2, 0] * x + view[2, 1] * y + view[2, 2] * z + view[2, 3])
        if depth < 0.03:
            continue
        scale = focal / depth
        u = width / 2 + scale * (
            view[0, 0] * x + view[0, 1] * y + view[0, 2] * z + view[0, 3]
        )
        v = height / 2 - scale * (
            view[1, 0] * x + view[1, 1] * y + view[1, 2] * z + view[1, 3]
        )
        if u < 1 or v < 1 or u >= width - 2 or v >= height - 2:
            continue
        facing = view[2, 0] * nx + view[2, 1] * ny + view[2, 2] * nz
        rim = (1 - min(1.0, abs(facing))) ** 2
        # Thin distant samples continuously so a wide shot stays translucent.
        density = min(1.0, (scale / 1040) ** 1.6)
        intensity = (0.074 + 0.98 * seed**8) * (0.68 + 1.4 * rim) * density
        # Let the more distant limb recede as the camera moves in.
        intensity *= max(0.18, min(1.0, (distance / depth) ** 7))
        if facing < 0:
            intensity *= 0.33
        radius = min(1.65, 0.97 + scale * 0.00038 + 0.26 * seed)
        for j in range(int(v) - 1, int(v) + 3):
            for i in range(int(u) - 1, int(u) + 3):
                d2 = ((u - i) ** 2 + (v - j) ** 2) / (radius * radius)
                if d2 >= 1:
                    continue
                weight = intensity * (1 - d2) ** 2 * (1 - 0.94 * coverage[j, i])
                for channel, color in enumerate((158.0, 197.0, 232.0)):
                    image[j, i, channel] += weight * max(
                        0.0, color - image[j, i, channel]
                    )


@njit(cache=True)
def _triangles(screen, faces, colors, opacity, image, coverage):
    """Rasterize the nearest solid surface, independent of triangle order."""
    height, width = coverage.shape
    depth = np.full((height, width), np.inf, dtype=np.float32)
    for a, b, c in faces:
        x0, y0, z0 = screen[a]
        x1, y1, z1 = screen[b]
        x2, y2, z2 = screen[c]
        if min(z0, z1, z2) < 0.03:
            continue
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if abs(area) < 1e-7:
            continue
        for y in range(
            max(0, math.ceil(min(y0, y1, y2))), min(height, int(max(y0, y1, y2)) + 1)
        ):
            for x in range(
                max(0, math.ceil(min(x0, x1, x2))), min(width, int(max(x0, x1, x2)) + 1)
            ):
                u = ((x - x0) * (y2 - y0) - (y - y0) * (x2 - x0)) / area
                v = ((y - y0) * (x1 - x0) - (x - x0) * (y1 - y0)) / area
                w = 1 - u - v
                if min(u, v, w) < -1e-6:
                    continue
                distance = w * z0 + u * z1 + v * z2
                if distance >= depth[y, x]:
                    continue
                depth[y, x] = distance
                coverage[y, x] = opacity[a]
                for k, bg in enumerate((3.0, 8.0, 17.0)):
                    color = w * colors[a, k] + u * colors[b, k] + v * colors[c, k]
                    image[y, x, k] = bg + opacity[a] * (color - bg)


class ParticleBody:
    def __init__(self, vertices, indices, width, height):
        self.width, self.height = width, height
        self.cloud = body_cloud(vertices[:, :3])
        self.vertices = vertices
        self.faces = indices.reshape(-1, 3)
        self.ids = vertices[:, 9].astype(np.int32)
        self.face_ids = self.ids[self.faces[:, 0]]

    def draw(self, pose, state, tint, seconds):
        view = pose.view_matrix()
        focal = self.height / (2 * math.tan(math.radians(pose.fov_deg) / 2))
        image = np.empty((self.height, self.width, 3), dtype=np.float32)
        image[:] = (3, 8, 17)
        coverage = np.zeros(image.shape[:2], np.float32)
        visible = state[:, 2] > 0.001
        if visible.any():
            faces = self.faces[visible[self.face_ids]]
            ids, inverse = np.unique(faces.ravel(), return_inverse=True)
            vertices = self.vertices[ids]
            nodes = self.ids[ids]
            camera = vertices[:, :3] @ view[:3, :3].T + view[:3, 3]
            depth = -camera[:, 2]
            scale = focal / np.maximum(depth, 0.03)
            screen = np.column_stack(
                (
                    self.width / 2 + camera[:, 0] * scale,
                    self.height / 2 - camera[:, 1] * scale,
                    depth,
                )
            )
            normals = vertices[:, 3:6] @ view[:3, :3].T
            normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-6)
            diffuse = np.maximum(0, normals @ np.array([-0.45, 0.66, 0.6], np.float32))
            rim = (1 - np.abs(normals[:, 2])) ** 3
            light = 0.46 + 0.57 * diffuse + 0.15 * rim
            light *= 1 - 0.55 * state[nodes, 1]
            light *= 1 + 0.07 * state[nodes, 3] * math.sin(seconds * 3.8)
            base = vertices[:, 6:9]
            weight = state[nodes, :1]
            colors = (
                (base * (1 - weight) + tint[nodes, :3] * weight) * light[:, None] * 255
            )
            _triangles(
                screen, inverse.reshape(-1, 3), colors, state[nodes, 2], image, coverage
            )
        _splat(self.cloud, view, focal, pose.distance, image, coverage)
        return Image.fromarray(np.clip(image, 0, 255).astype(np.uint8)).convert("RGBA")
