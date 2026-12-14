"""Shared anatomy timeline, particle and OpenGL backends, and FFmpeg export."""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from engines.biology.atlas import Atlas, ensure_atlas_glb, load_atlas_index, load_glb_geometry
from engines.biology.camera import CameraPose, verify_framing
from engines.biology.overlay import composite_hud
from engines.biology.spec import CompiledShot, CompiledTimeline, compile_timeline, smoothstep5



BG_VERT = """
#version 330
in vec2 in_pos;
out vec2 v_uv;
void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.999, 1.0);
}
"""

BG_FRAG = """
#version 330
in vec2 v_uv;
out vec4 f_color;
void main() {
    vec2 d = (v_uv - vec2(0.5, 0.52)) * vec2(1.35, 1.0);
    float r = clamp(length(d), 0.0, 1.0);
    vec3 center = vec3(0.068, 0.094, 0.145);
    vec3 edge = vec3(0.020, 0.028, 0.048);
    vec3 col = mix(center, edge, smoothstep(0.0, 1.0, r));
    f_color = vec4(col, 1.0);
}
"""

BODY_VERT = """
#version 330
in vec3 in_pos;
in vec3 in_norm;
in vec3 in_col;
in float in_mid;

uniform mat4 u_view;
uniform mat4 u_proj;

out vec3 v_view_pos;
out vec3 v_view_norm;
out vec3 v_col;
flat out int v_mid;

void main() {
    vec4 vp = u_view * vec4(in_pos, 1.0);
    v_view_pos = vp.xyz;
    v_view_norm = normalize(mat3(u_view) * in_norm);
    v_col = in_col;
    v_mid = int(in_mid + 0.5);
    gl_Position = u_proj * vp;
}
"""

BODY_FRAG = """
#version 330
in vec3 v_view_pos;
in vec3 v_view_norm;
in vec3 v_col;
flat in int v_mid;

uniform sampler2D u_state;
uniform float u_time;
uniform int u_pass; // 0 = opaque meshes (alpha >= 0.98), 1 = ghost/translucent meshes

out vec4 f_color;

void main() {
    vec4 st = texelFetch(u_state, ivec2(v_mid, 0), 0);
    vec4 tint_info = texelFetch(u_state, ivec2(v_mid, 1), 0);

    float hl = st.r;       // highlight weight 0..1
    float dim = st.g;      // dim/desaturate weight 0..1
    float alpha = st.b;    // mesh opacity 0..1
    float pulse_on = st.a; // >0.5 enables gentle breathing pulse

    if (alpha < 0.02) discard;
    if (u_pass == 0 && alpha < 0.98) discard;
    if (u_pass == 1 && alpha >= 0.98) discard;

    vec3 N = normalize(v_view_norm);
    if (!gl_FrontFacing) N = -N;
    vec3 V = normalize(-v_view_pos);

    // Camera-space 3-point studio lighting so every orbit angle (front, side, back) is crisply lit
    vec3 L_key = normalize(vec3(0.45, 0.65, 0.68));
    vec3 L_fill = normalize(vec3(-0.65, 0.25, 0.55));
    vec3 L_rim = normalize(vec3(-0.25, 0.55, -0.80));

    float diff_key = max(dot(N, L_key), 0.0);
    float diff_fill = max(dot(N, L_fill), 0.0);
    float diff_rim = max(dot(N, L_rim), 0.0);

    // Blinn-Phong specular (moist muscle & glossy tendon sheen)
    vec3 H_key = normalize(L_key + V);
    float is_bone = tint_info.a;
    float shininess = mix(42.0, 22.0, is_bone);
    float spec_strength = mix(0.24, 0.12, is_bone);
    float spec = pow(max(dot(N, H_key), 0.0), shininess) * spec_strength;

    float fresnel = pow(1.0 - max(dot(N, V), 0.0), 2.8);

    // Convert sRGB vertex color to linear space, preserve baked AO & tendon whiteness
    vec3 base = pow(clamp(v_col, 0.0, 1.0), vec3(2.2));
    // Boost natural saturation/readability slightly
    float luma = dot(base, vec3(0.2126, 0.7152, 0.0722));
    base = mix(vec3(luma), base, 1.18);

    // Apply dimming to non-highlighted context structures
    vec3 dimmed_col = mix(vec3(luma * 0.42), base * 0.46, 0.35);
    vec3 albedo = mix(base, dimmed_col, dim * (1.0 - hl));

    // Apply vibrant highlight tint when focused
    vec3 tint_lin = pow(clamp(tint_info.rgb, 0.0, 1.0), vec3(2.2));
    float pulse = pulse_on > 0.5 ? (0.5 + 0.5 * sin(u_time * 3.8)) : 0.0;
    vec3 hl_albedo = mix(albedo * 0.35 + tint_lin * 0.85, tint_lin * 1.15, 0.55 + 0.18 * pulse);
    albedo = mix(albedo, hl_albedo, hl);

    // Combine lighting
    vec3 lighting = vec3(0.14, 0.155, 0.185)
                  + vec3(1.05, 1.02, 0.98) * diff_key * 0.92
                  + vec3(0.55, 0.68, 0.88) * diff_fill * 0.34
                  + vec3(0.65, 0.78, 1.00) * diff_rim * 0.25;

    vec3 col = albedo * lighting + vec3(spec) * mix(vec3(1.0), tint_lin, hl * 0.5);
    // Subtle studio rim + luminous highlight Fresnel edge
    col += vec3(0.16, 0.22, 0.32) * fresnel * (1.0 - dim * 0.5);
    col += tint_lin * (0.28 + 0.25 * pulse) * (0.25 + 0.95 * fresnel) * hl;

    // Gentle ACES-like filmic tone mapping + sRGB gamma
    col = col / (col + vec3(0.85)) * 1.18;
    col = pow(clamp(col, 0.0, 1.0), vec3(1.0 / 2.2));

    f_color = vec4(col, alpha);
}
"""


