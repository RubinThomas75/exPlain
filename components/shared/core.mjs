/**
 * Shared scene primitives for every exPlain domain.
 *
 * Seek rule: every value is a pure function of t, the arguments, and an
 * explicit seed. Do not sample a random generator, read the clock, or
 * accumulate dt. The same (seed, id, t) must redraw the same frame.
 */

export function clamp(value, lo = 0, hi = 1) {
  return Math.max(lo, Math.min(hi, value));
}

/** Linear 0..1 between start and end. 0 before start, 1 after end. */
export function progress(t, start, end) {
  if (!(end > start)) return t >= start ? 1 : 0;
  return clamp((t - start) / (end - start));
}

/** Smoothstep. Use as smooth(progress(t, start, end)). */
export function smooth(value) {
  const t = clamp(value);
  return t * t * (3 - 2 * t);
}

/** Perlin smootherstep. */
export function smoother(value) {
  const t = clamp(value);
  return t * t * t * (t * (t * 6 - 15) + 10);
}

export function lerp(a, b, s) {
  return a + (b - a) * s;
}

export function lerpPoint(a, b, s) {
  return { x: lerp(a.x, b.x, s), y: lerp(a.y, b.y, s) };
}

/**
 * A hold is 1 while start <= t < end.
 * `fade` seconds eases the edges in and out.
 */
export function hold(t, start, end, fade = 0) {
  if (!(end > start)) return 0;
  if (!(fade > 0)) return t >= start && t < end ? 1 : 0;
  const edge = Math.min(fade, (end - start) / 2);
  return clamp(Math.min(
    smooth(progress(t, start, start + edge)),
    1 - smooth(progress(t, end - edge, end)),
  ));
}

/**
 * Split [start, end] into `count` plateaus.
 * blend rises from 0 to 1 across the morph into the next step, then the
 * index advances and blend returns to 0 on the same picture.
 */
export function stepped(t, start, end, count, morph = 0.35) {
  if (!(count > 1) || !(end > start)) return { index: 0, next: 0, blend: 0 };
  const span = (end - start) / count;
  const edge = Math.min(Math.max(morph, 0), span * 0.55);
  const local = Math.max(0, t - start);
  const index = Math.min(count - 1, Math.floor(local / span));
  const into = local - index * span;
  if (index < count - 1 && into > span - edge) {
    return { index, next: index + 1, blend: smooth((into - (span - edge)) / edge) };
  }
  return { index, next: index, blend: 0 };
}

/** Beat timing from an exporter timeline. Pure in (timeline, seconds). */
export function beatClock(timeline, seconds) {
  const beats = timeline.beats;
  const fps = timeline.fps || 30;
  const computed = beats.reduce((sum, beat) => sum + (beat.frames || 0) / fps, 0);
  const duration = timeline.duration ?? computed;
  const t = clamp(seconds, 0, duration || 0);
  let index = 0;
  for (let i = 0; i < beats.length; i++) {
    if ((beats[i].start ?? 0) <= t + 1e-9) index = i;
  }
  const beat = beats[index];
  const start = beat.start ?? 0;
  const dur = (beat.frames ?? fps) / fps;
  return { t, index, beat, start, end: start + dur, dur, local: t - start, fps, duration };
}

