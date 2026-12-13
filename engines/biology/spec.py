"""Declarative scene specification, timeline compilation, and high-level steering.

The AI controls anatomy videos by declaring shots in terms of anatomical targets,
named views, and framing constraints (focus + keep_in_view), then steering them
with targeted edits ('slow down the zoom', 'show it from the side', 'keep the
elbow in view') without rewriting raw rendering code.
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from typing import Any

from engines.biology.atlas import Atlas, ResolvedTarget
from engines.biology.camera import (
    CameraPose,
    frame_boxes,
    interpolate_pose,
    resolve_view_angles,
    smoothstep5,
)

# The body is shared. A system selects solid context independently of focus.
SYSTEM_LAYERS = {
    "selective": (),
    "muscular": ("deep muscles", "superficial muscles"),
    "skeletal": ("skeleton",),
    "combined": ("skeleton", "deep muscles", "superficial muscles"),
}

DEFAULT_COLOR_BIND: dict[str, str] = {
    "primary": "#FFB84D",
    "secondary": "#FF6B5B",
    "tertiary": "#58C4DD",
    "bone": "#F0E9DC",
    "accent": "#7AE582",
}

HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def parse_hex_rgb(color: str, color_bind: dict[str, str]) -> tuple[float, float, float]:
    resolved = color_bind.get(color, color)
    if not isinstance(resolved, str) or not HEX_COLOR.fullmatch(resolved):
        resolved = DEFAULT_COLOR_BIND["primary"]
    r = int(resolved[1:3], 16) / 255.0
    g = int(resolved[3:5], 16) / 255.0
    b = int(resolved[5:7], 16) / 255.0
    return (r, g, b)


def resolve_hex(color: str, color_bind: dict[str, str]) -> str:
    resolved = color_bind.get(color, color)
    if isinstance(resolved, str) and HEX_COLOR.fullmatch(resolved):
        return resolved
    return DEFAULT_COLOR_BIND["primary"]


def validate_spec(raw: dict[str, Any], atlas: Atlas | None = None) -> dict[str, Any]:
    """Validate and normalize a biology body scene specification."""
    if not isinstance(raw, dict):
        raise ValueError("Scene spec must be a JSON object.")
    spec = copy.deepcopy(raw)
    spec.setdefault("atlas", "ecorche")
    spec.setdefault("title", "Anatomical Walkthrough")
    side = str(spec.get("side", "right")).lower()
    if side not in ("right", "left", "both"):
        raise ValueError("side must be 'right', 'left', or 'both'.")
    spec["side"] = side

    color_bind = {**DEFAULT_COLOR_BIND, **(spec.get("color_bind") or {})}
    for key, val in color_bind.items():
        if not isinstance(val, str) or not HEX_COLOR.fullmatch(val):
            raise ValueError(f"color_bind.{key} must be #rrggbb.")
    spec["color_bind"] = color_bind
    spec.setdefault("voice", "af_heart")
    spec.setdefault("tts", "auto")
    style = spec.setdefault("style", "particles")
    if style not in ("particles", "studio", "classic"):
        raise ValueError("style must be particles, studio or classic.")
    spec.setdefault("show_captions", style == "classic")
    spec.setdefault("show_orientation", style == "classic")
    spec.setdefault("show_title", style == "classic")
    system = spec.setdefault("system", "selective" if style != "classic" else "combined")
    if system not in SYSTEM_LAYERS:
        raise ValueError(f"Unknown system {system}. Choose from {list(SYSTEM_LAYERS)}.")

    shots = spec.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("Scene spec must include a non-empty 'shots' list.")

    seen_ids: set[str] = set()
    cleaned_shots: list[dict[str, Any]] = []
    for idx, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError(f"Shot {idx} must be an object.")
        sid = str(shot.get("id") or f"shot_{idx + 1}").strip()
        if sid in seen_ids:
            raise ValueError(f"Duplicate shot id '{sid}'.")
        seen_ids.add(sid)

        duration_s = float(shot.get("duration_s", 5.0))
        if duration_s <= 0.2:
            raise ValueError(f"Shot '{sid}' duration_s must be > 0.2.")
        transition_s = float(shot.get("transition_s", 0.0 if idx == 0 and not spec.get("start_camera") else 1.8))
        transition_s = max(0.0, min(transition_s, duration_s * 0.92))

        cam = dict(shot.get("camera") or {})
        focus = cam.get("focus") or ["full_body"]
        if isinstance(focus, str):
            focus = [focus]
        keep = cam.get("keep_in_view") or []
        if isinstance(keep, str):
            keep = [keep]
        cam["focus"] = [str(item) for item in focus]
        cam["keep_in_view"] = [str(item) for item in keep]
        cam.setdefault("view", "anterior")
        cam.setdefault("padding", 1.18 if cam["focus"] == ["full_body"] else 1.42)
        cam.setdefault("distance_scale", 1.0)

        shot_system = shot.get("system", system)
        if shot_system not in SYSTEM_LAYERS:
            raise ValueError(f"Unknown system {shot_system}.")
        reveal = shot.get("reveal", [])
        if isinstance(reveal, str):
            reveal = [reveal]
        if not isinstance(reveal, list) or not all(isinstance(name, str) for name in reveal):
            raise ValueError("reveal needs anatomical names.")
        highlights = []
        for hl in shot.get("highlights") or []:
            if isinstance(hl, str):
                hl = {"targets": [hl]}
            targets = hl.get("targets") or ([hl["target"]] if hl.get("target") else [])
            if isinstance(targets, str):
                targets = [targets]
            highlights.append({
                "targets": [str(t) for t in targets],
                "color": str(hl.get("color", "primary")),
                "intensity": float(hl.get("intensity", 1.0)),
                "pulse": bool(hl.get("pulse", False)),
            })

        labels = []
        for lbl in shot.get("labels") or []:
            if isinstance(lbl, str):
                lbl = {"target": lbl, "text": lbl.title()}
            labels.append({
                "target": str(lbl["target"]),
                "text": str(lbl.get("text") or lbl["target"]),
                "color": str(lbl.get("color", "primary")),
                "side": lbl.get("side"),  # optional "left" | "right"
            })

        arrows = []
        for arr in shot.get("arrows") or []:
            arrows.append({
                "from_target": str(arr["from_target"]),
                "to_target": str(arr["to_target"]),
                "color": str(arr.get("color", "primary")),
                "label": str(arr.get("label") or ""),
            })

        layer_opacity = {}
        for k, v in (shot.get("layer_opacity") or {}).items():
            if k not in SYSTEM_LAYERS["combined"]:
                raise ValueError(f"Unknown layer {k}.")
            layer_opacity[str(k)] = max(0.0, min(1.0, float(v)))

        if atlas is not None:
            for name in reveal + [t for hl in highlights for t in hl["targets"]]:
                if atlas.resolve(name, default_side=side).is_landmark:
                    raise ValueError(f"{name} is a framing landmark. Reveal a mesh instead.")
            for name in cam["focus"] + cam["keep_in_view"]:
                atlas.resolve(name, default_side=side)
            for lbl in labels:
                atlas.resolve(lbl["target"], default_side=side)
            for arr in arrows:
                atlas.resolve(arr["from_target"], default_side=side)
                atlas.resolve(arr["to_target"], default_side=side)

        cleaned_shots.append({
            "id": sid,
            "duration_s": duration_s,
            "transition_s": transition_s,
            "narration": str(shot.get("narration") or "").strip(),
            "camera": cam,
            "highlights": highlights,
            "dim_others": max(0.0, min(0.95, float(shot.get("dim_others", 0.35)))),
            "system": shot_system,
            "reveal": reveal,
            "layer_opacity": layer_opacity,
            "labels": labels,
            "arrows": arrows,
        })

    spec["shots"] = cleaned_shots
    return spec


def steer_spec(spec: dict[str, Any], changes: dict[str, Any] | list[dict[str, Any]], atlas: Atlas | None = None) -> tuple[dict[str, Any], list[str]]:
    """Apply high-level interactive steering edits to a scene spec.

    Supports prompts such as:
      - 'Slow down the zoom' -> {'shot_id': 'zoom_ankle', 'transition_scale': 1.8}
      - 'Show it from the side' -> {'shot_id': 'zoom_biceps', 'view': 'lateral'}
      - 'Keep the elbow in view' -> {'shot_id': 'zoom_biceps', 'keep_in_view_add': ['elbow']}
    """
    updated = copy.deepcopy(spec)
    change_list = changes if isinstance(changes, list) else [changes]
    notes: list[str] = []
    shots = updated["shots"]

    for item in change_list:
        if not isinstance(item, dict):
            raise ValueError("Each steering change must be an object.")
        if "side" in item and item["side"] in ("left", "right", "both"):
            updated["side"] = item["side"]
            notes.append(f"Switched body side to {item['side']}.")

        target_id = item.get("shot_id")
        if target_id in (None, "all", "*"):
            # If user didn't name a shot, apply camera framing changes to all non-full-body focus shots
            # (or all shots if none are zoomed).
            if target_id is None and any(k in item for k in ("view", "azimuth_deg", "keep_in_view_add", "keep_in_view", "padding", "distance_scale")):
                zoomed = [s for s in shots if s.get("camera", {}).get("focus") != ["full_body"]]
                selected = zoomed if zoomed else list(shots)
            elif target_id is None and any(k in item for k in ("transition_s", "transition_scale")):
                moving = [s for s in shots if float(s.get("transition_s", 0)) > 0]
                selected = moving if moving else list(shots)
            else:
                selected = list(shots)
        else:
            selected = [s for s in shots if s["id"] == target_id]
            if not selected:
                raise ValueError(f"Unknown shot_id '{target_id}'. Available: {[s['id'] for s in shots]}")

        for shot in selected:
            cam = shot.setdefault("camera", {})
            sid = shot["id"]
            if "view" in item:
                cam["view"] = str(item["view"])
                cam.pop("azimuth_deg", None)
                notes.append(f"Shot '{sid}': camera view -> {cam['view']}.")
            if "azimuth_deg" in item:
                cam["azimuth_deg"] = float(item["azimuth_deg"])
                notes.append(f"Shot '{sid}': azimuth -> {cam['azimuth_deg']} deg.")
            if "azimuth_delta_deg" in item:
                base_az, _ = resolve_view_angles(cam.get("view"), updated.get("side", "right"), cam.get("azimuth_deg"), cam.get("elevation_deg"))
                cam["azimuth_deg"] = base_az + float(item["azimuth_delta_deg"])
                notes.append(f"Shot '{sid}': azimuth shifted by {item['azimuth_delta_deg']} deg -> {cam['azimuth_deg']:.1f} deg.")
            if "elevation_deg" in item:
                cam["elevation_deg"] = float(item["elevation_deg"])
                notes.append(f"Shot '{sid}': elevation -> {cam['elevation_deg']} deg.")
            if "turn_direction" in item:
                cam["turn_direction"] = item["turn_direction"]
            if "focus" in item:
                focus = item["focus"]
                cam["focus"] = [focus] if isinstance(focus, str) else list(focus)
                notes.append(f"Shot '{sid}': focus -> {cam['focus']}.")
            if "keep_in_view" in item:
                keep = item["keep_in_view"]
                cam["keep_in_view"] = [keep] if isinstance(keep, str) else list(keep)
                notes.append(f"Shot '{sid}': keep_in_view -> {cam['keep_in_view']}.")
            if "keep_in_view_add" in item:
                add = item["keep_in_view_add"]
                add_list = [add] if isinstance(add, str) else list(add)
                current = list(cam.get("keep_in_view") or [])
                for name in add_list:
                    if name not in current:
                        current.append(name)
                cam["keep_in_view"] = current
                notes.append(f"Shot '{sid}': keep_in_view added {add_list} -> {current}.")
            if "keep_in_view_remove" in item:
                rem = item["keep_in_view_remove"]
                rem_set = {rem} if isinstance(rem, str) else set(rem)
                cam["keep_in_view"] = [n for n in (cam.get("keep_in_view") or []) if n not in rem_set]
                notes.append(f"Shot '{sid}': keep_in_view removed {sorted(rem_set)}.")
            if "padding" in item:
                cam["padding"] = float(item["padding"])
                notes.append(f"Shot '{sid}': padding -> {cam['padding']}.")
            if "distance_scale" in item:
                cam["distance_scale"] = float(item["distance_scale"])
                notes.append(f"Shot '{sid}': distance_scale -> {cam['distance_scale']}.")
            if "duration_s" in item:
                shot["duration_s"] = float(item["duration_s"])
                notes.append(f"Shot '{sid}': duration_s -> {shot['duration_s']:.2f}s.")
            if "transition_s" in item:
                shot["transition_s"] = float(item["transition_s"])
                if shot["duration_s"] < shot["transition_s"] + 1.0:
                    shot["duration_s"] = shot["transition_s"] + 1.5
                notes.append(f"Shot '{sid}': transition_s -> {shot['transition_s']:.2f}s.")
            if "transition_scale" in item:
                scale = float(item["transition_scale"])
                base_tr = float(shot.get("transition_s") or 1.5)
                new_tr = max(0.3, base_tr * scale)
                shot["transition_s"] = round(new_tr, 2)
                if shot["duration_s"] < new_tr + 1.2:
                    shot["duration_s"] = round(new_tr + 1.8, 2)
                notes.append(f"Shot '{sid}': transition scaled x{scale:.2f} -> {shot['transition_s']:.2f}s.")
            if "dim_others" in item:
                shot["dim_others"] = float(item["dim_others"])
            if "system" in item:
                shot["system"] = item["system"]
                shot["layer_opacity"] = {}
            if "reveal" in item:
                shot["reveal"] = item["reveal"]
            if "layer_opacity" in item:
                shot.setdefault("layer_opacity", {}).update(item["layer_opacity"])
            if "highlights" in item:
                shot["highlights"] = item["highlights"]
            if "labels" in item:
                shot["labels"] = item["labels"]
            if "arrows" in item:
                shot["arrows"] = item["arrows"]
            if "narration" in item:
                shot["narration"] = str(item["narration"])

    validated = validate_spec(updated, atlas=atlas)
    return validated, notes


@dataclass
class CompiledShot:
    id: str
    start_s: float
    end_s: float
    transition_s: float
    narration: str
    from_pose: CameraPose
    to_pose: CameraPose
    turn_direction: str | None
    framing_targets: list[ResolvedTarget]
    highlights: list[dict[str, Any]]
    dim_others: float
    layer_opacity: dict[str, float]
    labels: list[dict[str, Any]]
    arrows: list[dict[str, Any]]


@dataclass
class CompiledTimeline:
    spec: dict[str, Any]
    shots: list[CompiledShot]
    duration_s: float
    start_camera: CameraPose
    end_camera: CameraPose

    def shot_at(self, t: float) -> tuple[int, CompiledShot, float]:
        t_clamped = max(0.0, min(self.duration_s, float(t)))
        for idx, shot in enumerate(self.shots):
            if t_clamped < shot.end_s or idx == len(self.shots) - 1:
                return idx, shot, max(0.0, t_clamped - shot.start_s)
        last = self.shots[-1]
        return len(self.shots) - 1, last, max(0.0, last.end_s - last.start_s)

    def pose_at(self, t: float) -> tuple[int, CompiledShot, float, CameraPose, float]:
        idx, shot, local_t = self.shot_at(t)
        if shot.transition_s > 1e-4:
            tr_u = min(1.0, local_t / shot.transition_s)
        else:
            tr_u = 1.0
        pose = interpolate_pose(shot.from_pose, shot.to_pose, tr_u, turn_direction=shot.turn_direction)
        return idx, shot, local_t, pose, smoothstep5(tr_u)


def compile_timeline(
    spec: dict[str, Any],
    atlas: Atlas,
    measured_durations: list[float] | None = None,
    aspect: float = 16.0 / 9.0,
) -> CompiledTimeline:
    """Resolve every shot into exact 3D camera poses, meshes, and continuous timing."""
    side = spec["side"]
    color_bind = spec["color_bind"]
    compiled: list[CompiledShot] = []

    def resolve_position(name):
        target = atlas.resolve(name, default_side=side)
        if spec.get("style") == "studio":
            from engines.biology.stance import posed_target
            return posed_target(target)
        return target

    explicit_start = CameraPose.from_dict(spec["start_camera"]) if spec.get("start_camera") else None
    cursor_s = 0.0
    prev_pose: CameraPose | None = explicit_start

    for idx, shot in enumerate(spec["shots"]):
        cam = shot["camera"]
        az, el = resolve_view_angles(
            view=cam.get("view"),
            side=side,
            azimuth_deg=cam.get("azimuth_deg"),
            elevation_deg=cam.get("elevation_deg"),
        )
        all_target_names = list(cam["focus"]) + list(cam.get("keep_in_view") or [])
        resolved_targets = [resolve_position(name) for name in all_target_names]
        boxes = [(rt.bbox_min, rt.bbox_max) for rt in resolved_targets]
        to_pose = frame_boxes(
            boxes,
            azimuth_deg=az,
            elevation_deg=el,
            aspect=aspect,
            padding=float(cam.get("padding", 1.4)),
            distance_scale=float(cam.get("distance_scale", 1.0)),
            subtitle_margin=0.14 if spec.get("show_captions", True) else 0.04,
        )
        from_pose = prev_pose if prev_pose is not None else to_pose
        dur = float(measured_durations[idx]) if measured_durations and idx < len(measured_durations) else float(shot["duration_s"])
        tr = min(float(shot["transition_s"]), dur * 0.92)
        if prev_pose is None:
            tr = 0.0

        layers = SYSTEM_LAYERS[shot.get("system", "combined")]
        opacity = {name: float(name in layers) for name in SYSTEM_LAYERS["combined"]}
        opacity.update(shot["layer_opacity"])
        compiled_hl = []
        for name in shot.get("reveal", []):
            target = atlas.resolve(name, default_side=side)
            for node in target.node_indices:
                entry = atlas.by_index[node]
                color = "#EBE4D5" if entry.layer == "skeleton" else "#D48C7C"
                if spec.get("style") == "studio" and entry.layer == "skeleton":
                    color = "#CED1CF"
                if "tendon" in entry.name.lower():
                    color = "#EDDBC1" if spec.get("style") == "studio" else "#F2D3A2"
                compiled_hl.append({
                    "node_indices": [node], "rgb": parse_hex_rgb(color, {}),
                    "hex": color, "intensity": 0.84, "pulse": False,
                })
        for hl in shot["highlights"]:
            node_ids: list[int] = []
            for tname in hl["targets"]:
                rt = atlas.resolve(tname, default_side=side)
                node_ids.extend(rt.node_indices)
            compiled_hl.append({
                "node_indices": sorted(set(node_ids)),
                "rgb": parse_hex_rgb(hl["color"], color_bind),
                "hex": resolve_hex(hl["color"], color_bind),
                "intensity": float(hl["intensity"]),
                "pulse": bool(hl["pulse"]),
            })

        compiled_labels = []
        for lbl in shot["labels"]:
            rt = resolve_position(lbl["target"])
            compiled_labels.append({
                "target": lbl["target"],
                "text": lbl["text"],
                "hex": resolve_hex(lbl["color"], color_bind),
                "resolved": rt,
                "side": lbl.get("side"),
            })

        compiled_arrows = []
        for arr in shot["arrows"]:
            rt_from = resolve_position(arr["from_target"])
            rt_to = resolve_position(arr["to_target"])
            compiled_arrows.append({
                "from_resolved": rt_from,
                "to_resolved": rt_to,
                "hex": resolve_hex(arr["color"], color_bind),
                "label": arr["label"],
            })

        compiled.append(
            CompiledShot(
                id=shot["id"],
                start_s=cursor_s,
                end_s=cursor_s + dur,
                transition_s=tr,
                narration=shot["narration"],
                from_pose=from_pose,
                to_pose=to_pose,
                turn_direction=cam.get("turn_direction"),
                framing_targets=resolved_targets,
                highlights=compiled_hl,
                dim_others=float(shot["dim_others"]),
                layer_opacity=opacity,
                labels=compiled_labels,
                arrows=compiled_arrows,
            )
        )
        cursor_s += dur
        prev_pose = to_pose

    start_cam = explicit_start or compiled[0].to_pose
    end_cam = compiled[-1].to_pose
    return CompiledTimeline(
        spec=spec,
        shots=compiled,
        duration_s=cursor_s,
        start_camera=start_cam,
        end_camera=end_cam,
    )
