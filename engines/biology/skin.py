"""Fit the CC0 MakeHuman surface to the Ecorche standing pose (metres, Y up)."""

import hashlib
import ssl
import tempfile
import urllib.request
from pathlib import Path

import certifi
import numpy as np
from scipy.spatial.transform import Rotation

from engines.biology.atlas import atlas_cache_dir

URL = (
    "https://raw.githubusercontent.com/makehumancommunity/makehuman/"
    "a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj"
)
DIGEST = "8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c"


MORPHS = {
    "caucasian-male-young.target": "70e228ba7164737dae664454394536fc5935fa48d333c1a97d77e2dc6eacc5f5",
    "universal-male-young-maxmuscle-averageweight.target": "c171ff9cc95e96273beb3e3b1969a01988c2d4982ebc6fe04bf81cf72ee3b295",
}


def skin_path(name="makehuman-base.obj"):
    digest = DIGEST if name == "makehuman-base.obj" else MORPHS[name]
    url = (
        URL
        if name == "makehuman-base.obj"
        else URL.split("3dobjs")[0] + "targets/macrodetails/" + name
    )
    folder = atlas_cache_dir()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        return path
    context = ssl.create_default_context()
    context.load_verify_locations(certifi.where())
    with urllib.request.urlopen(url, context=context, timeout=45) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected MakeHuman mesh checksum")
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp) / path.name
        stage.write_bytes(data)
        stage.replace(path)
    return path


def _weight(value, start, end):
    u = np.clip((value - start) / (end - start), 0, 1)
    return u * u * (3 - 2 * u)


def _segment(points, start, end, target, target_end, thickness):
    axis = np.subtract(end, start)
    direction = np.subtract(target_end, target)
    cross = np.cross(axis, direction)
    angle = np.arctan2(np.linalg.norm(cross), axis @ direction)
    rotation = Rotation.from_rotvec(cross * angle / np.linalg.norm(cross))
    fraction = (points - start) @ axis / (axis @ axis)
    offset = points - start - fraction[:, None] * axis
    return target + fraction[:, None] * direction + rotation.apply(offset) * thickness


def _pose(points):
    # Work on one half and mirror. The source mesh has bent elbows and splayed feet.
    sign = np.sign(points[:, 0])
    points[:, 0] = np.abs(points[:, 0])
    x, y, z = points.T
    result = points.copy()
    result[:, 0] *= np.interp(y, [0.8, 1.0, 1.3, 1.5], [0.99, 1.0, 1.09, 1.0])
    result[:, 2] -= np.interp(
        y, [0.8, 1.0, 1.3, 1.45, 1.52], [0.007, 0.005, 0.009, 0.03, 0.05]
    )
    result[:, 1] = np.interp(
        y, [0, 0.07, 0.499, 0.918, 1.377, 1.72], [0, 0.07, 0.466, 0.894, 1.385, 1.72]
    )
    leg = 1 - _weight(y, 0.71, 0.91)
    center = np.interp(y, [0.071, 0.499, 0.918], [0.193, 0.150, 0.108])
    target = np.interp(y, [0.071, 0.499, 0.918], [0.078, 0.081, 0.094])
    angle = 0.41 * (1 - _weight(y, 0.07, 0.18))
    dx = (x - center) * 1.03
    dz = z - np.interp(y, [0.071, 0.499, 0.918], [0.019, 0.03, -0.004])
    result[:, 0] = (1 - leg) * result[:, 0] + leg * (
        target + dx * np.cos(angle) + dz * np.sin(angle)
    )
    result[:, 2] = (1 - leg) * result[:, 2] + leg * (
        dz * np.cos(angle)
        - dx * np.sin(angle)
        - 0.005
        - 0.024 * (1 - _weight(y, 0.06, 0.15))
    )
    # Register the shin and taper the ankle into the heel.
    shin = _weight(y, 0.07, 0.15) * (1 - _weight(y, 0.43, 0.55))
    posterior = 1 - _weight(result[:, 2], -0.045, 0.006)
    result[:, 2] += (0.014 - 0.026 * posterior) * shin
    result[:, 0] -= 0.009 * shin
    # Smooth transition at the ankle.
    result[:, 2] -= (
        0.005 * posterior * _weight(y, 0.05, 0.11) * (1 - _weight(y, 0.11, 0.18))
    )
    # Center the heel and forefoot on the atlas without moving the upper ankle.
    foot = 1 - _weight(y, 0.065, 0.145)
    result[:, 0] -= 0.014 * foot
    result[:, 2] += 0.012 * foot
    toes = foot * _weight(result[:, 2], 0.06, 0.155)
    result[:, 0] += 0.011 * toes
    result[:, 2] += 0.009 * toes
    shoulder, elbow, wrist = (
        [0.185, 1.377, 0.021],
        [0.35, 1.189, 0.019],
        [0.48, 1.064, 0.204],
    )
    upper, lower, palm = (
        [0.18, 1.385, 0.002],
        [0.22, 1.119, 0.010],
        [0.256, 0.882, 0.044],
    )
    arm = _segment(points, shoulder, elbow, upper, lower, 1.17)
    forearm = _segment(points, elbow, wrist, lower, palm, 1.16)
    bend = _weight(x + z * 0.3, 0.29, 0.423)[:, None]
    arm = arm * (1 - bend) + forearm * bend
    # Rotate the palm outwards, with the thumb on the lateral side.
    hand = _segment(points, wrist, [0.539, 0.94, 0.35], palm, [0.277, 0.73, 0.114], 1.0)
    axis = np.array([0.021, -0.152, 0.07])
    hand = palm + Rotation.from_rotvec(axis / np.linalg.norm(axis) * (-1.04)).apply(
        hand - palm
    )
    cuff = _weight(z + x * 0.32, 0.31, 0.393)[:, None]
    arm = arm * (1 - cuff) + hand * cuff
    sleeve = _weight(x, 0.154, 0.25) * _weight(y, 1.015, 1.13) + _weight(
        x, 0.27, 0.38
    ) * (1 - _weight(y, 1.015, 1.13))
    result[:, 2] -= (
        0.022
        * (1 - _weight(z, -0.032, 0.04))
        * _weight(y, 1.1, 1.34)
        * (1 - _weight(y, 1.39, 1.5))
    )
    # Round the deltoid and bring the elbow back over the humerus.
    result += sleeve[:, None] * (arm - result)

    # Register the inner elbow to the atlas in depth without displacing the wrist.
    depth_error = np.interp(
        arm[:, 1], [0.88, 1.0, 1.11, 1.2, 1.29, 1.38], [0, 0.022, 0.049, 0.04, 0.009, 0]
    )
    result[:, 2] -= sleeve * depth_error
    elbow_weight = (
        sleeve * _weight(arm[:, 1], 0.96, 1.09) * (1 - _weight(arm[:, 1], 1.16, 1.26))
    )
    result[:, 0] += elbow_weight * ((arm[:, 0] - 0.22) * 0.14 - 0.005)
    result[:, 2] += elbow_weight * (result[:, 2] + 0.008) * 0.14
    result[:, 0] *= sign
    from engines.biology.stance import spread

    return spread(result, sleeve).astype(np.float32)