def _need_xvfb() -> bool:
    return sys.platform.startswith("linux") and not os.environ.get("DISPLAY")


def _create_gl_context():
    import moderngl

    # Try direct standalone first (works under xvfb-run, desktop Linux, macOS)
    try:
        return moderngl.create_standalone_context()
    except Exception:
        return moderngl.create_standalone_context(backend="egl")


def _shot_state_arrays(shot: CompiledShot, atlas: Atlas) -> tuple[np.ndarray, np.ndarray]:
    """Build per-node state (hl, dim, alpha, pulse) and tint (r, g, b, is_bone) arrays."""
    state = np.zeros((atlas.max_node_index + 1, 4), dtype=np.float32)
    tint = np.zeros((atlas.max_node_index + 1, 4), dtype=np.float32)

    for entry in atlas.entries:
        ni = entry.node_index
        layer_alpha = float(shot.layer_opacity.get(entry.layer, 1.0))
        state[ni, 0] = 0.0
        state[ni, 1] = float(shot.dim_others)
        state[ni, 2] = layer_alpha
        state[ni, 3] = 0.0
        tint[ni, 3] = 1.0 if entry.layer == "skeleton" else 0.0

    for hl in shot.highlights:
        rgb = hl["rgb"]
        intensity = max(0.0, min(1.0, float(hl["intensity"])))
        pulse = 1.0 if hl["pulse"] else 0.0
        for ni in hl["node_indices"]:
            state[ni, 0] = max(state[ni, 0], intensity)
            state[ni, 1] = 0.0
            state[ni, 2] = 1.0  # highlighted targets always stay visible
            state[ni, 3] = max(state[ni, 3], pulse)
            tint[ni, 0] = rgb[0]
            tint[ni, 1] = rgb[1]
            tint[ni, 2] = rgb[2]

    return state, tint