export function mixHash(seed, id, channel = 0) {
  const text = `${seed}\0${id}\0${channel}`;
  let hash = 2166136261;
  for (let i = 0; i < text.length; i++) {
    hash ^= text.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

/** Deterministic unit interval from a seed, an id, and a channel. */
export function unitHash(seed, id, channel = 0) {
  return mixHash(seed, id, channel) / 4294967296;
}

/**
 * Smooth deterministic noise in [-1, 1].
 * f(seed, id, t) — the optional channel is an independent stream for the same id.
 */
export function noise(seed, id, t, channel = 0) {
  const a = mixHash(seed, id, channel);
  const b = mixHash(seed, id, channel + 101);
  const f1 = 0.55 + (a % 997) / 997 * 1.7;
  const f2 = 1.25 + (b % 991) / 991 * 2.2;
  const p1 = (a % 6283) / 1000;
  const p2 = (b % 6283) / 1000;
  return Math.sin(t * f1 + p1) * 0.62 + Math.sin(t * f2 + p2) * 0.38;
}

function cameraSample(frame) {
  return { cx: frame.cx, cy: frame.cy, zoom: frame.zoom };
}

/** Keyframes are { t, cx, cy, zoom }. Interpolation uses smooth(). */
export function cameraFrame(keyframes, t) {
  if (!keyframes || !keyframes.length) return { cx: 640, cy: 360, zoom: 1 };
  const keys = keyframes.slice().sort((a, b) => a.t - b.t);
  if (t <= keys[0].t) return cameraSample(keys[0]);
  const last = keys[keys.length - 1];
  if (t >= last.t) return cameraSample(last);
  let index = 0;
  for (let i = 0; i < keys.length - 1; i++) {
    if (t < keys[i + 1].t) {
      index = i;
      break;
    }
  }
  const from = keys[index];
  const to = keys[index + 1];
  const s = smooth(progress(t, from.t, to.t));
  return {
    cx: lerp(from.cx, to.cx, s),
    cy: lerp(from.cy, to.cy, s),
    zoom: lerp(from.zoom, to.zoom, s),
  };
}

/** SVG transform that puts (cx, cy) at the center of the viewport at `zoom`. */
export function cameraTransform(frame, width = 1280, height = 720) {
  const zoom = frame.zoom;
  const tx = width / 2 - frame.cx * zoom;
  const ty = height / 2 - frame.cy * zoom;
  return `translate(${num(tx)} ${num(ty)}) scale(${num(zoom)})`;
}

/**
 * Short label with a leader back to an anchor.
 * Labels longer than maxWords set overLimit; the drawn text is the first words.
 */
export function calloutGeometry({ text, anchor, place = "right", gap = 18, maxWords = 3 }) {
  const words = String(text).trim().split(/\s+/).filter(Boolean);
  const shown = words.slice(0, maxWords).join(" ");
  const horizontal = place === "left" || place === "right";
  const signX = place === "left" ? -1 : place === "right" ? 1 : 0;
  const signY = place === "above" ? -1 : place === "below" ? 1 : 0;
  const x = anchor.x + signX * (gap + (horizontal ? 78 : 0));
  const y = anchor.y + signY * (gap + 20) + (horizontal ? 5 : 0);
  const x2 = place === "right" ? x - 10 : place === "left" ? x + 10 : anchor.x;
  const y2 = place === "above" ? y + 10 : place === "below" ? y - 8 : anchor.y;
  const textAnchor = place === "left" ? "end" : place === "right" ? "start" : "middle";
  return {
    text: shown,
    x,
    y,
    anchor: textAnchor,
    leader: { x1: anchor.x, y1: anchor.y, x2, y2 },
    overLimit: words.length > maxWords,
    words: words.length,
  };
}

/** Opacity for one id. Unlisted ids dim when focusIds is non-empty. */
export function focusOpacity(id, focusIds, dimOpacity = 0.3) {
  if (!focusIds || !focusIds.length) return 1;
  return focusIds.includes(id) ? 1 : dimOpacity;
}

export const DIM = 0.3;

/**
 * A scale bar whose on-screen length stays near targetPx.
 * `micrometersPerWorldUnit` is the author's declared scale at zoom 1.
 * The length snaps to 1, 2, or 5 times a power of ten.
 */
export function scaleBar({ zoom = 1, micrometersPerWorldUnit = 0.04, targetPx = 120, unit = "µm" } = {}) {
  const pxPerUnit = zoom / micrometersPerWorldUnit;
  const raw = targetPx / Math.max(pxPerUnit, 1e-9);
  const pow = 10 ** Math.floor(Math.log10(Math.max(raw, 1e-12)));
  const options = [0.1, 0.2, 0.5, 1, 2, 5, 10].map(multiplier => multiplier * pow);
  let length = options[0];
  let best = Infinity;
  for (const candidate of options) {
    const px = candidate * pxPerUnit;
    if (px < 36 || px > 240) continue;
    const diff = Math.abs(px - targetPx);
    if (diff < best) {
      best = diff;
      length = candidate;
    }
  }
  const px = length * pxPerUnit;
  const rounded = length >= 10 ? String(Math.round(length)) : String(Number(length.toPrecision(2)));
  return { length, unit, px, label: `${rounded} ${unit}` };
}

export function timeScaleCaption({ mode = "slowed", detail = "not real time" } = {}) {
  const label = mode === "real-time" ? "real time" : "slowed";
  return { mode, text: detail ? `${label} · ${detail}` : label };
}

export function licenseNote({ message, severity = "note" }) {
  const text = String(message ?? "").trim();
  if (!text) throw new Error("A license note needs a message.");
  return { message: text, severity };
}

export function caption({ text, x = 48, y = 656, size = 26 }) {
  return { text, x, y, size };
}

export const PALETTES = {
  manim: {
    bg: "#000000",
    text: "#ffffff",
    secondary: "#dddddd",
    dim: "#888888",
    faint: "#444444",
    blue: "#58c4dd",
    red: "#fc6255",
    green: "#83c167",
    yellow: "#ffff00",
    gold: "#f0ac5f",
    teal: "#5cd0b3",
    grid: "#2a2a2a",
    gridMinor: "#191919",
    panel: "#070707",
  },
  biologySchematic: {
    bg: "#071525",
    text: "#f4f7fb",
    secondary: "#c5d4e0",
    dim: "#8aa0b4",
    cytoplasm: "#16485a",
    extracellular: "#102033",
    membrane: "#8fd19a",
    membraneTail: "#1d6b42",
    nucleus: "#e2b657",
    nucleic: "#f0d78c",
    na: "#5eb0e5",
    k: "#f0c14a",
    atp: "#e07a5f",
    phosphate: "#f4e29a",
    pump: "#d7a6e3",
    pumpDeep: "#8e6299",
    channel: "#8ea2d6",
    mitochondrion: "#d98b6a",
    label: "#f7fbff",
    license: "#f0d090",
    scale: "#d5e4ee",
    negative: "#f3a6c8",
    panel: "#0c1c30",
  },
  software: {
    bg: "#171320",
    text: "#fff3e5",
    secondary: "#d0c4e1",
    accent: "#ff906d",
    dim: "#7c6b9a",
    muted: "#e9dcef",
    rule: "#504369",
    panel: "#2b233e",
    panelStroke: "#796794",
    ink: "#9f8eb9",
    stage: "#3d3151",
    card: "#29213b",
    clock: "#28203c",
    deep: "#322540",
    done: "#a48cbd",
    waiting: "#493d5c",
  },
};

export function palette(name) {
  const found = PALETTES[name];
  if (!found) throw new Error(`Unknown palette: ${name}`);
  return found;
}

export function num(value) {
  if (!Number.isFinite(value)) return "0.00";
  return (Math.round(value * 100) / 100).toFixed(2);
}

export function polylinePath(points, closed = false) {
  if (!points.length) return "";
  const path = points.map((point, index) => `${index === 0 ? "M" : "L"}${num(point.x)} ${num(point.y)}`).join("");
  return closed ? `${path} Z` : path;
}

export function arrowHeadPath(x1, y1, x2, y2, size = 11) {
  const angle = Math.atan2(y2 - y1, x2 - x1);
  const left = angle - 0.42;
  const right = angle + 0.42;
  const p1x = x2 - Math.cos(left) * size;
  const p1y = y2 - Math.sin(left) * size;
  const p2x = x2 - Math.cos(right) * size;
  const p2y = y2 - Math.sin(right) * size;
  return `M ${num(x2)} ${num(y2)} L ${num(p1x)} ${num(p1y)} L ${num(p2x)} ${num(p2y)} Z`;
}

export function svg(parent, tag, attrs = {}) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value == null || value === false) continue;
    el.setAttribute(key, String(value));
  }
  if (parent) parent.append(el);
  return el;
}

