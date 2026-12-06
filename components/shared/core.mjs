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

/** Fast start, long settle. Stays in 0..1. */
export function easeOutCubic(value) {
  const t = clamp(value);
  return 1 - (1 - t) ** 3;
}

/** Even faster start than cubic, then a long settle. Stays in 0..1. */
export function easeOutExpo(value) {
  const t = clamp(value);
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return 1 - 2 ** (-10 * t);
}

/**
 * Settles past the end, then returns to 1.
 * Use the overshoot on scale or position. Clamp it before using it as opacity.
 */
export function easeOutBack(value, overshoot = 1.70158) {
  const t = clamp(value);
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  const c = overshoot;
  const u = t - 1;
  return 1 + (c + 1) * u * u * u + c * u * u;
}

/** Slow out of the pose, slow into the next. Use for camera moves. */
export function easeInOutCubic(value) {
  const t = clamp(value);
  return t < 0.5 ? 4 * t * t * t : 1 - ((-2 * t + 2) ** 3) / 2;
}

export const EASING = {
  smooth,
  smoother,
  cubic: easeOutCubic,
  expo: easeOutExpo,
  back: easeOutBack,
  inOut: easeInOutCubic,
};

/**
 * Position of an underdamped spring released at t = 0 toward 1.
 * Pure in t. It may pass 1, then settle. t is seconds.
 */
export function spring(t, { stiffness = 180, damping = 16, mass = 1 } = {}) {
  if (!(t > 0)) return 0;
  const w0 = Math.sqrt(stiffness / mass);
  const zeta = damping / (2 * Math.sqrt(stiffness * mass));
  if (zeta < 1) {
    const wd = w0 * Math.sqrt(1 - zeta * zeta);
    const decay = Math.exp(-zeta * w0 * t);
    return 1 - decay * (Math.cos(wd * t) + (zeta * w0 / wd) * Math.sin(wd * t));
  }
  const decay = Math.exp(-w0 * t);
  return 1 - decay * (1 + w0 * t);
}

function easingFn(easing) {
  if (typeof easing === "function") return easing;
  return EASING[easing] || easeOutExpo;
}

/**
 * Progress of a change that finishes `lead` seconds before the spoken instant.
 * `when` is the time the word arrives. The returned value can exceed 1 when
 * `easing` is easeOutBack.
 */
export function anticipate(t, when, lead = 0.14, duration = 0.48, easing = easeOutExpo) {
  const end = when - lead;
  return easingFn(easing)(progress(t, end - duration, end));
}

/** Sibling `index` starts `step` seconds after the previous one. */
export function stagger(t, index, start, step = 0.06, duration = 0.4, easing = easeOutBack) {
  const begin = start + index * step;
  return easingFn(easing)(progress(t, begin, begin + duration));
}

/**
 * Blend across a beat boundary. s is 0 on the outgoing picture and 1 on the
 * incoming one. Draw both, and carry shared anchors through `tween`.
 */
export function bridge(t, boundary, duration = 0.5) {
  const s = easeInOutCubic(progress(t, boundary - duration / 2, boundary + duration / 2));
  return { s, from: 1 - s, to: s };
}

/** Interpolate numbers, arrays, and plain objects. Non-numeric leaves switch at s = 0.5. */
export function tween(from, to, s) {
  if (typeof from === "number" && typeof to === "number") return lerp(from, to, s);
  if (Array.isArray(from) && Array.isArray(to)) {
    const count = Math.min(from.length, to.length);
    const out = [];
    for (let i = 0; i < count; i++) out.push(tween(from[i], to[i], s));
    return out;
  }
  if (from && to && typeof from === "object" && typeof to === "object") {
    const out = {};
    for (const key of Object.keys(from)) out[key] = key in to ? tween(from[key], to[key], s) : from[key];
    return out;
  }
  return s < 0.5 ? from : to;
}

/** Small deterministic drift so a held pose does not freeze under the voice. */
export function idle(seed, id, t, amp = 2) {
  return {
    x: noise(seed, id, t, 0) * amp,
    y: noise(seed, id, t, 1) * amp * 0.75,
    turn: noise(seed, id, t, 2) * amp * 0.15,
  };
}

/** Dash pattern that draws a stroke on from 0 to `reveal` (0..1). */
export function strokeReveal(length, reveal) {
  const shown = clamp(reveal);
  const dash = Math.max(length, 0.01);
  return { dasharray: num(dash), dashoffset: num(dash * (1 - shown)) };
}

export function polylineLength(points) {
  let length = 0;
  for (let i = 1; i < points.length; i++) {
    length += Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y);
  }
  return length;
}

