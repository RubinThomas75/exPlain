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
def _depth_power(distance):
    """Fade the far limb more strongly during close-ups."""
    return 5 + 30 * min(1.0, 1.1 / distance) ** 3


@njit(cache=True)
def _splat(cloud, view, focal, distance, image, coverage, skin_depth):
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
        if skin_depth is not None:
            behind = depth - skin_depth[int(v + 0.5), int(u + 0.5)]
            if behind > 0.012:
                continue
            falloff = max(0.0, min(1.0, (distance / depth) ** _depth_power(distance)))
            intensity = (0.031 + 1.39 * seed**18) * (0.58 + 0.41 * rim)
            intensity *= min(1.0, (scale / 1350) ** 1.9) * falloff
            if facing < 0:
                intensity *= 0.14
            radius = 0.91 + 0.84 * seed**9 + min(0.24, scale * 0.00010)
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
def _triangles(screen, faces, colors, opacity, image, coverage, fibers=None):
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
                coverage[y, x] = (
                    w * opacity[a] + u * opacity[b] + v * opacity[c]
                    if fibers is not None
                    else opacity[a]
                )
                texture = 1.0
                if fibers is not None and fibers[a, 3] == 1:
                    # Fine, object-space mottling follows bone during an orbit.
                    px = w * fibers[a, 0] + u * fibers[b, 0] + v * fibers[c, 0]
                    py = w * fibers[a, 1] + u * fibers[b, 1] + v * fibers[c, 1]
                    pz = w * fibers[a, 2] + u * fibers[b, 2] + v * fibers[c, 2]
                    m = math.sin(
                        414 * px
                        + 381 * pz
                        + 387 * py
                        + 2 * math.sin(430 * py - 342 * px)
                    )
                    n = math.sin(
                        1581 * py
                        - 1342 * pz
                        + 871 * px
                        + m * 3
                        + 3 * math.sin(1671 * px + 1311 * py)
                    )
                    noise = math.sin(3910 * px + 2781 * py + 4328 * pz + n * 2)
                    texture += 0.048 * m + 0.067 * n + 0.093 * noise
                elif fibers is not None and fibers[a, 3] == 2:
                    # Cylindrical texture follows the mesh through camera moves.
                    fx = w * fibers[a, 0] + u * fibers[b, 0] + v * fibers[c, 0]
                    fy = w * fibers[a, 1] + u * fibers[b, 1] + v * fibers[c, 1]
                    theta = math.atan2(fy, fx)
                    grain = (
                        0.09 * math.sin(theta * 49)
                        + 0.05 * math.sin(theta * 87 + 1)
                        + 0.05 * math.sin(theta * 21)
                    )
                    texture += grain * min(1.0, 45 * math.sqrt(fx * fx + fy * fy))
                for k, bg in enumerate((3.0, 8.0, 17.0)):
                    color = w * colors[a, k] + u * colors[b, k] + v * colors[c, k]
                    image[y, x, k] = (
                        color * texture
                        if fibers is not None
                        else bg + opacity[a] * (color * texture - bg)
                    )

    return depth


