"""Camera framing solver, orbital interpolation, and 3D->2D framing verification.

Coordinate convention (matching ecorche.glb):
  +Y up, figure faces +Z (anterior), back faces -Z (posterior),
  anatomical left is +X, anatomical right is -X.

Azimuth convention (degrees around +Y):
  0   -> anterior (front, camera on +Z)
  180 -> posterior (back, camera on -Z)
  +90 -> anatomical left side (camera on +X)
  -90 -> anatomical right side (camera on -X)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

DEFAULT_FOV_DEG = 32.0
DEFAULT_ELEVATION_DEG = 6.0


@dataclass(frozen=True)
class CameraPose:
    target: tuple[float, float, float]
    azimuth_deg: float
    elevation_deg: float
    distance: float
    fov_deg: float = DEFAULT_FOV_DEG

    def eye(self) -> np.ndarray:
        az = math.radians(self.azimuth_deg)
        el = math.radians(self.elevation_deg)
        cos_el = math.cos(el)
        offset = np.array(
            [
                math.sin(az) * cos_el * self.distance,
                math.sin(el) * self.distance,
                math.cos(az) * cos_el * self.distance,
            ],
            dtype=np.float32,
        )
        return np.array(self.target, dtype=np.float32) + offset

    def view_matrix(self) -> np.ndarray:
        eye = self.eye()
        target = np.array(self.target, dtype=np.float32)
        up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        forward = target - eye
        norm_f = float(np.linalg.norm(forward))
        forward = forward / max(norm_f, 1e-6)
        right = np.cross(forward, up)
        norm_r = float(np.linalg.norm(right))
        if norm_r < 1e-5:
            right = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        else:
            right = right / norm_r
        cam_up = np.cross(right, forward)
        m = np.eye(4, dtype=np.float32)
        m[0, :3] = right
        m[1, :3] = cam_up
        m[2, :3] = -forward
        m[0, 3] = -float(np.dot(right, eye))
        m[1, 3] = -float(np.dot(cam_up, eye))
        m[2, 3] = float(np.dot(forward, eye))
        return m

    def projection_matrix(self, aspect: float, near: float = 0.03, far: float = 12.0) -> np.ndarray:
        f = 1.0 / math.tan(math.radians(self.fov_deg) * 0.5)
        p = np.zeros((4, 4), dtype=np.float32)
        p[0, 0] = f / aspect
        p[1, 1] = f
        p[2, 2] = (far + near) / (near - far)
        p[2, 3] = (2.0 * far * near) / (near - far)
        p[3, 2] = -1.0
        return p

    def mvp(self, aspect: float) -> np.ndarray:
        return self.projection_matrix(aspect) @ self.view_matrix()

    def to_dict(self) -> dict[str, Any]:
        return {
            "target": [round(float(v), 5) for v in self.target],
            "azimuth_deg": round(float(self.azimuth_deg), 3),
            "elevation_deg": round(float(self.elevation_deg), 3),
            "distance": round(float(self.distance), 5),
            "fov_deg": round(float(self.fov_deg), 3),
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "CameraPose":
        t = raw["target"]
        return cls(
            target=(float(t[0]), float(t[1]), float(t[2])),
            azimuth_deg=float(raw["azimuth_deg"]),
            elevation_deg=float(raw["elevation_deg"]),
            distance=float(raw["distance"]),
            fov_deg=float(raw.get("fov_deg", DEFAULT_FOV_DEG)),
        )


def resolve_view_angles(
    view: str | None = None,
    side: str = "right",
    azimuth_deg: float | None = None,
    elevation_deg: float | None = None,
) -> tuple[float, float]:
    """Resolve human view names ('posterior', 'lateral', 'side', 'anterior', etc.) to angles."""
    sign = 1.0 if side == "left" else -1.0  # +X is anatomical left, -X is anatomical right
    presets: dict[str, tuple[float, float]] = {
        "anterior": (0.0, 5.0),
        "front": (0.0, 5.0),
        "posterior": (180.0, 5.0),
        "back": (180.0, 5.0),
        "lateral": (sign * 90.0, 5.0),
        "side": (sign * 90.0, 5.0),
        "medial": (-sign * 90.0, 5.0),
        "left_side": (90.0, 5.0),
        "left": (90.0, 5.0),
        "right_side": (-90.0, 5.0),
        "right": (-90.0, 5.0),
        "three_quarter_front": (sign * 34.0, 8.0),
        "three_quarter_anterior": (sign * 34.0, 8.0),
        "three_quarter_back": (sign * 146.0, 8.0),
        "three_quarter_posterior": (sign * 146.0, 8.0),
        "posterolateral": (sign * 135.0, 6.0),
        "anterolateral": (sign * 45.0, 6.0),
    }
    key = (view or "anterior").strip().lower().replace("-", "_").replace(" ", "_")
    base_az, base_el = presets.get(key, (0.0, DEFAULT_ELEVATION_DEG))
    az = float(azimuth_deg) if azimuth_deg is not None else base_az
    el = float(elevation_deg) if elevation_deg is not None else base_el
    return az, el


def describe_view(azimuth_deg: float, side: str = "right") -> str:
    """Human-readable orientation badge for the current camera azimuth."""
    a = ((azimuth_deg + 180.0) % 360.0) - 180.0
    abs_a = abs(a)
    if abs_a <= 22.0:
        return "ANTERIOR VIEW"
    if abs_a >= 158.0:
        return "POSTERIOR VIEW"
    if 68.0 <= abs_a <= 112.0:
        if side == "right":
            return "LATERAL VIEW" if a < 0 else "MEDIAL VIEW"
        if side == "left":
            return "LATERAL VIEW" if a > 0 else "MEDIAL VIEW"
        return "LATERAL VIEW"
    if abs_a < 68.0:
        return "ANTEROLATERAL VIEW"
    return "POSTEROLATERAL VIEW"


def _box_corners(bmin: np.ndarray, bmax: np.ndarray) -> np.ndarray:
    xs = [bmin[0], bmax[0]]
    ys = [bmin[1], bmax[1]]
    zs = [bmin[2], bmax[2]]
    return np.array([(x, y, z) for x in xs for y in ys for z in zs], dtype=np.float32)


def frame_boxes(
    boxes: list[tuple[np.ndarray, np.ndarray]],
    azimuth_deg: float,
    elevation_deg: float = DEFAULT_ELEVATION_DEG,
    aspect: float = 16.0 / 9.0,
    fov_deg: float = DEFAULT_FOV_DEG,
    padding: float = 1.45,
    distance_scale: float = 1.0,
    subtitle_margin: float = 0.12,
) -> CameraPose:
    """Solve exact camera target and distance so every box fits cleanly in view."""
    if not boxes:
        return CameraPose((0.0, 0.9, 0.0), azimuth_deg, elevation_deg, 3.2, fov_deg)

    all_min = np.min([b[0] for b in boxes], axis=0)
    all_max = np.max([b[1] for b in boxes], axis=0)
    center = (all_min + all_max) * 0.5
    corners = _box_corners(all_min, all_max)

    az = math.radians(azimuth_deg)
    el = math.radians(elevation_deg)
    cos_el = math.cos(el)
    view_dir = np.array(
        [math.sin(az) * cos_el, math.sin(el), math.cos(az) * cos_el],
        dtype=np.float32,
    )
    forward = -view_dir
    up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    right = np.cross(forward, up)
    right /= max(float(np.linalg.norm(right)), 1e-6)
    cam_up = np.cross(right, forward)

    rel = corners - center
    rx = np.abs(rel @ right)
    ry = np.abs(rel @ cam_up)
    rz = rel @ view_dir  # positive toward camera

    half_w = max(float(rx.max()), 0.04)
    half_h = max(float(ry.max()), 0.04)
    front_depth = max(float(rz.max()), 0.02)

    tan_y = math.tan(math.radians(fov_deg) * 0.5)
    tan_x = tan_y * aspect
    usable_y = max(0.55, 1.0 - subtitle_margin)
    dist_y = (half_h * padding) / (tan_y * usable_y)
    dist_x = (half_w * padding) / (tan_x * 0.72)  # leave horizontal room for crisp callout pills
    distance = max(dist_x, dist_y) + front_depth
    distance = max(0.28, distance * float(distance_scale))

    # Slight vertical offset so the framed anatomy sits slightly above the bottom caption bar
    y_shift = -subtitle_margin * 0.35 * (distance * tan_y)
    target = center + cam_up * y_shift
    return CameraPose(
        target=(float(target[0]), float(target[1]), float(target[2])),
        azimuth_deg=float(azimuth_deg),
        elevation_deg=float(elevation_deg),
        distance=float(distance),
        fov_deg=float(fov_deg),
    )


def smoothstep5(u: float) -> float:
    x = max(0.0, min(1.0, float(u)))
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def shortest_angle_delta(a_deg: float, b_deg: float) -> float:
    return ((b_deg - a_deg + 180.0) % 360.0) - 180.0


def interpolate_pose(a: CameraPose, b: CameraPose, u: float, turn_direction: str | None = None) -> CameraPose:
    """Smoothly orbit & zoom between poses using shortest angular arc (or explicit turn)."""
    s = smoothstep5(u)
    delta_az = shortest_angle_delta(a.azimuth_deg, b.azimuth_deg)
    if turn_direction == "ccw" and delta_az < 0:
        delta_az += 360.0
    elif turn_direction == "cw" and delta_az > 0:
        delta_az -= 360.0
    elif abs(abs(delta_az) - 180.0) < 1e-3:
        # Deterministic natural front-facing turn when reversing 180 degrees
        delta_az = 180.0

    # Logarithmic interpolation on distance feels constant-speed during deep zooms
    dist = math.exp((1.0 - s) * math.log(max(a.distance, 1e-3)) + s * math.log(max(b.distance, 1e-3)))
    target = (
        a.target[0] + (b.target[0] - a.target[0]) * s,
        a.target[1] + (b.target[1] - a.target[1]) * s,
        a.target[2] + (b.target[2] - a.target[2]) * s,
    )
    return CameraPose(
        target=target,
        azimuth_deg=a.azimuth_deg + delta_az * s,
        elevation_deg=a.elevation_deg + (b.elevation_deg - a.elevation_deg) * s,
        distance=dist,
        fov_deg=a.fov_deg + (b.fov_deg - a.fov_deg) * s,
    )


def project_point(point_3d: np.ndarray, mvp: np.ndarray, width: int, height: int) -> tuple[float, float, float, bool]:
    """Project a 3D world point to pixel coordinates (x, y, ndc_z, in_front)."""
    v = np.array([point_3d[0], point_3d[1], point_3d[2], 1.0], dtype=np.float32)
    clip = mvp @ v
    w = float(clip[3])
    if w <= 1e-5:
        return (-1000.0, -1000.0, 2.0, False)
    ndc_x = float(clip[0]) / w
    ndc_y = float(clip[1]) / w
    ndc_z = float(clip[2]) / w
    px = (ndc_x * 0.5 + 0.5) * width
    py = (1.0 - (ndc_y * 0.5 + 0.5)) * height
    return (px, py, ndc_z, -1.0 <= ndc_z <= 1.0)


def verify_framing(
    pose: CameraPose,
    named_boxes: list[tuple[str, np.ndarray, np.ndarray]],
    width: int = 1280,
    height: int = 720,
    margin: float = 0.03,
) -> dict[str, Any]:
    """Check whether every focus/keep_in_view structure sits inside the safe screen frame."""
    mvp = pose.mvp(width / height)
    reports = []
    all_ok = True
    for name, bmin, bmax in named_boxes:
        corners = _box_corners(bmin, bmax)
        xs, ys = [], []
        in_front = True
        for c in corners:
            px, py, _, ok = project_point(c, mvp, width, height)
            if not ok:
                in_front = False
            xs.append(px / width)
            ys.append(py / height)
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        in_frame = (
            in_front
            and min_x >= margin
            and max_x <= 1.0 - margin
            and min_y >= margin
            and max_y <= 1.0 - margin
        )
        if not in_frame:
            all_ok = False
        reports.append({
            "target": name,
            "in_frame": in_frame,
            "screen_box": {
                "x0": round(min_x, 3),
                "y0": round(min_y, 3),
                "x1": round(max_x, 3),
                "y1": round(max_y, 3),
            },
            "coverage_pct": round(max(0.0, (max_x - min_x) * (max_y - min_y) * 100.0), 2),
        })
    return {
        "all_in_frame": all_ok,
        "targets": reports,
    }