/** Point at `fraction` (0..1) along a polyline, by arc length. */
export function pointAlongPolyline(points, fraction) {
  if (!points || !points.length) return { x: 0, y: 0 };
  if (points.length === 1 || !(fraction > 0)) return { x: points[0].x, y: points[0].y };
  const lengths = [];
  let total = 0;
  for (let i = 1; i < points.length; i++) {
    const step = Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y);
    lengths.push(step);
    total += step;
  }
  let remain = clamp(fraction) * total;
  for (let i = 0; i < lengths.length; i++) {
    if (remain <= lengths[i] || i === lengths.length - 1) {
      const s = lengths[i] === 0 ? 0 : Math.min(1, remain / lengths[i]);
      return lerpPoint(points[i], points[i + 1], s);
    }
    remain -= lengths[i];
  }
  const last = points[points.length - 1];
  return { x: last.x, y: last.y };
}

export const TYPE = {
  display: '"Latin Modern Roman", "TeX Gyre Termes", "Noto Serif", Georgia, serif',
  body: '"Latin Modern Sans", "TeX Gyre Heros", Inter, "Segoe UI", sans-serif',
  math: '"Latin Modern Roman", "TeX Gyre Termes", STIX, "Noto Serif", Georgia, serif',
  label: '"Latin Modern Sans", "TeX Gyre Heros", Inter, system-ui, sans-serif',
};

/**
 * Where a beat may put a short phrase. Vary these. pictureOnly has neither,
 * and at least one beat in a video should use it. Do not pin a tracked
 * all-caps title to the top-left of every beat.
 */
export const COMPOSITIONS = {
  pictureOnly: { title: null, caption: null },
  topCenter: {
    title: { x: 640, y: 68, anchor: "middle", size: 30 },
    caption: { x: 640, y: 672, anchor: "middle", size: 22 },
  },
  leftColumn: {
    title: { x: 72, y: 86, anchor: "start", size: 28 },
    caption: { x: 72, y: 656, anchor: "start", size: 22 },
  },
  rightRail: {
    title: { x: 980, y: 140, anchor: "start", size: 26 },
    caption: { x: 72, y: 668, anchor: "start", size: 22 },
  },
  bottomCenter: {
    title: null,
    caption: { x: 640, y: 668, anchor: "middle", size: 24 },
  },
};