def _smooth(points, faces):
    """Split each triangle once and relax the new surface along shared edges."""
    edges = np.sort(faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
    pairs, index = np.unique(edges, axis=0, return_inverse=True)
    ab, bc, ca = index.reshape(-1, 3).T + len(points)
    a, b, c = faces.T
    points = np.vstack((points, points[pairs].mean(axis=1)))
    faces = np.column_stack((a, ab, ca, ab, b, bc, ca, bc, c, ab, bc, ca)).reshape(
        -1, 3
    )
    src, dst = faces.ravel(), np.roll(faces, -1, axis=1).ravel()
    neighbors = np.zeros_like(points)
    np.add.at(neighbors, src, points[dst])
    return 0.52 * points + 0.48 * neighbors / np.bincount(src)[:, None], faces


def skin_mesh():
    vertices, faces = [], []
    body = False
    for line in skin_path().read_text().splitlines():
        if line.startswith("v "):
            vertices.append([float(n) for n in line.split()[1:]])
        elif line.startswith("g "):
            body = line.strip() == "g body"
        elif body and line.startswith("f "):
            ids = [int(v.split("/")[0]) - 1 for v in line.split()[1:]]
            for i in range(1, len(ids) - 1):
                faces.append((ids[0], ids[i], ids[i + 1]))
    used, indices = np.unique(np.asarray(faces).ravel(), return_inverse=True)
    points = np.asarray(vertices)
    for name in MORPHS:
        delta = np.loadtxt(skin_path(name))
        points[delta[:, 0].astype(int)] += delta[:, 1:]
    points = points[used]
    points[:, 1] -= points[:, 1].min()
    points *= 1.72 / points[:, 1].max()
    points = _pose(points)
    points, faces = _smooth(points, indices.reshape(-1, 3))
    points = points.astype(np.float32)
    a, b, c = points[faces].transpose(1, 0, 2)
    normals = np.zeros_like(points)
    cross = np.cross(b - a, c - a)
    for corner in faces.T:
        np.add.at(normals, corner, cross)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    return points, faces, normals


def sample_skin(mesh, count=880000):
    points, faces, normals = mesh
    a, b, c = points[faces].transpose(1, 0, 2)
    areas = np.linalg.norm(np.cross(b - a, c - a), axis=1).astype(float)
    rng = np.random.default_rng(193)
    triangles = faces[rng.choice(len(faces), count, p=areas / areas.sum())]
    u, v = rng.random((2, count))
    u = np.sqrt(u)
    weights = np.stack((1 - u, u * (1 - v), u * v), axis=1).astype(np.float32)
    xyz = np.einsum("ij,ijk->ik", weights, points[triangles])
    normal = np.einsum("ij,ijk->ik", weights, normals[triangles])
    return np.column_stack((xyz, normal, rng.random(count))).astype(np.float32)
