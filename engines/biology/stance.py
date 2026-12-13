"""Shared studio stance in metres, used by the surface, solids and camera solver."""

from dataclasses import replace

import numpy as np


def spread(points, arm_weight=None):
    x, y, z = points.T

    def ramp(v):
        t = v.clip(0, 1)
        return t * t * (3 - 2 * t)

    threshold = 0.178 - 0.061 * ramp((y - 0.94) / 0.43)
    arm = (
        ramp((np.abs(x) - threshold) / 0.032)
        * ramp((y - 0.6) / 0.085)
        * ramp((1.51 - y) / 0.12)
    )
    if arm_weight is not None:
        arm = arm_weight
    leg = (1 - arm) * np.clip((0.87 - y) / 0.81, 0, 1)
    out = points.copy()
    out[:, 0] += np.sign(x) * (
        0.082 * leg + arm * (0.025 + 0.2 * np.clip(1.39 - y, 0, 0.55))
    )
    out[:, 2] += arm * np.clip(1.31 - y, 0, 0.5) * -0.005
    # Slight head turn toward the near shoulder, pivoting at the neck.
    theta = 0.38 * ramp((y - 1.438) / 0.107)
    out[:, 0] += x * (np.cos(theta) - 1) + z * np.sin(theta)
    out[:, 2] += z * (np.cos(theta) - 1) - x * np.sin(theta)
    return out


def transform_normals(points, normals):
    """Apply the cofactor of the deformation gradient to the atlas normals."""
    base = spread(points)
    a, b, c = [
        (spread(points + offset) - base) / 0.0001
        for offset in np.eye(3, dtype=np.float32) * 0.0001
    ]
    out = (
        np.cross(b, c) * normals[:, 0:1]
        + np.cross(c, a) * normals[:, 1:2]
        + np.cross(a, b) * normals[:, 2:3]
    )
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1.0e-6)


def posed_target(target):
    # Transform resolved targets without mutating the cached rest atlas.
    samples = (
        np.array(np.meshgrid(*zip(target.bbox_min, target.bbox_max))).reshape(3, -1).T
    )
    corners = spread(samples)
    anchors = spread(np.array([target.centroid, *target.anchors.values()]))
    return replace(
        target,
        bbox_min=corners.min(0),
        bbox_max=corners.max(0),
        centroid=anchors[0],
        anchors=dict(zip(target.anchors, anchors[1:])),
    )
