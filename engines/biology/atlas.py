"""Semantic 3D anatomical atlas loader, cache, and alias/landmark resolver.

Uses Charleeh/ecorche (CC BY-SA 4.0, derived from BodyParts3D + Z-Anatomy):
634 individually named meshes (skeleton, deep muscles, superficial muscles)
in a single meter-scale Y-up coordinate frame facing +Z with soles at y = 0.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import ssl
import struct
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import certifi
import numpy as np

ECORCHE_URL = "https://raw.githubusercontent.com/Charleeh/ecorche/main/model/ecorche.glb"
ECORCHE_ATTRIBUTION = "Ecorche 3D Atlas (CC BY-SA 4.0), built from BodyParts3D & Z-Anatomy"
ROOT_SCALE = 0.0001  # ecorche.glb stores quantized int16 coordinates in 0.1 mm units

COMP_DTYPES = {
    5120: np.int8,
    5121: np.uint8,
    5122: np.int16,
    5123: np.uint16,
    5125: np.uint32,
    5126: np.float32,
}
TYPE_COUNTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

# High-level everyday & clinical aliases mapped to exact canonical base names
# (side prefix "Left " / "Right " is applied automatically when side-specific).
SIDE_ALIASES: dict[str, list[str]] = {
    "achilles": ["{Side} calcaneal tendon"],
    "achilles tendon": ["{Side} calcaneal tendon"],
    "calcaneal tendon": ["{Side} calcaneal tendon"],
    "heel": ["{Side} calcaneus"],
    "heel bone": ["{Side} calcaneus"],
    "calcaneus": ["{Side} calcaneus"],
    "gastrocnemius": [
        "Lateral head of {side} gastrocnemius",
        "Medial head of {side} gastrocnemius",
    ],
    "soleus": ["{Side} soleus"],
    "calf": [
        "Lateral head of {side} gastrocnemius",
        "Medial head of {side} gastrocnemius",
        "{Side} soleus",
        "{Side} calcaneal tendon",
    ],
    "triceps surae": [
        "Lateral head of {side} gastrocnemius",
        "Medial head of {side} gastrocnemius",
        "{Side} soleus",
        "{Side} calcaneal tendon",
    ],
    "biceps": [
        "Long head of {side} biceps brachii",
        "Short head of {side} biceps brachii",
    ],
    "biceps brachii": [
        "Long head of {side} biceps brachii",
        "Short head of {side} biceps brachii",
    ],
    "upper arm": [
        "Long head of {side} biceps brachii",
        "Short head of {side} biceps brachii",
        "{Side} brachialis",
        "Long head of {side} triceps brachii",
        "Lateral head of {side} triceps brachii",
        "Medial head of {side} triceps brachii",
        "{Side} humerus",
    ],
    "brachialis": ["{Side} brachialis"],
    "triceps": [
        "Long head of {side} triceps brachii",
        "Lateral head of {side} triceps brachii",
        "Medial head of {side} triceps brachii",
    ],
    "triceps brachii": [
        "Long head of {side} triceps brachii",
        "Lateral head of {side} triceps brachii",
        "Medial head of {side} triceps brachii",
    ],
    "deltoid": [
        "Clavicular part of {side} deltoid",
        "Acromial part of {side} deltoid",
        "Spinal part of {side} deltoid",
    ],
    "delts": [
        "Clavicular part of {side} deltoid",
        "Acromial part of {side} deltoid",
        "Spinal part of {side} deltoid",
    ],
    "pectoralis major": [
        "Clavicular part of {side} pectoralis major",
        "Sternocostal part of {side} pectoralis major",
        "Abdominal part of {side} pectoralis major",
    ],
    "pecs": [
        "Clavicular part of {side} pectoralis major",
        "Sternocostal part of {side} pectoralis major",
        "Abdominal part of {side} pectoralis major",
    ],
    "chest": [
        "Clavicular part of {side} pectoralis major",
        "Sternocostal part of {side} pectoralis major",
        "Abdominal part of {side} pectoralis major",
        "{Side} pectoralis minor",
    ],
    "rotator cuff": [
        "{Side} supraspinatus",
        "{Side} infraspinatus muscle",
        "{Side} teres minor",
        "{Side} subscapularis",
    ],
    "infraspinatus": ["{Side} infraspinatus muscle"],
    "obliques": ["{Side} external oblique", "{Side} internal oblique"],
    "oblique": ["{Side} external oblique", "{Side} internal oblique"],
    "abdominal wall": [
        "{Side} rectus abdominis",
        "{Side} external oblique",
        "{Side} internal oblique",
        "{Side} transversus abdominis",
    ],
    "core": [
        "{Side} rectus abdominis",
        "{Side} external oblique",
        "{Side} internal oblique",
        "{Side} transversus abdominis",
    ],
    "iliopsoas": ["{Side} psoas major", "{Side} iliacus"],
    "psoas": ["{Side} psoas major"],
    "hip flexors": [
        "{Side} psoas major",
        "{Side} iliacus",
        "{Side} rectus femoris",
        "{Side} sartorius",
        "{Side} tensor fasciae latae",
    ],
    "erector spinae": [
        "{Side} iliocostalis lumborum",
        "{Side} iliocostalis thoracis",
        "{Side} iliocostalis cervicis",
        "{Side} longissimus thoracis",
        "{Side} longissimus cervicis",
        "{Side} longissimus capitis",
        "{Side} spinalis thoracis",
    ],
    "spinal erectors": [
        "{Side} iliocostalis lumborum",
        "{Side} iliocostalis thoracis",
        "{Side} iliocostalis cervicis",
        "{Side} longissimus thoracis",
        "{Side} longissimus cervicis",
        "{Side} longissimus capitis",
        "{Side} spinalis thoracis",
    ],
    "forearm flexors": [
        "{Side} flexor carpi radialis",
        "Humeral head of {side} flexor carpi ulnaris",
        "Ulnar head of {side} flexor carpi ulnaris",
        "{Side} palmaris longus",
        "{Side} flexor digitorum superficialis",
        "{Side} flexor digitorum profundus",
    ],
    "wrist flexors": [
        "{Side} flexor carpi radialis",
        "Humeral head of {side} flexor carpi ulnaris",
        "Ulnar head of {side} flexor carpi ulnaris",
        "{Side} palmaris longus",
    ],
    "forearm extensors": [
        "{Side} extensor carpi radialis longus",
        "{Side} extensor carpi radialis brevis",
        "{Side} extensor carpi ulnaris",
        "{Side} extensor digitorum",
    ],
    "wrist extensors": [
        "{Side} extensor carpi radialis longus",
        "{Side} extensor carpi radialis brevis",
        "{Side} extensor carpi ulnaris",
    ],
    "it band": ["{Side} tensor fasciae latae"],
    "iliotibial band": ["{Side} tensor fasciae latae"],
    "tfl": ["{Side} tensor fasciae latae"],
    "adductors": [
        "{Side} adductor longus",
        "{Side} adductor brevis",
        "{Side} adductor magnus",
        "{Side} gracilis",
        "{Side} pectineus",
    ],
    "groin": [
        "{Side} adductor longus",
        "{Side} adductor brevis",
        "{Side} adductor magnus",
        "{Side} gracilis",
        "{Side} pectineus",
    ],
    "inner thigh": [
        "{Side} adductor longus",
        "{Side} adductor brevis",
        "{Side} adductor magnus",
        "{Side} gracilis",
        "{Side} pectineus",
    ],
    "shin": ["{Side} tibialis anterior", "{Side} tibia"],
    "quadriceps": [
        "{Side} rectus femoris",
        "{Side} vastus lateralis",
        "{Side} vastus medialis",
        "{Side} vastus intermedius",
    ],
    "quads": [
        "{Side} rectus femoris",
        "{Side} vastus lateralis",
        "{Side} vastus medialis",
        "{Side} vastus intermedius",
    ],
    "hamstrings": [
        "Long head of {side} biceps femoris",
        "Short head of {side} biceps femoris",
        "{Side} semitendinosus",
        "{Side} semimembranosus",
    ],
    "glutes": [
        "{Side} gluteus maximus",
        "{Side} gluteus medius",
        "{Side} gluteus minimus",
    ],
    "gluteus maximus": ["{Side} gluteus maximus"],
    "latissimus dorsi": ["{Side} latissimus dorsi"],
    "lats": ["{Side} latissimus dorsi"],
    "trapezius": [
        "Descending part of {side} trapezius",
        "Transverse part of {side} trapezius",
        "Ascending part of {side} trapezius",
    ],
    "traps": [
        "Descending part of {side} trapezius",
        "Transverse part of {side} trapezius",
        "Ascending part of {side} trapezius",
    ],
    "abs": ["{Side} rectus abdominis"],
    "rectus abdominis": ["{Side} rectus abdominis"],
    "humerus": ["{Side} humerus"],
    "radius": ["{Side} radius"],
    "ulna": ["{Side} ulna"],
    "tibia": ["{Side} tibia"],
    "fibula": ["{Side} fibula"],
    "femur": ["{Side} femur"],
    "patella": ["{Side} patella"],
    "talus": ["{Side} talus"],
    "scapula": ["{Side} scapula"],
}

# Anatomical joint landmarks derived from the meeting ends of adjacent bones.
# Format: joint_name -> (bone_a_template, end_a, bone_b_template, end_b, half_extent_m)
JOINT_LANDMARKS: dict[str, tuple[str, str, str, str, float]] = {
    "elbow": ("{Side} humerus", "min_y", "{Side} ulna", "max_y", 0.055),
    "elbow joint": ("{Side} humerus", "min_y", "{Side} ulna", "max_y", 0.055),
    "ankle": ("{Side} tibia", "min_y", "{Side} talus", "max_y", 0.055),
    "ankle joint": ("{Side} tibia", "min_y", "{Side} talus", "max_y", 0.055),
    "knee": ("{Side} femur", "min_y", "{Side} tibia", "max_y", 0.065),
    "knee joint": ("{Side} femur", "min_y", "{Side} tibia", "max_y", 0.065),
    "shoulder": ("{Side} humerus", "max_y", "{Side} scapula", "max_y", 0.075),
    "shoulder joint": ("{Side} humerus", "max_y", "{Side} scapula", "max_y", 0.075),
    "wrist": ("{Side} radius", "min_y", "{Side} ulna", "min_y", 0.045),
    "wrist joint": ("{Side} radius", "min_y", "{Side} ulna", "min_y", 0.045),
    "hip": ("{Side} femur", "max_y", "{Side} hip bone", "min_y", 0.075),
    "hip joint": ("{Side} femur", "max_y", "{Side} hip bone", "min_y", 0.075),
}


def atlas_cache_dir() -> Path:
    override = os.environ.get("EXPLAIN_ATLAS_DIR")
    if override:
        return Path(override)
    return Path.home() / ".cache" / "explain" / "atlases"


def ensure_atlas_glb(atlas_id: str = "ecorche", download: bool = True) -> Path:
    if atlas_id != "ecorche":
        raise ValueError(f"Unknown atlas '{atlas_id}'. Available: ecorche")
    folder = atlas_cache_dir()
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / "ecorche.glb"
    if dest.is_file() and dest.stat().st_size > 1_000_000:
        return dest
    if not download:
        raise FileNotFoundError(
            f"Atlas file not found at {dest}. Run with download=True or fetch {ECORCHE_URL}."
        )
    context = ssl.create_default_context()
    context.load_verify_locations(certifi.where())
    with tempfile.TemporaryDirectory(dir=folder) as staging:
        tmp = Path(staging) / dest.name
        with urllib.request.urlopen(ECORCHE_URL, context=context, timeout=60) as src, tmp.open("wb") as out:
            shutil.copyfileobj(src, out)
        with tmp.open("rb") as model:
            magic, version, length = struct.unpack("<4sII", model.read(12))
        if magic != b"glTF" or version != 2 or length != tmp.stat().st_size:
            raise ValueError("Invalid or incomplete anatomy atlas download.")
        tmp.replace(dest)
    return dest


def _read_accessor(gltf: dict[str, Any], bin_data: memoryview, idx: int) -> np.ndarray:
    acc = gltf["accessors"][idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    dtype = COMP_DTYPES[acc["componentType"]]
    ncomp = TYPE_COUNTS[acc["type"]]
    count = acc["count"]
    offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", 0)
    elem_size = np.dtype(dtype).itemsize * ncomp
    if stride and stride != elem_size:
        raw = np.frombuffer(bin_data, dtype=np.uint8, count=count * stride, offset=offset).reshape(count, stride)
        arr = np.frombuffer(np.ascontiguousarray(raw[:, :elem_size]), dtype=dtype).reshape(count, ncomp)
    else:
        arr = np.frombuffer(bin_data, dtype=dtype, count=count * ncomp, offset=offset)
        if ncomp > 1:
            arr = arr.reshape(count, ncomp)
    if acc.get("normalized"):
        if dtype == np.uint8:
            arr = arr.astype(np.float32) / 255.0
        elif dtype == np.uint16:
            arr = arr.astype(np.float32) / 65535.0
        elif dtype == np.int8:
            arr = np.maximum(arr.astype(np.float32) / 127.0, -1.0)
        elif dtype == np.int16:
            arr = np.maximum(arr.astype(np.float32) / 32767.0, -1.0)
    return arr


def _surface_anchors(pos: np.ndarray) -> dict[str, list[float]]:
    """Compute representative surface points along +/-X, +/-Z, and centroid for crisp callouts."""
    centroid = pos.mean(axis=0)
    mid_y = float(centroid[1])
    y_span = max(float(pos[:, 1].max() - pos[:, 1].min()), 1e-4)
    band = pos[np.abs(pos[:, 1] - mid_y) <= y_span * 0.25]
    sample = band if len(band) >= 8 else pos
    front = sample[int(np.argmax(sample[:, 2]))]
    back = sample[int(np.argmin(sample[:, 2]))]
    left = sample[int(np.argmax(sample[:, 0]))]
    right = sample[int(np.argmin(sample[:, 0]))]
    return {
        "center": [round(float(v), 5) for v in centroid],
        "anterior": [round(float(v), 5) for v in front],
        "posterior": [round(float(v), 5) for v in back],
        "left": [round(float(v), 5) for v in left],
        "right": [round(float(v), 5) for v in right],
    }


@dataclass
class MeshEntry:
    node_index: int
    name: str
    layer: str
    side: str
    fma: str
    tissue: str
    group: str
    bbox_min: np.ndarray
    bbox_max: np.ndarray
    centroid: np.ndarray
    anchors: dict[str, np.ndarray]

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_index": self.node_index,
            "name": self.name,
            "layer": self.layer,
            "side": self.side,
            "fma": self.fma,
            "tissue": self.tissue,
            "group": self.group,
            "bbox_min": [round(float(v), 5) for v in self.bbox_min],
            "bbox_max": [round(float(v), 5) for v in self.bbox_max],
            "centroid": [round(float(v), 5) for v in self.centroid],
            "anchors": {k: [round(float(v), 5) for v in arr] for k, arr in self.anchors.items()},
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "MeshEntry":
        return cls(
            node_index=int(raw["node_index"]),
            name=str(raw["name"]),
            layer=str(raw.get("layer") or ""),
            side=str(raw.get("side") or "midline"),
            fma=str(raw.get("fma") or ""),
            tissue=str(raw.get("tissue") or ""),
            group=str(raw.get("group") or ""),
            bbox_min=np.array(raw["bbox_min"], dtype=np.float32),
            bbox_max=np.array(raw["bbox_max"], dtype=np.float32),
            centroid=np.array(raw["centroid"], dtype=np.float32),
            anchors={k: np.array(v, dtype=np.float32) for k, v in raw["anchors"].items()},
        )


@dataclass
class ResolvedTarget:
    query: str
    canonical_names: list[str]
    node_indices: list[int]
    bbox_min: np.ndarray
    bbox_max: np.ndarray
    centroid: np.ndarray
    anchors: dict[str, np.ndarray]
    is_landmark: bool = False


class Atlas:
    """Semantic query layer over the 634-structure 3D anatomical body."""

    def __init__(self, entries: list[MeshEntry], atlas_id: str = "ecorche", glb_path: Path | None = None):
        self.atlas_id = atlas_id
        self.glb_path = glb_path
        self.entries = entries
        self.by_name: dict[str, MeshEntry] = {entry.name.lower(): entry for entry in entries}
        self.by_index: dict[int, MeshEntry] = {entry.node_index: entry for entry in entries}
        self.max_node_index = max((e.node_index for e in entries), default=0)
        if entries:
            self.body_min = np.min([e.bbox_min for e in entries], axis=0)
            self.body_max = np.max([e.bbox_max for e in entries], axis=0)
        else:
            self.body_min = np.array([-0.4, 0.0, -0.15], dtype=np.float32)
            self.body_max = np.array([0.4, 1.75, 0.15], dtype=np.float32)
        self.body_centroid = (self.body_min + self.body_max) * 0.5

    def _side_prefix_from_query(self, query: str, default_side: str) -> tuple[str, str]:
        cleaned = re.sub(r"\s+", " ", query.strip().lower())
        side = default_side.lower()
        if cleaned.startswith("left "):
            return "left", cleaned[5:].strip()
        if cleaned.startswith("right "):
            return "right", cleaned[6:].strip()
        if cleaned.startswith("both "):
            return "both", cleaned[5:].strip()
        return side, cleaned

    def _expand_templates(self, templates: list[str], side: str) -> list[str]:
        sides = ["left", "right"] if side == "both" else [side]
        names: list[str] = []
        for s in sides:
            for tmpl in templates:
                names.append(tmpl.format(Side=s.capitalize(), side=s))
        return names

    def _resolve_joint(self, base: str, side: str) -> ResolvedTarget | None:
        if base not in JOINT_LANDMARKS:
            return None
        bone_a_t, end_a, bone_b_t, end_b, half = JOINT_LANDMARKS[base]
        sides = ["left", "right"] if side == "both" else [side]
        points = []
        node_ids = []
        names = []
        for s in sides:
            na = bone_a_t.format(Side=s.capitalize(), side=s)
            nb = bone_b_t.format(Side=s.capitalize(), side=s)
            ea = self.by_name.get(na.lower())
            eb = self.by_name.get(nb.lower())
            if ea is None and eb is None:
                continue
            pts_here = []
            for entry, end_mode in ((ea, end_a), (eb, end_b)):
                if entry is None:
                    continue
                node_ids.append(entry.node_index)
                names.append(entry.name)
                p = entry.centroid.copy()
                p[1] = entry.bbox_min[1] if end_mode == "min_y" else entry.bbox_max[1]
                pts_here.append(p)
            if pts_here:
                points.append(np.mean(pts_here, axis=0))
        if not points:
            return None
        center = np.mean(points, axis=0).astype(np.float32)
        ext = np.array([half, half, half], dtype=np.float32)
        bmin = np.min([p - ext for p in points], axis=0).astype(np.float32)
        bmax = np.max([p + ext for p in points], axis=0).astype(np.float32)
        return ResolvedTarget(
            query=base,
            canonical_names=names,
            node_indices=[],  # landmarks are framing/anchor targets, not full-bone highlights
            bbox_min=bmin,
            bbox_max=bmax,
            centroid=center,
            anchors={
                "center": center,
                "anterior": center + np.array([0.0, 0.0, half * 0.6], dtype=np.float32),
                "posterior": center + np.array([0.0, 0.0, -half * 0.6], dtype=np.float32),
                "left": center + np.array([half * 0.6, 0.0, 0.0], dtype=np.float32),
                "right": center + np.array([-half * 0.6, 0.0, 0.0], dtype=np.float32),
            },
            is_landmark=True,
        )

    def _combine_entries(self, query: str, matched: list[MeshEntry]) -> ResolvedTarget:
        bmin = np.min([e.bbox_min for e in matched], axis=0).astype(np.float32)
        bmax = np.max([e.bbox_max for e in matched], axis=0).astype(np.float32)
        centroid = np.mean([e.centroid for e in matched], axis=0).astype(np.float32)
        anchors = {
            "center": centroid,
            "anterior": matched[int(np.argmax([e.anchors["anterior"][2] for e in matched]))].anchors["anterior"],
            "posterior": matched[int(np.argmin([e.anchors["posterior"][2] for e in matched]))].anchors["posterior"],
            "left": matched[int(np.argmax([e.anchors["left"][0] for e in matched]))].anchors["left"],
            "right": matched[int(np.argmin([e.anchors["right"][0] for e in matched]))].anchors["right"],
        }
        return ResolvedTarget(
            query=query,
            canonical_names=[e.name for e in matched],
            node_indices=[e.node_index for e in matched],
            bbox_min=bmin,
            bbox_max=bmax,
            centroid=centroid,
            anchors=anchors,
            is_landmark=False,
        )

    def resolve(self, query: str, default_side: str = "right") -> ResolvedTarget:
        q = query.strip()
        ql = re.sub(r"\s+", " ", q.lower())
        if ql in ("full_body", "full body", "body", "whole body"):
            return ResolvedTarget(
                query=q,
                canonical_names=["full_body"],
                node_indices=[],
                bbox_min=self.body_min.copy(),
                bbox_max=self.body_max.copy(),
                centroid=self.body_centroid.copy(),
                anchors={
                    "center": self.body_centroid.copy(),
                    "anterior": np.array([0.0, self.body_centroid[1], self.body_max[2]], dtype=np.float32),
                    "posterior": np.array([0.0, self.body_centroid[1], self.body_min[2]], dtype=np.float32),
                    "left": np.array([self.body_max[0], self.body_centroid[1], 0.0], dtype=np.float32),
                    "right": np.array([self.body_min[0], self.body_centroid[1], 0.0], dtype=np.float32),
                },
                is_landmark=True,
            )

        # 1. Exact canonical mesh name match
        if ql in self.by_name:
            return self._combine_entries(q, [self.by_name[ql]])

        side, base = self._side_prefix_from_query(q, default_side)

        # 2. Joint landmark match (e.g., "elbow", "ankle", "right elbow")
        joint = self._resolve_joint(base, side)
        if joint is not None:
            joint.query = q
            return joint

        # 3. Curated anatomical alias match
        if base in SIDE_ALIASES:
            wanted = self._expand_templates(SIDE_ALIASES[base], side)
            matched = [self.by_name[name.lower()] for name in wanted if name.lower() in self.by_name]
            if matched:
                return self._combine_entries(q, matched)

        # 4. Token / substring search filtered by side
        tokens = [tok for tok in re.findall(r"[a-z0-9]+", base) if tok]
        if tokens:
            candidates = [
                e for e in self.entries
                if all(tok in e.name.lower() for tok in tokens)
            ]
            if side in ("left", "right"):
                side_hits = [e for e in candidates if e.side == side or e.side == "midline"]
                candidates = side_hits
            if candidates:
                return self._combine_entries(q, candidates)

        raise ValueError(f"Unknown anatomical structure '{query}'. Call bio_search_anatomy to list valid structures.")

    def search(self, query: str = "", layer: str | None = None, side: str | None = None, limit: int = 25) -> dict[str, Any]:
        ql = query.strip().lower()
        alias_hits = []
        if ql:
            for key in sorted(set(SIDE_ALIASES) | set(JOINT_LANDMARKS) | {"full_body"}):
                if ql in key:
                    try:
                        resolved = self.resolve(key, default_side=side or "right")
                        alias_hits.append({
                            "alias": key,
                            "canonical_names": resolved.canonical_names,
                            "is_landmark": resolved.is_landmark,
                        })
                    except ValueError:
                        continue
        tokens = [t for t in re.findall(r"[a-z0-9]+", ql) if t]
        matches = []
        for entry in self.entries:
            if layer and entry.layer != layer:
                continue
            if side and side != "both" and entry.side != side and entry.side != "midline":
                continue
            if tokens and not all(tok in entry.name.lower() for tok in tokens):
                continue
            matches.append({
                "name": entry.name,
                "layer": entry.layer,
                "side": entry.side,
                "fma": entry.fma,
                "tissue": entry.tissue,
                "centroid": [round(float(v), 4) for v in entry.centroid],
            })
        return {
            "atlas": self.atlas_id,
            "attribution": ECORCHE_ATTRIBUTION,
            "aliases": alias_hits[:12],
            "total_matches": len(matches),
            "structures": matches[:limit],
        }


def load_glb_geometry(glb_path: Path) -> tuple[np.ndarray, np.ndarray, list[MeshEntry]]:
    """Parse ecorche.glb into a single interleaved vertex buffer + index buffer + MeshEntries.

    Vertex layout (10 floats = 40 bytes):
      pos.xyz (3f), norm.xyz (3f), col.rgb (3f), node_id (1f)
    """
    data = glb_path.read_bytes()
    chunk0_len, _ = struct.unpack_from("<II", data, 12)
    gltf = json.loads(data[20 : 20 + chunk0_len].decode("utf-8"))
    bin_data = memoryview(data)[20 + chunk0_len + 8 :]

    all_v: list[np.ndarray] = []
    all_i: list[np.ndarray] = []
    entries: list[MeshEntry] = []
    v_base = 0

    for ni, node in enumerate(gltf.get("nodes", [])):
        if "mesh" not in node:
            continue
        extras = node.get("extras") or {}
        name = extras.get("name") or node.get("name") or f"mesh_{ni}"
        mesh = gltf["meshes"][node["mesh"]]
        mesh_positions: list[np.ndarray] = []
        for prim in mesh["primitives"]:
            attrs = prim["attributes"]
            pos = _read_accessor(gltf, bin_data, attrs["POSITION"]).astype(np.float32) * ROOT_SCALE
            norm = _read_accessor(gltf, bin_data, attrs["NORMAL"]).astype(np.float32)
            if "COLOR_0" in attrs:
                col = _read_accessor(gltf, bin_data, attrs["COLOR_0"]).astype(np.float32)[:, :3]
            else:
                col = np.full((len(pos), 3), 0.75, dtype=np.float32)
            mid = np.full((len(pos), 1), float(ni), dtype=np.float32)
            all_v.append(np.hstack([pos, norm, col, mid]))
            idx = _read_accessor(gltf, bin_data, prim["indices"]).astype(np.uint32) + v_base
            all_i.append(idx)
            v_base += len(pos)
            mesh_positions.append(pos)
        combined_pos = np.vstack(mesh_positions)
        anchors_raw = _surface_anchors(combined_pos)
        entries.append(
            MeshEntry(
                node_index=ni,
                name=name,
                layer=str(extras.get("layer") or ""),
                side=str(extras.get("side") or "midline"),
                fma=str(extras.get("fma") or ""),
                tissue=str(extras.get("tissue") or ""),
                group=str(extras.get("group") or ""),
                bbox_min=combined_pos.min(axis=0).astype(np.float32),
                bbox_max=combined_pos.max(axis=0).astype(np.float32),
                centroid=combined_pos.mean(axis=0).astype(np.float32),
                anchors={k: np.array(v, dtype=np.float32) for k, v in anchors_raw.items()},
            )
        )

    verts = np.ascontiguousarray(np.vstack(all_v), dtype=np.float32)
    indices = np.ascontiguousarray(np.concatenate(all_i), dtype=np.uint32)
    return verts, indices, entries


def load_atlas_index(atlas_id: str = "ecorche", download: bool = True) -> Atlas:
    """Load semantic atlas metadata quickly via sidecar index JSON (built once from GLB)."""
    glb = ensure_atlas_glb(atlas_id, download=download)
    index_path = glb.with_suffix(".index.json")
    glb_sig = f"{glb.stat().st_size}:{int(glb.stat().st_mtime)}"
    if index_path.is_file():
        payload = json.loads(index_path.read_text(encoding="utf-8"))
        if payload.get("sig") == glb_sig and payload.get("entries"):
            entries = [MeshEntry.from_dict(item) for item in payload["entries"]]
            return Atlas(entries, atlas_id=atlas_id, glb_path=glb)
    _, _, entries = load_glb_geometry(glb)
    with tempfile.TemporaryDirectory(dir=glb.parent) as staging:
        staged_index = Path(staging) / index_path.name
        staged_index.write_text(
            json.dumps(
                {
                    "atlas": atlas_id,
                    "sig": glb_sig,
                    "attribution": ECORCHE_ATTRIBUTION,
                    "entries": [e.to_dict() for e in entries],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        staged_index.replace(index_path)
    return Atlas(entries, atlas_id=atlas_id, glb_path=glb)


def atlas_file_hash(glb_path: Path) -> str:
    return hashlib.sha256(glb_path.read_bytes()).hexdigest()[:16]