class AnatomyRenderer:
    initial_state = None

    def render_frame_at(
        self,
        timeline: CompiledTimeline,
        shot_states: list[tuple[np.ndarray, np.ndarray]],
        t: float,
    ) -> Image.Image:
        idx, shot, local_t, pose, tr_s = timeline.pose_at(t)
        cur_state, cur_tint = shot_states[idx]
        previous = shot_states[idx-1] if idx else self.initial_state
        if previous is not None and shot.transition_s > 0 and local_t < shot.transition_s:
            prev_state, prev_tint = previous
            # Keep the body visible through the push, resolve detail as it settles.
            w = smoothstep5((local_t / shot.transition_s - 0.30) / 0.70)
            # Composite both depth-tested states at the SAME interpolated camera.
            # A departing muscle cannot occlude the incoming bone during the fade.
            before = self.render_3d_rgba(pose, prev_state, prev_tint, t)
            after = self.render_3d_rgba(pose, cur_state, cur_tint, t)
            base = Image.blend(before, after, w)
        else:
            base = self.render_3d_rgba(pose, cur_state, cur_tint, t)

        mvp = pose.mvp(self.width / self.height)

        # Labels fade in gracefully as the camera settles into the shot
        if shot.transition_s > 0.1:
            label_u = (local_t - shot.transition_s * 0.55) / max(0.35, shot.transition_s * 0.45)
            label_opacity = smoothstep5(label_u)
        else:
            label_opacity = smoothstep5(local_t / 0.35)

        return composite_hud(
            base_rgba=base,
            title=timeline.spec.get("title", "") if timeline.spec.get("show_title", True) else "",
            side=timeline.spec.get("side", "right"),
            pose=pose,
            mvp=mvp,
            labels=shot.labels,
            arrows=shot.arrows,
            narration=shot.narration,
            label_opacity=label_opacity,
            t=t,
            show_captions=bool(timeline.spec.get("show_captions", True)),
            show_orientation=bool(timeline.spec.get("show_orientation", True)),
        )


class ParticleRenderer(AnatomyRenderer):
    def __init__(self, atlas_id, width, height, studio=False):
        from engines.biology.particles import ParticleBody

        path = ensure_atlas_glb(atlas_id)
        vertices, indices, entries = load_glb_geometry(path)
        self.atlas = Atlas(entries, atlas_id, path)
        self.width, self.height = width, height
        self.body = ParticleBody(vertices, indices, width, height, studio=studio, entries=entries)

    def render_3d_rgba(self, pose, state, tint, t):
        return self.body.draw(pose, state, tint, t)

    def close(self):
        self.body = None


def _renderer(spec, width, height):
    # Specs saved before the style field existed retain their classic appearance.
    atlas_id = spec.get("atlas", "ecorche")
    if spec.get("style") in ("particles", "studio"):
        renderer = ParticleRenderer(atlas_id, width, height, studio=spec["style"] == "studio")
    else:
        renderer = AnatomyGLRenderer(atlas_id, width, height)
    if spec.get("previous_shot"):
        previous = compile_timeline(spec["previous_shot"], renderer.atlas)
        renderer.initial_state = _shot_state_arrays(previous.shots[-1], renderer.atlas)
    return renderer