export function composition(name) {
  const found = COMPOSITIONS[name];
  if (!found) throw new Error(`Unknown composition: ${name}`);
  return found;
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

/**
 * Keyframes are { t, cx, cy, zoom }.
 * `easing` defaults to smooth. Pass easeInOutCubic for a move that eases
 * out of one framing and into the next. One list should run across beats
 * when the subject is the same object getting closer.
 */
export function cameraFrame(keyframes, t, easing = smooth) {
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
  const easeFn = typeof easing === "function" ? easing : (EASING[easing] || smooth);
  const s = easeFn(progress(t, from.t, to.t));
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
 * A few pixels of drift in screen space, so a held camera is not a frozen frame.
 * `amp` is the on-screen amplitude. Dividing by zoom keeps that amplitude
 * steady while the camera pushes in.
 */
export function cameraDrift(frame, t, seed = 1, amp = 7) {
  const wobble = idle(seed, "camera", t * 0.4, 1);
  const zoom = Math.max(frame.zoom, 0.05);
  return {
    cx: frame.cx + (wobble.x * amp) / zoom,
    cy: frame.cy + (wobble.y * amp) / zoom,
    zoom: frame.zoom * (1 + wobble.turn * 0.004),
  };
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
    bg: "#f4f1ea",
    text: "#1c2430",
    secondary: "#5c6b7a",
    dim: "#8b97a6",
    faint: "#e4e0d6",
    cytoplasm: "#e5f2ea",
    extracellular: "#e7eef6",
    membrane: "#1f6f62",
    membraneTail: "#b7d4c8",
    nucleus: "#f3dd9a",
    nucleic: "#245c73",
    na: "#2a6f97",
    k: "#c48a12",
    atp: "#e36a45",
    phosphate: "#f0d48a",
    pump: "#b45ec4",
    pumpDeep: "#7c3d93",
    channel: "#6d8fd6",
    mitochondrion: "#e08a62",
    mitochondrionStroke: "#8a4b32",
    label: "#1c2430",
    license: "#8a6a32",
    scale: "#3e4c5c",
    negative: "#d4537e",
    panel: "#fffdf8",
    accent: "#e36a45",
    grid: "#e6e0d4",
  },
  software: {
    bg: "#141a1f",
    text: "#f4f1ea",
    secondary: "#b7c3c9",
    accent: "#ff8a5b",
    dim: "#6d7c84",
    muted: "#d5dde0",
    rule: "#2c3840",
    panel: "#1c252c",
    panelStroke: "#3d4e58",
    ink: "#8aa0ab",
    stage: "#243038",
    card: "#1a2329",
    clock: "#1a2329",
    deep: "#10161a",
    done: "#7dcea0",
    waiting: "#3a474f",
  },
  paper: {
    bg: "#f6f1e7",
    text: "#1e2430",
    secondary: "#5c6573",
    dim: "#8b93a0",
    faint: "#e7e1d6",
    accent: "#d4533a",
    blue: "#2a6f97",
    teal: "#1f7a6b",
    gold: "#c48a12",
    green: "#2f7d4f",
    red: "#c23b3b",
    yellow: "#e2b43a",
    grid: "#e4ddd0",
    gridMinor: "#efeae2",
    panel: "#fffaf3",
    ink: "#2a6f97",
    rule: "#e4ddd0",
  },
  dusk: {
    bg: "#141b24",
    text: "#f4efe6",
    secondary: "#b7c2cc",
    dim: "#7e8b98",
    faint: "#243140",
    accent: "#ffb15a",
    blue: "#7ec8e3",
    teal: "#6ddec8",
    gold: "#f0c36a",
    green: "#9dcf8a",
    red: "#ff7d78",
    yellow: "#f2d56b",
    grid: "#243140",
    gridMinor: "#1c2733",
    panel: "#1b2530",
    membrane: "#8fd0c0",
    membraneTail: "#2a5c56",
    na: "#5eb0e5",
    k: "#f0c14a",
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
  x1, y1, x2, y2, color = "#ffffff", width = 2, opacity = 1, dash = null, offset = null,
}) {
  if (opacity <= 0.001) return null;
  return svg(parent, "line", {
    x1: num(x1), y1: num(y1), x2: num(x2), y2: num(y2),
    stroke: color, "stroke-width": width, opacity: num(opacity),
    "stroke-linecap": "round", "stroke-dasharray": dash, "stroke-dashoffset": offset,
  });
}

export function drawCircle(parent, { x, y, r, fill = "#ffffff", stroke = null, width = 0, opacity = 1 }) {
  if (opacity <= 0.001 || !(r > 0)) return null;
  return svg(parent, "circle", {
    cx: num(x), cy: num(y), r: num(r), fill, stroke, "stroke-width": width || null, opacity: num(opacity),
  });
}

export function drawPath(parent, d, {
  color = "#ffffff", width = 2, fill = "none", opacity = 1, dash = null, offset = null,
}) {
  if (!d || opacity <= 0.001) return null;
  return svg(parent, "path", {
    d, fill, stroke: color, "stroke-width": width, opacity: num(opacity),
    "stroke-linecap": "round", "stroke-linejoin": "round",
    "stroke-dasharray": dash, "stroke-dashoffset": offset,
  });
}

export function drawCallout(parent, geometry, {
  color = "#ffffff", size = 16, leader = "#d7dde4", opacity = 1, font = "system-ui, sans-serif", halo = 4,
} = {}) {
  if (!geometry || opacity <= 0.001) return;
  drawLine(parent, { ...geometry.leader, color: leader, width: 1.6, opacity });
  drawCircle(parent, { x: geometry.leader.x1, y: geometry.leader.y1, r: 2.6, fill: leader, opacity });
  drawText(parent, {
    x: geometry.x, y: geometry.y, text: geometry.text, size, color, opacity,
    anchor: geometry.anchor, weight: 650, font, halo,
  });
}

export function drawScaleBar(parent, bar, { x = 1160, y = 78, color = "#ffffff", halo = 3 } = {}) {
  if (!bar || !(bar.px > 0)) return;
  const left = x - bar.px;
  drawLine(parent, { x1: left, y1: y, x2: x, y2: y, color, width: 3 });
  drawLine(parent, { x1: left, y1: y - 6, x2: left, y2: y + 6, color, width: 2 });
  drawLine(parent, { x1: x, y1: y - 6, x2: x, y2: y + 6, color, width: 2 });
  drawText(parent, {
    x: left + bar.px / 2, y: y - 12, text: bar.label, size: 14, color,
    anchor: "middle", weight: 600, font: "system-ui, sans-serif", halo,
  });
}

export function drawLicense(parent, note, { x = 48, y = 700, opacity = 1, color = "#f0d090", halo = 3 } = {}) {
  if (!note) return;
  drawText(parent, {
    x, y, text: note.message, size: 14, color, opacity, weight: 500,
    font: "system-ui, sans-serif", halo,
  });
}

export function drawTimeScale(parent, captionSpec, { x = 48, y = 86, color = "#d7e2ea", halo = 3 } = {}) {
  if (!captionSpec) return;
  drawText(parent, {
    x, y, text: captionSpec.text, size: 15, color, weight: 600,
    font: "system-ui, sans-serif", halo,
  });
}