class ParticleBody:
    def __init__(self, vertices, indices, width, height, studio=False, entries=()):
        self.width, self.height = width, height
        self.studio = studio
        if studio:
            from engines.biology.skin import sample_skin, skin_mesh
            from engines.biology.stance import spread, transform_normals

            vertices = vertices.copy()
            vertices[:, 3:6] = transform_normals(vertices[:, :3], vertices[:, 3:6])
            vertices[:, :3] = spread(vertices[:, :3])
            from engines.biology.tendon import achilles_strands

            self.contours = {
                e.node_index
                for e in entries
                if e.layer == "superficial muscles"
                or e.bbox_max[1] < 0.13
                or "patella" in e.name.lower()
            }
            self.strands = {
                e.node_index: achilles_strands(e.side)
                for e in entries
                if "calcaneal tendon" in e.name.lower()
            }
            self.mesh = skin_mesh()
            self.cloud = sample_skin(self.mesh)
        else:
            self.cloud = body_cloud(vertices[:, :3])
        self.vertices = vertices
        self.faces = indices.reshape(-1, 3)
        self.ids = vertices[:, 9].astype(np.int32)
        self.face_ids = self.ids[self.faces[:, 0]]

        if studio:
            contour_faces = self.faces[np.isin(self.face_ids, list(self.contours))]
            ids, inverse = np.unique(contour_faces.ravel(), return_inverse=True)
            self.contour_geometry = vertices[ids], inverse.reshape(-1, 3)
            self.materials = self._materials(entries)

    def _materials(self, entries):
        """Store object coordinates and a material ID per vertex for all frames."""
        coords = np.zeros((len(self.ids), 5), np.float32)
        coords[:, 4] = 1
        # Each atlas node occupies a contiguous range in the GLB vertex buffer.
        for entry in entries:
            node = entry.node_index
            span = slice(
                self.ids.searchsorted(node), self.ids.searchsorted(node, side="right")
            )
            xyz = self.vertices[span, :3]
            if entry.layer == "skeleton":
                coords[span, :3] = xyz
                coords[span, 3] = 1
                continue
            xyz = xyz - xyz.mean(axis=0)
            values, axes = np.linalg.eigh(xyz.T @ xyz)
            if values[2] > 4 * values[1]:
                coords[span, :2] = xyz @ axes[:, :2]
                coords[span, 3] = 2
                # Feather the exposed attachment tips of long muscles.
                axis = xyz @ axes[:, 2]
                u = (axis - axis.min()) / np.ptp(axis)
                edge = np.clip(np.minimum(u, 1 - u) / 0.155, 0, 1)
                coords[span, 4] = 0.08 + 0.92 * edge**2 * (3 - 2 * edge)
        return coords

    def _skin_pass(self, view, focal, distance, image):
        positions, faces, normals = self.mesh
        camera = positions @ view[:3, :3].T + view[:3, 3]
        depth = -camera[:, 2]
        scale = focal / np.maximum(depth, 0.03)
        screen = np.column_stack(
            (
                self.width / 2 + camera[:, 0] * scale,
                self.height / 2 - camera[:, 1] * scale,
                depth,
            )
        )
        normals = normals @ view[:3, :3].T
        facing = np.sum(-camera * normals, axis=1) / np.linalg.norm(camera, axis=1)
        fresnel = (1 - np.abs(facing).clip(0, 1)) ** 3
        softbox = (normals @ np.array([-0.48, 0.75, 0.46], np.float32)).clip(0, 1)
        light = (0.016 + 0.29 * softbox**3 + 1.03 * fresnel) * np.clip(
            (distance / np.maximum(depth, 0.03)) ** _depth_power(distance), 0.0, 1
        )
        colors = np.array([1, 5, 14], np.float32) + light[:, None] * np.array(
            [138, 162, 185], np.float32
        )
        return _triangles(
            screen,
            faces,
            colors,
            np.ones(len(positions), np.float32),
            image,
            np.zeros(image.shape[:2], np.float32),
        )

    def _contour_pass(self, view, focal, distance, image, surface):
        # Trace superficial muscles and foot bones through the envelope.
        vertices, faces = self.contour_geometry
        cam = vertices[:, :3] @ view[:3, :3].T + view[:3, 3]
        depth = -cam[:, 2]
        scale = focal / np.maximum(0.03, depth)
        screen = np.column_stack(
            (
                self.width / 2 + cam[:, 0] * scale,
                self.height / 2 - cam[:, 1] * scale,
                depth,
            )
        )
        normals = vertices[:, 3:6] @ view[:3, :3].T
        facing = np.abs(
            np.sum(-cam * normals, axis=1)
            / np.maximum(np.linalg.norm(cam, axis=1), 0.001)
        )
        rim = (1 - facing.clip(0, 1)) ** 2
        key = np.maximum(0, normals @ np.array([-0.46, 0.83, 0.26], np.float32))
        power = (0.39 * rim + 0.096 * key**3) * np.minimum(
            1, (distance / np.maximum(depth, 0.03)) ** _depth_power(distance)
        )
        colors = power[:, None] * np.array([145, 171, 196], np.float32)
        detail = np.zeros_like(image)
        inner = _triangles(
            screen, faces, colors, np.ones_like(depth), detail, np.zeros_like(surface)
        )
        mask = np.isfinite(surface) & np.isfinite(inner)
        gap = np.abs(surface[mask] - inner[mask])
        image[mask] += detail[mask] * np.exp(-gap[:, None] * 19)

    def draw(self, pose, state, tint, seconds):
        view = pose.view_matrix()
        focal = self.height / (2 * math.tan(math.radians(pose.fov_deg) / 2))
        image = np.empty((self.height, self.width, 3), dtype=np.float32)
        image[:] = (1, 5, 14) if self.studio else (3, 8, 17)
        coverage = np.zeros(image.shape[:2], np.float32)
        skin_depth = None
        if self.studio:
            skin_depth = self._skin_pass(view, focal, pose.distance, image)
            self._contour_pass(view, focal, pose.distance, image, skin_depth)
        visible = state[:, 2] > 0.001
        tendons = []
        if self.studio:
            tendons = [n for n in self.strands if visible[n]]
            visible[tendons] = False
        solid_depth = None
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
            if self.studio:
                key = np.maximum(
                    0, normals @ np.array([-0.40, 0.53, 0.747], np.float32)
                )
                specular = (
                    np.maximum(0, normals @ np.array([-0.29, 0.45, 0.844], np.float32))
                    ** 18
                )
                light = 0.23 + 0.71 * key**1.6 + 0.25 * rim + 0.22 * specular
                bone = tint[nodes, 3] > 0
                fill = np.maximum(0, normals @ np.array([0.81, 0.42, 0.39], np.float32))
                light[bone] = (
                    0.15
                    + 0.74 * key**2.7
                    + 0.22 * rim
                    + 0.19 * fill**3
                    + 0.26 * specular
                )[bone]
            light *= 1 - 0.55 * state[nodes, 1]
            light *= 1 + 0.07 * state[nodes, 3] * math.sin(seconds * 3.8)
            base = vertices[:, 6:9]
            if self.studio:
                base = base.copy()
                base[bone] = base[bone].mean(axis=1, keepdims=True) * np.array(
                    [0.91, 0.97, 1.0]
                )
            weight = state[nodes, :1]
            colors = (
                (base * (1 - weight) + tint[nodes, :3] * weight) * light[:, None] * 255
            )
            opacity = state[nodes, 2]
            if self.studio:
                # Attenuate context across depth but always preserve explicitly revealed nodes.
                fade = np.minimum(
                    1.0,
                    (pose.distance / np.maximum(0.03, depth))
                    ** _depth_power(pose.distance),
                )
                opacity = (
                    opacity
                    * np.where(state[nodes, 0] > 0, 1, fade)
                    * self.materials[ids, 4]
                )
            underlay = image.copy() if self.studio else None
            solid_depth = _triangles(
                screen,
                inverse.reshape(-1, 3),
                colors,
                opacity,
                image,
                coverage,
                self.materials[ids] if self.studio else None,
            )
            if self.studio:
                mask = np.isfinite(solid_depth)
                image[mask] = underlay[mask] + coverage[mask, None] * (
                    image[mask] - underlay[mask]
                )
        if tendons:
            from engines.biology.tendon import illuminate

            if solid_depth is None:
                solid_depth = np.full_like(coverage, np.inf)
            for n in tendons:
                color = tint[n, :3] if state[n, 0] else np.array([0.91, 0.83, 0.69])
                illuminate(
                    self.strands[n],
                    view,
                    focal,
                    image,
                    skin_depth,
                    coverage,
                    solid_depth,
                    color,
                    state[n, 2],
                )
        _splat(self.cloud, view, focal, pose.distance, image, coverage, skin_depth)
        frame = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8))
        if self.studio:
            # Soft spill from luminous edges, computed at quarter resolution.
            from PIL import ImageChops, ImageFilter

            glow = frame.reduce(4).point(
                [max(0, (i - 26) * 0.14) for i in range(256)] * 3
            )
            frame = ImageChops.screen(
                frame, glow.filter(ImageFilter.GaussianBlur(3)).resize(frame.size)
            )
        return frame.convert("RGBA")