class AnatomyGLRenderer(AnatomyRenderer):
    """Reusable GPU/LLVMpipe context holding the batched 3D anatomical atlas."""

    def __init__(self, atlas_id: str = "ecorche", width: int = 1280, height: int = 720, samples: int | None = None):
        self.width = int(width)
        self.height = int(height)
        self.glb_path = ensure_atlas_glb(atlas_id, download=True)
        self.verts, self.indices, entries = load_glb_geometry(self.glb_path)
        self.atlas = Atlas(entries, atlas_id=atlas_id, glb_path=self.glb_path)

        self.ctx = _create_gl_context()
        renderer_name = str(self.ctx.info.get("GL_RENDERER", "")).lower()
        is_software = "llvmpipe" in renderer_name or "swrast" in renderer_name
        chosen_samples = samples if samples is not None else (2 if is_software else 4)
        self.bg_prog = self.ctx.program(vertex_shader=BG_VERT, fragment_shader=BG_FRAG)
        quad = np.array([-1, -1, 1, -1, -1, 1, 1, 1], dtype=np.float32)
        self.bg_vbo = self.ctx.buffer(quad.tobytes())
        self.bg_vao = self.ctx.vertex_array(self.bg_prog, [(self.bg_vbo, "2f", "in_pos")])

        self.body_prog = self.ctx.program(vertex_shader=BODY_VERT, fragment_shader=BODY_FRAG)
        self.vbo = self.ctx.buffer(self.verts.tobytes())
        self.ibo = self.ctx.buffer(self.indices.tobytes())
        self.vao = self.ctx.vertex_array(
            self.body_prog,
            [(self.vbo, "3f 3f 3f 1f", "in_pos", "in_norm", "in_col", "in_mid")],
            self.ibo,
        )
        self.state_tex = self.ctx.texture((self.atlas.max_node_index + 1, 2), 4, dtype="f4")
        self.state_tex.filter = (self.ctx.NEAREST, self.ctx.NEAREST)
        self.body_prog["u_state"].value = 0

        # Use MSAA when supported, resolve into readable texture FBO
        self.resolve_tex = self.ctx.texture((self.width, self.height), 4)
        self.resolve_fbo = self.ctx.framebuffer(
            color_attachments=[self.resolve_tex],
            depth_attachment=self.ctx.depth_renderbuffer((self.width, self.height)),
        )
        self.msaa_fbo = None
        if chosen_samples > 1:
            try:
                max_samples = min(chosen_samples, int(self.ctx.max_samples or 1))
                if max_samples > 1:
                    self.msaa_fbo = self.ctx.framebuffer(
                        color_attachments=[self.ctx.renderbuffer((self.width, self.height), 4, samples=max_samples)],
                        depth_attachment=self.ctx.depth_renderbuffer((self.width, self.height), samples=max_samples),
                    )
            except Exception:
                self.msaa_fbo = None

    def close(self) -> None:
        self.ctx.release()

    def _upload_state(self, state: np.ndarray, tint: np.ndarray) -> None:
        tex_data = np.vstack([state[None, :, :], tint[None, :, :]]).astype(np.float32)
        self.state_tex.write(np.ascontiguousarray(tex_data).tobytes())
        self.state_tex.use(location=0)

    def render_3d_rgba(self, pose: CameraPose, state: np.ndarray, tint: np.ndarray, t: float) -> Image.Image:
        import moderngl

        target_fbo = self.msaa_fbo or self.resolve_fbo
        target_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.clear(0.02, 0.03, 0.05, 1.0, depth=1.0)

        # 1. Studio gradient background
        self.ctx.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE | moderngl.BLEND)
        self.bg_vao.render(moderngl.TRIANGLE_STRIP)

        # 2. Upload per-mesh highlight/dim/opacity state texture
        self._upload_state(state, tint)
        view = pose.view_matrix()
        proj = pose.projection_matrix(self.width / self.height)
        self.body_prog["u_view"].write(np.ascontiguousarray(view.T).tobytes())
        self.body_prog["u_proj"].write(np.ascontiguousarray(proj.T).tobytes())
        self.body_prog["u_time"].value = float(t)

        # 3. Opaque pass
        self.ctx.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
        self.ctx.depth_mask = True
        self.ctx.disable(moderngl.BLEND)
        self.body_prog["u_pass"].value = 0
        self.vao.render()

        # 4. Translucent / ghost pass (only if any mesh has 0.02 < alpha < 0.98)
        if np.any((state[:, 2] > 0.02) & (state[:, 2] < 0.98)):
            self.ctx.enable(moderngl.BLEND)
            self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
            self.ctx.depth_mask = False
            self.body_prog["u_pass"].value = 1
            self.vao.render()
            self.ctx.depth_mask = True
            self.ctx.disable(moderngl.BLEND)

        if self.msaa_fbo is not None:
            self.ctx.copy_framebuffer(self.resolve_fbo, self.msaa_fbo)
        raw = self.resolve_fbo.read(components=4)
        return Image.frombytes("RGBA", (self.width, self.height), raw).transpose(Image.FLIP_TOP_BOTTOM)

