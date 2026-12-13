"""Crisp 2D vector HUD overlays projected from exact 3D anatomical anchors.

Draws non-overlapping callout pills with leader lines, animated anatomical force
arrows, orientation badge, title pill, and clean bottom narration captions.
"""

from __future__ import annotations

import math
import textwrap
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engines.biology.atlas import ResolvedTarget
from engines.biology.camera import CameraPose, describe_view, project_point

FONT_CANDIDATES_REGULAR = [
    "/usr/share/fonts/truetype/macos/PublicSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]
FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/macos/PublicSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]

_FONT_CACHE: dict[tuple[bool, int], ImageFont.FreeTypeFont | ImageFont.ImageFont] = {}


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    key = (bold, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    candidates = FONT_CANDIDATES_BOLD if bold else FONT_CANDIDATES_REGULAR
    for path in candidates:
        if Path(path).is_file():
            font = ImageFont.truetype(path, size=size)
            _FONT_CACHE[key] = font
            return font
    font = ImageFont.load_default()
    _FONT_CACHE[key] = font
    return font


def _hex_rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def _best_surface_anchor(target: ResolvedTarget, pose: CameraPose) -> np.ndarray:
    """Pick the surface anchor facing closest to the camera so leader dots sit visibly on the surface."""
    eye = pose.eye()
    best_pt = target.centroid
    best_dist = float("inf")
    for key in ("anterior", "posterior", "left", "right", "center"):
        pt = target.anchors.get(key)
        if pt is None:
            continue
        d = float(np.linalg.norm(eye - pt))
        if d < best_dist:
            best_dist = d
            best_pt = pt
    return best_pt


def _relax_vertical(items: list[dict[str, Any]], min_y: float, max_y: float, gap: float = 46.0) -> None:
    """Separate callout pills vertically so labels never overlap."""
    if not items:
        return
    items.sort(key=lambda it: it["pill_y"])
    for i in range(len(items)):
        items[i]["pill_y"] = max(min_y, min(max_y, items[i]["pill_y"]))
    for _ in range(8):
        for i in range(1, len(items)):
            dy = items[i]["pill_y"] - items[i - 1]["pill_y"]
            if dy < gap:
                push = (gap - dy) * 0.5
                items[i - 1]["pill_y"] -= push
                items[i]["pill_y"] += push
        if items[0]["pill_y"] < min_y:
            shift = min_y - items[0]["pill_y"]
            for it in items:
                it["pill_y"] += shift
        if items[-1]["pill_y"] > max_y:
            shift = items[-1]["pill_y"] - max_y
            for it in items:
                it["pill_y"] -= shift


def _draw_callout_pills(
    draw: ImageDraw.ImageDraw,
    labels: list[dict[str, Any]],
    pose: CameraPose,
    mvp: np.ndarray,
    width: int,
    height: int,
    opacity: float,
    side_default: str,
) -> None:
    if not labels or opacity <= 0.02:
        return
    font = _load_font(18, bold=True)
    alpha = int(round(255 * max(0.0, min(1.0, opacity))))
    left_group: list[dict[str, Any]] = []
    right_group: list[dict[str, Any]] = []

    projected = []
    for lbl in labels:
        anchor_3d = _best_surface_anchor(lbl["resolved"], pose)
        px, py, _, ok = project_point(anchor_3d, mvp, width, height)
        if not ok:
            continue
        mid_x, _, _, _ = project_point(np.array([0.0, float(anchor_3d[1]), 0.0], dtype=np.float32), mvp, width, height)
        projected.append((lbl, px, py, mid_x))

    if not projected:
        return

    for idx, (lbl, px, py, mid_x) in enumerate(projected):
        pref = lbl.get("side")
        if pref == "left":
            go_right = False
        elif pref == "right":
            go_right = True
        else:
            # Place callouts outward from the body's vertical spine midline into clean open studio space
            dx_from_spine = px - mid_x
            if abs(dx_from_spine) >= 18.0:
                go_right = dx_from_spine > 0
            else:
                go_right = (px < width * 0.5) if len(projected) == 1 else (idx % 2 == 0)
        bbox = draw.textbbox((0, 0), lbl["text"], font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        entry = {
            "text": lbl["text"],
            "hex": lbl["hex"],
            "ax": px,
            "ay": py,
            "pill_y": py,
            "tw": tw,
            "th": th,
            "go_right": go_right,
        }
        (right_group if go_right else left_group).append(entry)

    _relax_vertical(left_group, min_y=115.0, max_y=height - 145.0, gap=54.0)
    _relax_vertical(right_group, min_y=115.0, max_y=height - 145.0, gap=54.0)

    for group in (left_group, right_group):
        for item in group:
            ax, ay = item["ax"], item["ay"]
            py = item["pill_y"]
            pill_w = item["tw"] + 38
            pill_h = 36
            if item["go_right"]:
                pill_x0 = min(width - pill_w - 36, max(ax + 115, width * 0.60))
                pill_x1 = pill_x0 + pill_w
                elbow_x = pill_x0 - 22
                attach_x = pill_x0
            else:
                pill_x1 = max(pill_w + 36, min(ax - 115, width * 0.40))
                pill_x0 = pill_x1 - pill_w
                elbow_x = pill_x1 + 22
                attach_x = pill_x1

            accent = _hex_rgba(item["hex"], alpha)
            line_col = _hex_rgba(item["hex"], int(alpha * 0.9))
            # Subtle dark backing stroke for leader line clarity
            draw.line([(ax, ay), (elbow_x, py), (attach_x, py)], fill=(5, 8, 15, int(alpha * 0.7)), width=5)
            draw.line([(ax, ay), (elbow_x, py), (attach_x, py)], fill=line_col, width=2)
            # Anchor dot with halo
            draw.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=(5, 8, 15, int(alpha * 0.85)))
            draw.ellipse([ax - 4.5, ay - 4.5, ax + 4.5, ay + 4.5], fill=accent)
            # Pill background
            pill_y0 = py - pill_h * 0.5
            pill_y1 = py + pill_h * 0.5
            draw.rounded_rectangle(
                [pill_x0, pill_y0, pill_x1, pill_y1],
                radius=9,
                fill=(13, 20, 32, int(alpha * 0.88)),
                outline=_hex_rgba(item["hex"], int(alpha * 0.85)),
                width=2,
            )
            # Accent indicator dot + label text
            draw.ellipse([pill_x0 + 12, py - 4, pill_x0 + 20, py + 4], fill=accent)
            draw.text((pill_x0 + 28, py - item["th"] * 0.58), item["text"], font=font, fill=(244, 247, 252, alpha))


def _draw_force_arrows(
    draw: ImageDraw.ImageDraw,
    arrows: list[dict[str, Any]],
    pose: CameraPose,
    mvp: np.ndarray,
    width: int,
    height: int,
    opacity: float,
    t: float,
) -> None:
    if not arrows or opacity <= 0.02:
        return
    font = _load_font(15, bold=True)
    alpha = int(round(255 * max(0.0, min(1.0, opacity))))
    for arr in arrows:
        p0 = _best_surface_anchor(arr["from_resolved"], pose)
        p1 = _best_surface_anchor(arr["to_resolved"], pose)
        x0, y0, _, ok0 = project_point(p0, mvp, width, height)
        x1, y1, _, ok1 = project_point(p1, mvp, width, height)
        if not (ok0 and ok1):
            continue
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        if dist < 18.0:
            continue
        ux, uy = dx / dist, dy / dist
        # Offset arrow slightly perpendicular so it sits neatly beside the tendon/muscle
        nx, ny = -uy, ux
        off = 34.0
        sx0, sy0 = x0 + nx * off, y0 + ny * off
        sx1, sy1 = x1 + nx * off, y1 + ny * off
        col = _hex_rgba(arr["hex"], alpha)
        draw.line([(sx0, sy0), (sx1, sy1)], fill=(6, 10, 18, int(alpha * 0.7)), width=7)
        draw.line([(sx0, sy0), (sx1, sy1)], fill=col, width=3)

        # Animated travelling chevron pulse along the force shaft
        phase = (t * 0.85) % 1.0
        px = sx0 + (sx1 - sx0) * phase
        py = sy0 + (sy1 - sy0) * phase
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 255, 255, int(alpha * 0.9)))

        # Crisp arrowhead
        head_len = 14.0
        head_w = 8.0
        tip = (sx1, sy1)
        left = (sx1 - ux * head_len + nx * head_w, sy1 - uy * head_len + ny * head_w)
        right = (sx1 - ux * head_len - nx * head_w, sy1 - uy * head_len - ny * head_w)
        draw.polygon([tip, left, right], fill=col)

        if arr.get("label"):
            mx = (sx0 + sx1) * 0.5 + nx * 16
            my = (sy0 + sy1) * 0.5 + ny * 16
            bbox = draw.textbbox((0, 0), arr["label"], font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.rounded_rectangle(
                [mx - 8, my - th * 0.5 - 5, mx + tw + 8, my + th * 0.5 + 7],
                radius=6,
                fill=(10, 16, 26, int(alpha * 0.85)),
                outline=_hex_rgba(arr["hex"], int(alpha * 0.6)),
                width=1,
            )
            draw.text((mx, my - th * 0.55), arr["label"], font=font, fill=(244, 247, 252, alpha))


def composite_hud(
    base_rgba: Image.Image,
    title: str,
    side: str,
    pose: CameraPose,
    mvp: np.ndarray,
    labels: list[dict[str, Any]],
    arrows: list[dict[str, Any]],
    narration: str,
    label_opacity: float,
    t: float,
    show_captions: bool = True,
    show_orientation: bool = True,
) -> Image.Image:
    """Composite crisp 2D annotations, orientation pill, and captions over the 3D frame."""
    width, height = base_rgba.size
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")

    # 1. Force arrows + callout pills
    _draw_force_arrows(draw, arrows, pose, mvp, width, height, label_opacity, t)
    _draw_callout_pills(draw, labels, pose, mvp, width, height, label_opacity, side)

    # 2. Top-left orientation badge
    if show_orientation:
        badge_font = _load_font(13, bold=True)
        view_text = f"{describe_view(pose.azimuth_deg, side)}  ·  {side.upper()} SIDE"
        bbox = draw.textbbox((0, 0), view_text, font=badge_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rounded_rectangle(
            [28, 24, 28 + tw + 28, 24 + th + 16],
            radius=8,
            fill=(11, 17, 28, 210),
            outline=(120, 145, 180, 90),
            width=1,
        )
        draw.text((42, 31), view_text, font=badge_font, fill=(195, 210, 232, 235))

    # 3. Top-right title pill
    if title:
        title_font = _load_font(16, bold=True)
        bbox = draw.textbbox((0, 0), title, font=title_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x0 = width - tw - 56
        draw.rounded_rectangle(
            [x0, 24, width - 28, 24 + th + 16],
            radius=8,
            fill=(11, 17, 28, 200),
            outline=(120, 145, 180, 75),
            width=1,
        )
        draw.text((x0 + 14, 31), title, font=title_font, fill=(242, 246, 252, 240))

    # 4. Clean bottom caption bar
    if show_captions and narration:
        cap_font = _load_font(19, bold=False)
        wrapped = textwrap.wrap(narration, width=78)[:2]
        line_h = 26
        total_h = len(wrapped) * line_h + 18
        box_y1 = height - 22
        box_y0 = box_y1 - total_h
        max_w = max(draw.textbbox((0, 0), line, font=cap_font)[2] for line in wrapped)
        box_w = min(width - 120, max_w + 48)
        box_x0 = (width - box_w) * 0.5
        draw.rounded_rectangle(
            [box_x0, box_y0, box_x0 + box_w, box_y1],
            radius=12,
            fill=(8, 13, 22, 215),
            outline=(120, 145, 180, 65),
            width=1,
        )
        for i, line in enumerate(wrapped):
            lw = draw.textbbox((0, 0), line, font=cap_font)[2]
            draw.text(
                ((width - lw) * 0.5, box_y0 + 10 + i * line_h),
                line,
                font=cap_font,
                fill=(238, 243, 250, 245),
            )

    return Image.alpha_composite(base_rgba, overlay)