export function clear(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

export function drawText(parent, {
  x, y, text, size = 18, color = "#ffffff", anchor = "start", weight = 400,
  font = "Georgia, 'Times New Roman', serif", opacity = 1, tracking = 0, halo = 4,
}) {
  if (opacity <= 0.001 || text == null || text === "") return null;
  const el = svg(parent, "text", {
    x: num(x),
    y: num(y),
    fill: color,
    opacity: num(Math.max(0, opacity)),
    "font-size": num(size),
    "font-family": font,
    "font-weight": weight,
    "text-anchor": anchor,
    "letter-spacing": tracking || null,
    "paint-order": halo ? "stroke" : null,
    stroke: halo ? "#000000" : null,
    "stroke-width": halo ? num(halo) : null,
    "stroke-linejoin": "round",
  });
  el.textContent = String(text);
  return el;
}

export function drawLine(parent, {
  x1, y1, x2, y2, color = "#ffffff", width = 2, opacity = 1, dash = null,
}) {
  if (opacity <= 0.001) return null;
  return svg(parent, "line", {
    x1: num(x1), y1: num(y1), x2: num(x2), y2: num(y2),
    stroke: color, "stroke-width": width, opacity: num(opacity),
    "stroke-linecap": "round", "stroke-dasharray": dash,
  });
}

export function drawCircle(parent, { x, y, r, fill = "#ffffff", stroke = null, width = 0, opacity = 1 }) {
  if (opacity <= 0.001 || !(r > 0)) return null;
  return svg(parent, "circle", {
    cx: num(x), cy: num(y), r: num(r), fill, stroke, "stroke-width": width || null, opacity: num(opacity),
  });
}

export function drawPath(parent, d, {
  color = "#ffffff", width = 2, fill = "none", opacity = 1, dash = null,
}) {
  if (!d || opacity <= 0.001) return null;
  return svg(parent, "path", {
    d, fill, stroke: color, "stroke-width": width, opacity: num(opacity),
    "stroke-linecap": "round", "stroke-linejoin": "round", "stroke-dasharray": dash,
  });
}

export function drawCallout(parent, geometry, {
  color = "#ffffff", size = 16, leader = "#d7dde4", opacity = 1, font = "system-ui, sans-serif",
} = {}) {
  if (!geometry || opacity <= 0.001) return;
  drawLine(parent, { ...geometry.leader, color: leader, width: 1.6, opacity });
  drawCircle(parent, { x: geometry.leader.x1, y: geometry.leader.y1, r: 2.6, fill: leader, opacity });
  drawText(parent, {
    x: geometry.x, y: geometry.y, text: geometry.text, size, color, opacity,
    anchor: geometry.anchor, weight: 650, font, halo: 4,
  });
}

export function drawScaleBar(parent, bar, { x = 1160, y = 78, color = "#ffffff" } = {}) {
  if (!bar || !(bar.px > 0)) return;
  const left = x - bar.px;
  drawLine(parent, { x1: left, y1: y, x2: x, y2: y, color, width: 3 });
  drawLine(parent, { x1: left, y1: y - 6, x2: left, y2: y + 6, color, width: 2 });
  drawLine(parent, { x1: x, y1: y - 6, x2: x, y2: y + 6, color, width: 2 });
  drawText(parent, {
    x: left + bar.px / 2, y: y - 12, text: bar.label, size: 14, color,
    anchor: "middle", weight: 600, font: "system-ui, sans-serif", halo: 3,
  });
}

export function drawLicense(parent, note, { x = 48, y = 700, opacity = 1, color = "#f0d090" } = {}) {
  if (!note) return;
  drawText(parent, {
    x, y, text: note.message, size: 14, color, opacity, weight: 500,
    font: "system-ui, sans-serif", halo: 3,
  });
}

export function drawTimeScale(parent, captionSpec, { x = 48, y = 86, color = "#d7e2ea" } = {}) {
  if (!captionSpec) return;
  drawText(parent, {
    x, y, text: captionSpec.text, size: 15, color, weight: 600,
    font: "system-ui, sans-serif", halo: 3,
  });
}