def _write_contact_sheet(images: list[tuple[str, Image.Image]], dest: Path, cols: int = 2) -> None:
    if not images:
        return
    tw, th = 640, 360
    rows = math.ceil(len(images) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (8, 12, 20))
    for i, (_, img) in enumerate(images):
        r, c = divmod(i, cols)
        resized = img.convert("RGB")
        resized.thumbnail((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(resized, (c * tw + (tw - resized.width) // 2, r * th + (th - resized.height) // 2))
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, quality=92)


def _render_keyframes_inproc(
    spec: dict[str, Any],
    out_dir: Path,
    timestamps: list[float] | None,
    width: int,
    height: int,
    measured_durations: list[float] | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    renderer = _renderer(spec, width, height)
    try:
        timeline = compile_timeline(spec, renderer.atlas, measured_durations=measured_durations, aspect=width / height)
        shot_states = [_shot_state_arrays(s, renderer.atlas) for s in timeline.shots]
        out_dir.mkdir(parents=True, exist_ok=True)

        if timestamps:
            samples = [(f"t_{i:02d}", float(ts)) for i, ts in enumerate(timestamps)]
        else:
            # Pick settled frame inside every shot (85% through shot so transition + labels are visible)
            samples = []
            for s in timeline.shots:
                settled = s.start_s + max(s.transition_s + 0.15, (s.end_s - s.start_s) * 0.78)
                settled = min(s.end_s - 0.05, settled)
                samples.append((s.id, max(0.0, settled)))

        frames_out = []
        sheet_imgs: list[tuple[str, Image.Image]] = []
        for label, ts in samples:
            img = renderer.render_frame_at(timeline, shot_states, ts)
            idx, shot, _, pose, _ = timeline.pose_at(ts)
            # A shot ID is user input, never a directory.
            filename = label if label.isascii() and label.replace("-", "").replace("_", "").isalnum() else f".{len(frames_out)}"
            frame_path = out_dir / f"keyframe_{filename}.png"
            img.convert("RGB").save(frame_path)
            named_boxes = [(rt.query, rt.bbox_min, rt.bbox_max) for rt in shot.framing_targets]
            framing = verify_framing(pose, named_boxes, width=width, height=height)
            frames_out.append({
                "label": label,
                "shot_id": shot.id,
                "t": round(ts, 3),
                "path": str(frame_path),
                "camera": pose.to_dict(),
                "framing": framing,
            })
            sheet_imgs.append((label, img))

        contact_path = out_dir / "contact_sheet.jpg"
        _write_contact_sheet(sheet_imgs, contact_path, cols=2 if len(sheet_imgs) > 1 else 1)
        elapsed = time.perf_counter() - t0
        return {
            "duration_s": round(timeline.duration_s, 3),
            "render_seconds": round(elapsed, 3),
            "contact_sheet": str(contact_path),
            "keyframes": frames_out,
            "all_targets_in_frame": all(item["framing"]["all_in_frame"] for item in frames_out),
            "end_camera": timeline.end_camera.to_dict(),
        }
    finally:
        renderer.close()


def _render_chunk_inproc(
    spec: dict[str, Any],
    output_mp4: Path,
    frame_start: int,
    frame_end: int,
    fps: int,
    width: int,
    height: int,
    measured_durations: list[float] | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    renderer = _renderer(spec, width, height)
    try:
        timeline = compile_timeline(spec, renderer.atlas, measured_durations=measured_durations, aspect=width / height)
        shot_states = [_shot_state_arrays(s, renderer.atlas) for s in timeline.shots]
        output_mp4.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgba",
            "-s", f"{width}x{height}", "-r", str(fps),
            "-i", "pipe:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "14" if spec.get("style") == "studio" else "17", "-pix_fmt", "yuv420p",
            str(output_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for fidx in range(frame_start, frame_end):
                t = fidx / float(fps)
                img = renderer.render_frame_at(timeline, shot_states, t)
                proc.stdin.write(img.tobytes())
        finally:
            proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg chunk encode failed with code {rc}")
        return {
            "frames": frame_end - frame_start,
            "seconds": round(time.perf_counter() - t0, 3),
            "end_camera": timeline.end_camera.to_dict(),
            "duration_s": round(timeline.duration_s, 3),
        }
    finally:
        renderer.close()


def _wrap_xvfb_cmd(py_args: list[str], style: str = "classic") -> list[str]:
    base = [sys.executable, "-m", "engines.biology.renderer", *py_args]
    if style == "classic" and _need_xvfb() and shutil.which("xvfb-run"):
        return ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", *base]
    return base


def render_keyframes(
    spec: dict[str, Any],
    out_dir: Path,
    timestamps: list[float] | None = None,
    width: int = 1280,
    height: int = 720,
    measured_durations: list[float] | None = None,
) -> dict[str, Any]:
    """Render fast keyframe previews + contact sheet + framing verification."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if spec.get("style") in ("particles", "studio") or not _need_xvfb():
        return _render_keyframes_inproc(spec, out_dir, timestamps, width, height, measured_durations)

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
        json.dump(
            {
                "mode": "keyframes",
                "spec": spec,
                "out_dir": str(out_dir),
                "timestamps": timestamps,
                "width": width,
                "height": height,
                "measured_durations": measured_durations,
            },
            handle,
        )
        req_path = Path(handle.name)
    res_path = req_path.with_suffix(".out.json")
    try:
        subprocess.run(_wrap_xvfb_cmd([str(req_path), str(res_path)]), check=True)
        return json.loads(res_path.read_text(encoding="utf-8"))
    finally:
        req_path.unlink(missing_ok=True)
        res_path.unlink(missing_ok=True)


def _prepare_narration_audio(spec: dict[str, Any], work_dir: Path) -> tuple[Path | None, list[float] | None, dict[str, Any]]:
    """Synthesize or reuse cached narration WAVs for shots that have narration text."""
    shots = spec["shots"]
    if not any(s.get("narration") for s in shots):
        return None, None, {"audio": "none"}

    from pipeline.narration import ensure_narration

    beats = [{"narration": s["narration"] or "."} for s in shots]
    wav_dir = work_dir / "narration"
    try:
        info = ensure_narration(beats, spec.get("voice", "af_heart"), spec.get("tts", "auto"), wav_dir)
    except Exception as error:  # noqa: BLE001 - graceful fallback when no system TTS binary exists
        if spec.get("tts") in ("kokoro", "system"):
            raise
        return None, None, {"audio": "silent_fallback", "reason": str(error)}

    # Pad each shot's audio so total shot duration is max(planned_duration_s, wav_duration + 0.45s)
    padded_wavs: list[Path] = []
    durations: list[float] = []
    for idx, shot in enumerate(shots, start=1):
        src = wav_dir / f"{idx:03d}.wav"
        probe = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(src)],
            text=True,
        ).strip()
        wav_dur = float(probe) if probe else 0.0
        target_dur = max(float(shot["duration_s"]), wav_dur + 0.45)
        padded = wav_dir / f"padded_{idx:03d}.wav"
        pad_s = max(0.0, target_dur - wav_dur)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(src),
                "-af", f"apad=pad_dur={pad_s:.3f}",
                "-t", f"{target_dur:.3f}",
                "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le",
                str(padded),
            ],
            check=True,
        )
        padded_wavs.append(padded)
        durations.append(round(target_dur, 3))

    list_file = wav_dir / "concat.txt"
    list_file.write_text("\n".join(f"file '{p.resolve()}'" for p in padded_wavs) + "\n", encoding="utf-8")
    merged_wav = work_dir / "narration.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(merged_wav)],
        check=True,
    )
    return merged_wav, durations, info


def render_video(
    spec: dict[str, Any],
    output_mp4: Path,
    fps: int = 30,
    width: int = 1280,
    height: int = 720,
    workers: int | None = None,
    audio: bool = True,
    make_keyframes: bool = True,
) -> dict[str, Any]:
    """Render full MP4 in parallel across CPU workers piping raw RGBA straight to FFmpeg."""
    t0 = time.perf_counter()
    output_mp4 = Path(output_mp4)
    output_mp4.parent.mkdir(parents=True, exist_ok=True)

    atlas = load_atlas_index(spec.get("atlas", "ecorche"), download=True)

    with tempfile.TemporaryDirectory(prefix="explain-bio-") as tmp_str:
        work_dir = Path(tmp_str)
        narration_wav: Path | None = None
        measured_durations: list[float] | None = None
        audio_info: dict[str, Any] = {"audio": "disabled"}
        tts_clock = time.perf_counter()
        if audio:
            narration_wav, measured_durations, audio_info = _prepare_narration_audio(spec, work_dir)

        tts_wall_seconds = time.perf_counter() - tts_clock if audio else 0.0
        timeline = compile_timeline(spec, atlas, measured_durations=measured_durations, aspect=width / height)
        total_frames = max(1, int(round(timeline.duration_s * fps)))
        n_workers = workers if workers is not None else min(4, max(1, os.cpu_count() or 1))
        if total_frames < 45:
            n_workers = 1

        chunk_size = math.ceil(total_frames / n_workers)
        procs = []
        chunk_mp4s: list[Path] = []
        for wi in range(n_workers):
            f0 = wi * chunk_size
            f1 = min(total_frames, f0 + chunk_size)
            if f0 >= f1:
                continue
            chunk_out = work_dir / f"chunk_{wi:02d}.mp4"
            req_path = work_dir / f"req_{wi:02d}.json"
            res_path = work_dir / f"res_{wi:02d}.json"
            req_path.write_text(
                json.dumps(
                    {
                        "mode": "chunk",
                        "spec": spec,
                        "output_mp4": str(chunk_out),
                        "frame_start": f0,
                        "frame_end": f1,
                        "fps": fps,
                        "width": width,
                        "height": height,
                        "measured_durations": measured_durations,
                    }
                ),
                encoding="utf-8",
            )
            chunk_mp4s.append(chunk_out)
            procs.append((wi, subprocess.Popen(_wrap_xvfb_cmd([str(req_path), str(res_path)], spec.get("style", "classic")))))

        for wi, proc in procs:
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"Biology render worker {wi} exited with code {rc}")

        video_only = work_dir / "video_only.mp4"
        if len(chunk_mp4s) == 1:
            shutil.copyfile(chunk_mp4s[0], video_only)
        else:
            concat_txt = work_dir / "chunks.txt"
            concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in chunk_mp4s) + "\n", encoding="utf-8")
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(video_only)],
                check=True,
            )

        if narration_wav is not None and narration_wav.is_file():
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", str(video_only), "-i", str(narration_wav),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                    "-movflags", "+faststart",
                    str(output_mp4),
                ],
                check=True,
            )
        else:
            # Add silent AAC track so every rendered MP4 is cleanly concat-compatible with assemble_cut
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", str(video_only),
                    "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=24000",
                    "-c:v", "copy", "-c:a", "aac", "-shortest",
                    "-movflags", "+faststart",
                    str(output_mp4),
                ],
                check=True,
            )

        kf = {}
        if make_keyframes:
            # Also save a contact sheet alongside the video for instant visual review
            kf = render_keyframes(
                spec,
                output_mp4.parent / "keyframes",
                width=width,
                height=height,
                measured_durations=measured_durations,
            )

    elapsed = time.perf_counter() - t0
    return {
        "video": str(output_mp4),
        "duration_s": round(timeline.duration_s, 3),
        "frames": total_frames,
        "fps": fps,
        "resolution": f"{width}x{height}",
        "workers": len(chunk_mp4s),
        "render_seconds": round(elapsed, 3),
        "effective_fps": round(total_frames / max(elapsed, 1e-3), 2),
        "audio": audio_info,
        "end_camera": timeline.end_camera.to_dict(),
        "start_camera": timeline.start_camera.to_dict(),
        "tts_wall_seconds": round(tts_wall_seconds, 3),
        "contact_sheet": kf.get("contact_sheet"),
        "all_targets_in_frame": kf.get("all_targets_in_frame"),
    }


def _worker_main(argv: list[str]) -> int:
    req = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    out_path = Path(argv[2])
    if req["mode"] == "keyframes":
        res = _render_keyframes_inproc(
            req["spec"],
            Path(req["out_dir"]),
            req.get("timestamps"),
            int(req["width"]),
            int(req["height"]),
            req.get("measured_durations"),
        )
    elif req["mode"] == "chunk":
        res = _render_chunk_inproc(
            req["spec"],
            Path(req["output_mp4"]),
            int(req["frame_start"]),
            int(req["frame_end"]),
            int(req["fps"]),
            int(req["width"]),
            int(req["height"]),
            req.get("measured_durations"),
        )
    else:
        raise ValueError(f"Unknown worker mode {req['mode']}")
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(_worker_main(sys.argv))
