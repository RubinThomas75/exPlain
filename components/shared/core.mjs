/**
 * Shared scene primitives for every exPlain domain.
 *
 * Seek rule: every value is a pure function of t, the arguments, and an
 * explicit seed. Do not sample a random generator, read the clock, or
 * accumulate dt. The same (seed, id, t) must redraw the same frame.
 *
 * Motion and color follow 3Blue1Brown's manim (manimlib): the smooth rate
 * function, Write / Create / DrawBorderThenFill timings, and the manim
 * color constants. The camera stays locked unless a scene passes explicit
 * keyframes. idle() and cameraDrift() are disabled and return no motion.
 */
import { FONT_FACE } from "./fonts.mjs";

export function clamp(value, lo = 0, hi = 1) {
  return Math.max(lo, Math.min(hi, value));
}

/** Linear 0..1 between start and end. 0 before start, 1 after end. */
export function progress(t, start, end) {
  if (!(end > start)) return t >= start ? 1 : 0;
  return clamp((t - start) / (end - start));
}

/**
 * manimlib `smooth`: zero first and second derivatives at 0 and 1.
 * Equivalent to bezier([0, 0, 0, 1, 1, 1]). This is the default rate.
 */
export function smooth(value) {
  const t = clamp(value);
  const s = 1 - t;
  return (t ** 3) * (10 * s * s + 5 * s * t + t * t);
}

/** manimlib `linear`. */
export function linear(value) {
  return clamp(value);
}

/** Polynomial smoothstep, kept for callers that want the cubic, not manim's smooth. */
export function smoothstep(value) {
  const t = clamp(value);
  return t * t * (3 - 2 * t);
}

/** Perlin smootherstep. */
export function smoother(value) {
  const t = clamp(value);
  return t * t * t * (t * (t * 6 - 15) + 10);
}

/** manimlib `double_smooth`, the DrawBorderThenFill rate function. */
export function doubleSmooth(value) {
  const t = clamp(value);
  if (t < 0.5) return 0.5 * smooth(2 * t);
  return 0.5 * (1 + smooth(2 * t - 1));
}

/** manimlib `there_and_back`. Indicate uses this. */
export function thereAndBack(value) {
  const t = clamp(value);
  const next = t < 0.5 ? 2 * t : 2 * (1 - t);
  return smooth(next);
}

/** manimlib `there_and_back_with_pause`. pauseRatio defaults to 1/3. */
export function thereAndBackWithPause(value, pauseRatio = 1 / 3) {
  const t = clamp(value);
  const a = 2 / (1 - pauseRatio);
  if (t < 0.5 - pauseRatio / 2) return smooth(clamp(a * t));
  if (t < 0.5 + pauseRatio / 2) return 1;
  return smooth(clamp(a - a * t));
}

/** manimlib `rush_into` / `rush_from`. */
export function rushInto(value) {
  return 2 * smooth(0.5 * clamp(value));
}

export function rushFrom(value) {
  return 2 * smooth(0.5 * (clamp(value) + 1)) - 1;
}

/** Ease-in-out sine. PlotCurve uses a 2 second run of this. */
export function easeInOutSine(value) {
  const t = clamp(value);
  return -(Math.cos(Math.PI * t) - 1) / 2;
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
  linear,
  smoothstep,
  smoother,
  doubleSmooth,
  thereAndBack,
  rushInto,
  rushFrom,
  easeInOutSine,
  cubic: easeOutCubic,
  expo: easeOutExpo,
  back: easeOutBack,
  inOut: easeInOutCubic,
};

/**
 * Timings taken from manimlib. Write is 1s for a short family and 2s otherwise.
 * DrawBorderThenFill is 2s. LaggedStart's lag ratio is 0.05. Indicate is 1s.
 */
export const MANIM_TIMING = {
  animation: 1,
  writeShort: 1,
  writeLong: 2,
  writeFamilyCutoff: 15,
  drawBorderThenFill: 2,
  drawBorderStroke: 2,
  laggedStart: 0.05,
  indicate: 1,
  indicateScale: 1.2,
  replacement: 1.5,
  create: 1.2,
  fade: 1,
  hold: 1.5,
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
  return EASING[easing] || smooth;
}

/**
 * Progress of a change that finishes `lead` seconds before the spoken instant.
 * `when` is the time the word arrives. The returned value can exceed 1 when
 * `easing` is easeOutBack.
 */
export function anticipate(t, when, lead = 0.14, duration = 0.48, easing = smooth) {
  const end = when - lead;
  return easingFn(easing)(progress(t, end - duration, end));
}

/** Sibling `index` starts `step` seconds after the previous one. */
export function stagger(t, index, start, step = 0.06, duration = 0.4, easing = smooth) {
  const begin = start + index * step;
  return easingFn(easing)(progress(t, begin, begin + duration));
}

/**
 * Blend across a beat boundary. s is 0 on the outgoing picture and 1 on the
 * incoming one. Draw both, and carry shared anchors through `tween`.
 */
export function bridge(t, boundary, duration = 0.5) {
  const s = smooth(progress(t, boundary - duration / 2, boundary + duration / 2));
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

/**
 * Disabled. A held pose stays still. The arguments are accepted so older
 * scenes keep parsing, and the return is always zero.
 */
export function idle(_seed, _id, _t, _amp) {
  return { x: 0, y: 0, turn: 0 };
}

/** Dash pattern that draws a stroke on from 0 to `reveal` (0..1). */
/** Draw a stroke from its start. A single dasharray number would also paint the far end. */
export function strokeReveal(length, reveal) {
  const shown = clamp(reveal);
  const dash = Math.max(length, 0.01);
  return { dasharray: `${num(dash * shown)} ${num(dash)}`, dashoffset: "0.00" };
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
  display: '"KaTeX_Main", "Computer Modern", "Latin Modern Roman", serif',
  body: '"KaTeX_Main", "Computer Modern", "Latin Modern Roman", serif',
  math: '"KaTeX_Main", "Computer Modern", "Latin Modern Roman", serif',
  mathItalic: '"KaTeX_Math", "KaTeX_Main", "Computer Modern", serif',
  label: '"KaTeX_Main", "Computer Modern", "Latin Modern Roman", serif',
  sans: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  mono: 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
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

/** A frame that does not move. The default camera. */
export function lockedCamera(cx = 640, cy = 360, zoom = 1) {
  return { cx, cy, zoom };
}

/**
 * Disabled. Returns the keyframed camera unchanged. A scene that wants a
 * move passes keyframes to cameraFrame. It does not add noise.
 */
export function cameraDrift(frame) {
  return { cx: frame.cx, cy: frame.cy, zoom: frame.zoom };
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

/**
 * manimlib default_config.yml colors. Names are the manim constants.
 * Background is #000000, which is what the gradient-descent and entropy
 * films use. manimgl's later default of #333333 is not this palette.
 * Hue encodes sign (blue positive, red negative). Green is a good or
 * low value. Yellow is attention. Opacity encodes magnitude.
 */
export const MANIM_COLORS = {
  BLUE_E: "#1C758A",
  BLUE_D: "#29ABCA",
  BLUE_C: "#58C4DD",
  BLUE_B: "#9CDCEB",
  BLUE_A: "#C7E9F1",
  TEAL_E: "#49A88F",
  TEAL_D: "#55C1A7",
  TEAL_C: "#5CD0B3",
  TEAL_B: "#76DDC0",
  TEAL_A: "#ACEAD7",
  GREEN_E: "#699C52",
  GREEN_D: "#77B05D",
  GREEN_C: "#83C167",
  GREEN_B: "#A6CF8C",
  GREEN_A: "#C9E2AE",
  YELLOW_E: "#E8C11C",
  YELLOW_D: "#F4D345",
  YELLOW_C: "#FFFF00",
  YELLOW_B: "#FFEA94",
  YELLOW_A: "#FFF1B6",
  GOLD_E: "#C78D46",
  GOLD_D: "#E1A158",
  GOLD_C: "#F0AC5F",
  GOLD_B: "#F9B775",
  GOLD_A: "#F7C797",
  RED_E: "#CF5044",
  RED_D: "#E65A4C",
  RED_C: "#FC6255",
  RED_B: "#FF8080",
  RED_A: "#F7A1A3",
  MAROON_C: "#C55F73",
  PURPLE_C: "#9A72AC",
  GREY_E: "#222222",
  GREY_D: "#444444",
  GREY_C: "#888888",
  GREY_B: "#BBBBBB",
  GREY_A: "#DDDDDD",
  WHITE: "#FFFFFF",
  BLACK: "#000000",
  ORANGE: "#FF862F",
  PINK: "#D147BD",
};

/** 1280×720 is manim's medium resolution. Stroke widths are manim's pixel widths at 1080p, scaled by 720/1080. */
export const STAGE = { width: 1280, height: 720, frameHeight: 8, referenceHeight: 1080 };

export function manimStroke(width = 4) {
  return width * (STAGE.height / STAGE.referenceHeight);
}

export const STROKE = {
  default: manimStroke(4),
  curve: 2.5,
  axis: manimStroke(2),
  grid: manimStroke(1),
  hairline: manimStroke(1),
  outline: manimStroke(3),
  brace: manimStroke(2),
};

export const PALETTES = {
  manim: {
    bg: MANIM_COLORS.BLACK,
    text: MANIM_COLORS.WHITE,
    secondary: MANIM_COLORS.GREY_A,
    dim: MANIM_COLORS.GREY_C,
    faint: MANIM_COLORS.GREY_D,
    light: MANIM_COLORS.GREY_B,
    blue: MANIM_COLORS.BLUE_C,
    blueD: MANIM_COLORS.BLUE_D,
    red: MANIM_COLORS.RED_C,
    green: MANIM_COLORS.GREEN_C,
    yellow: MANIM_COLORS.YELLOW_C,
    gold: MANIM_COLORS.GOLD_C,
    teal: MANIM_COLORS.TEAL_C,
    orange: MANIM_COLORS.ORANGE,
    purple: MANIM_COLORS.PURPLE_C,
    grid: "#888888",
    gridMinor: "#444444",
    panel: MANIM_COLORS.BLACK,
    accent: MANIM_COLORS.YELLOW_C,
    positive: MANIM_COLORS.BLUE_C,
    negative: MANIM_COLORS.RED_C,
    good: MANIM_COLORS.GREEN_C,
    bad: MANIM_COLORS.RED_C,
    attention: MANIM_COLORS.YELLOW_C,
    // Domain roles, mapped onto the same constants so a biology or software
    // scene can use the default palette without inventing a second set.
    extracellular: MANIM_COLORS.BLACK,
    cytoplasm: MANIM_COLORS.BLACK,
    membrane: MANIM_COLORS.WHITE,
    membraneTail: MANIM_COLORS.GREY_C,
    nucleus: MANIM_COLORS.BLUE_C,
    nucleic: MANIM_COLORS.BLUE_C,
    na: MANIM_COLORS.BLUE_C,
    k: MANIM_COLORS.GOLD_C,
    atp: MANIM_COLORS.RED_C,
    phosphate: MANIM_COLORS.YELLOW_C,
    pump: MANIM_COLORS.PURPLE_C,
    pumpDeep: "#715582",
    channel: MANIM_COLORS.GREY_B,
    mitochondrion: MANIM_COLORS.RED_C,
    mitochondrionStroke: MANIM_COLORS.RED_E,
    label: MANIM_COLORS.WHITE,
    license: MANIM_COLORS.GREY_B,
    scale: MANIM_COLORS.GREY_A,
    panelStroke: MANIM_COLORS.GREY_B,
    ink: MANIM_COLORS.GREY_A,
    stage: MANIM_COLORS.GREY_D,
    card: MANIM_COLORS.BLACK,
    clock: MANIM_COLORS.BLACK,
    deep: MANIM_COLORS.BLACK,
    done: MANIM_COLORS.GREY_B,
    waiting: MANIM_COLORS.GREY_D,
    muted: MANIM_COLORS.GREY_A,
    rule: MANIM_COLORS.GREY_D,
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
  product: {
    bg: "#f4f7fa",
    text: "#18202c",
    secondary: "#667085",
    dim: "#98a2b3",
    faint: "#e4e9f0",
    light: "#cbd5e1",
    accent: "#1261e6",
    accentSoft: "#e8f0fe",
    blue: "#1261e6",
    blueD: "#0b4fc4",
    teal: "#0f766e",
    green: "#1f9d68",
    good: "#1f9d68",
    goodSoft: "#e5f6ee",
    orange: "#f05a28",
    warm: "#f05a28",
    warmSoft: "#fdece7",
    red: "#dc2626",
    bad: "#dc2626",
    negative: "#dc2626",
    positive: "#1261e6",
    yellow: "#eab308",
    gold: "#d97706",
    attention: "#eab308",
    purple: "#6d28d9",
    panel: "#ffffff",
    card: "#ffffff",
    zone: "#eaf0f6",
    stage: "#eaf0f6",
    panelStroke: "#dbe2ea",
    rule: "#dbe2ea",
    grid: "#dce3ec",
    gridMinor: "#edf2f7",
    ink: "#344054",
    label: "#18202c",
    muted: "#475467",
    done: "#1f9d68",
    waiting: "#cbd5e1",
    clock: "#ffffff",
    deep: "#18202c",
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

let fontsReady = false;

/** Inject Computer Modern once. Safe to call from every seek, and a no-op under Node. */
export function installFonts() {
  if (fontsReady || typeof document === "undefined") return;
  fontsReady = true;
  const style = document.createElement("style");
  style.setAttribute("data-explain-fonts", "computer-modern");
  style.textContent = FONT_FACE;
  (document.head || document.documentElement).append(style);
}

export function drawText(parent, {
  x, y, text, size = 18, color = "#ffffff", anchor = "start", weight = 400,
  font = TYPE.math, opacity = 1, tracking = 0, halo = 0, italic = false,
}) {
  if (opacity <= 0.001 || text == null || text === "") return null;
  installFonts();
  const el = svg(parent, "text", {
    x: num(x),
    y: num(y),
    fill: color,
    opacity: num(Math.max(0, opacity)),
    "font-size": num(size),
    "font-family": font,
    "font-weight": weight,
    "font-style": italic ? "italic" : null,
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
    "shape-rendering": "geometricPrecision",
    "stroke-dasharray": dash, "stroke-dashoffset": offset,
  });
}

export function drawCallout(parent, geometry, {
  color = "#ffffff", size = 16, leader = "#d7dde4", opacity = 1, font = TYPE.label, halo = 0,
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

export function drawTimeScale(parent, captionSpec, { x = 48, y = 86, color = "#d7e2ea", halo = 0 } = {}) {
  if (!captionSpec) return;
  drawText(parent, {
    x, y, text: captionSpec.text, size: 15, color, weight: 600,
    font: TYPE.label, halo,
  });
}

/** Alpha of one animation. Default rate is manim's smooth, default run is 1 second. */
export function play(t, start, runTime = MANIM_TIMING.animation, rateFunc = smooth) {
  if (!(runTime > 0)) return t >= start ? 1 : 0;
  return rateFunc(progress(t, start, start + runTime));
}

/**
 * manim submobject lag. full_length = (n - 1) * lagRatio + 1,
 * sub-alpha = clip(alpha * full_length - index * lagRatio, 0, 1).
 */
export function subAlpha(alpha, index, count, lagRatio) {
  const n = Math.max(count, 1);
  const full = (n - 1) * lagRatio + 1;
  return clamp(alpha * full - index * lagRatio);
}

/**
 * LaggedStart. Child i starts lagRatio of the way through the previous child's run.
 * manim's default lag ratio is 0.05.
 */
export function laggedStart(t, index, start, runTime = 1, lagRatio = MANIM_TIMING.laggedStart, rateFunc = smooth) {
  return play(t, start + index * runTime * lagRatio, runTime, rateFunc);
}

/**
 * DrawBorderThenFill. First half draws the border, second half fades the fill in.
 * runTime defaults to 2, and the rate function is double_smooth, matching manimlib.
 */
export function drawBorderThenFill(t, start, runTime = MANIM_TIMING.drawBorderThenFill) {
  const alpha = play(t, start, runTime, doubleSmooth);
  if (alpha <= 0) return { reveal: 0, fill: 0, alpha };
  if (alpha < 0.5) return { reveal: alpha * 2, fill: 0, alpha };
  return { reveal: 1, fill: (alpha - 0.5) * 2, alpha };
}

/**
 * Write, for one glyph in a family of `count`.
 * manimlib Write uses a linear rate, lag_ratio min(4/(n+1), 0.2),
 * and run_time 1 when the family has fewer than 15 members, else 2.
 * Each glyph then does the border-then-fill split on its own sub-alpha.
 */
export function writeGlyph(t, index, count, start, runTime = null) {
  const n = Math.max(count, 1);
  const span = runTime == null ? (n < MANIM_TIMING.writeFamilyCutoff ? MANIM_TIMING.writeShort : MANIM_TIMING.writeLong) : runTime;
  const lagRatio = Math.min(4 / (n + 1), 0.2);
  const alpha = linear(progress(t, start, start + span));
  const sub = subAlpha(alpha, index, n, lagRatio);
  if (sub <= 0) return { reveal: 0, fill: 0, opacity: 0 };
  if (sub < 0.5) return { reveal: sub * 2, fill: 0, opacity: 1 };
  return { reveal: 1, fill: (sub - 0.5) * 2, opacity: 1 };
}

/** Indicate: scale toward 1.2 and a mix toward yellow, with there_and_back, over 1 second. */
export function indicate(t, start, runTime = MANIM_TIMING.indicate) {
  const mix = thereAndBack(progress(t, start, start + runTime));
  return { mix, scale: 1 + (MANIM_TIMING.indicateScale - 1) * mix };
}

/** FadeIn opacity. shift is how far the object still has to travel, in pixels. */
export function fadeIn(t, start, runTime = MANIM_TIMING.fade, shift = 0) {
  const s = play(t, start, runTime, smooth);
  return { opacity: s, shift: (1 - s) * shift };
}

export function fadeOut(t, start, runTime = MANIM_TIMING.fade) {
  return 1 - play(t, start, runTime, smooth);
}

/**
 * One tracker value, and the shapes derived from it.
 * `bindings` maps a name to a function of the number. Bar height and pie
 * angle are the usual pair: they cannot drift apart because they share `value`.
 */
export function bindValue(value, bindings = {}) {
  const out = { value };
  for (const [name, fn] of Object.entries(bindings)) out[name] = fn(value);
  return out;
}

export function barFromValue(value, { max = 1, length = 220 } = {}) {
  const fraction = max === 0 ? 0 : value / max;
  return { fraction, length: fraction * length };
}

export function pieFromValue(value, { max = 1 } = {}) {
  const fraction = clamp(max === 0 ? 0 : value / max);
  return { fraction, angle: fraction * Math.PI * 2 };
}

/** Wedge from 12 o'clock, clockwise, for a fraction of the disk. */
export function pieWedgePath(cx, cy, r, fraction) {
  const f = clamp(fraction);
  if (!(r > 0) || f <= 0.001) return "";
  if (f >= 0.999) {
    return `M ${num(cx)} ${num(cy - r)} A ${num(r)} ${num(r)} 0 1 1 ${num(cx - 0.01)} ${num(cy - r)} Z`;
  }
  const a0 = -Math.PI / 2;
  const a1 = a0 + f * Math.PI * 2;
  const large = f > 0.5 ? 1 : 0;
  const x0 = cx + Math.cos(a0) * r;
  const y0 = cy + Math.sin(a0) * r;
  const x1 = cx + Math.cos(a1) * r;
  const y1 = cy + Math.sin(a1) * r;
  return `M ${num(cx)} ${num(cy)} L ${num(x0)} ${num(y0)} A ${num(r)} ${num(r)} 0 ${large} 1 ${num(x1)} ${num(y1)} Z`;
}

/** Hue is the sign. Opacity is the magnitude. Blue positive, red negative. */
export function signedInk(value, { scale = 1, positive = MANIM_COLORS.BLUE_C, negative = MANIM_COLORS.RED_C, neutral = MANIM_COLORS.WHITE } = {}) {
  const magnitude = Math.abs(value) / Math.max(Math.abs(scale), 1e-9);
  const color = value > 1e-9 ? positive : value < -1e-9 ? negative : neutral;
  return { color, opacity: clamp(magnitude), magnitude };
}

/** Green at or below the threshold, red above it. A 0.5s tween is the caller's play(). */
export function valueInk(value, { threshold = 0, good = MANIM_COLORS.GREEN_C, bad = MANIM_COLORS.RED_C } = {}) {
  return { color: value <= threshold ? good : bad };
}

export function magnitudeOpacity(value, scale = 1) {
  return clamp(Math.abs(value) / Math.max(Math.abs(scale), 1e-9));
}

/**
 * ReplacementTransform of a row-major grid into a column. Alpha is the
 * caller's eased progress (1.5s of smooth is the gradient-descent unroll).
 */
export function gridUnroll(index, cols, gridOrigin, columnOrigin, cell, alpha) {
  const row = Math.floor(index / cols);
  const col = index % cols;
  const s = clamp(alpha);
  return {
    x: lerp(gridOrigin.x + col * cell, columnOrigin.x, s),
    y: lerp(gridOrigin.y + row * cell, columnOrigin.y + index * cell, s),
  };
}

/** Dim everything that is not the focus. Pair with an explicit camera keyframe only when the beat needs a zoom. */
export function isolateNode(t, start, runTime = 2) {
  const s = play(t, start, runTime, smooth);
  return { focus: 1, other: lerp(1, 0.15, s), write: s };
}

/** Layer fills, each 1.5s, the next layer 0.5s later. */
export function layerCascade(t, index, start, { runTime = 1.5, stagger = 0.5 } = {}) {
  return play(t, start + index * stagger, runTime, smooth);
}

/** ShowCreation of a box, then an Indicate flash. Together they last `runTime` (default 1s). */
export function targetHighlight(t, start, runTime = 1) {
  const reveal = play(t, start, runTime * 0.45, smooth);
  const flash = thereAndBack(progress(t, start + runTime * 0.35, start + runTime));
  return { reveal, flash, scale: 1 + 0.08 * flash };
}

/** Yellow rectangle drawing on. 0.5s, ease-out cubic. */
export function boxHighlight(t, start, runTime = 0.5) {
  return easeOutCubic(progress(t, start, start + runTime));
}

/** Brace draws, then rows fade in 0.15s apart. */
export function bracedListReveal(t, index, start, { braceTime = 0.7, stagger = 0.15, fade = 0.45 } = {}) {
  return {
    brace: play(t, start, braceTime, linear),
    row: play(t, start + braceTime * 0.55 + index * stagger, fade, smooth),
  };
}

/**
 * Diagram shifts left, summary panel fades in from the right.
 * FadeIn(shift=LEFT): the panel starts to the right of its rest place.
 */
export function panelSlide(t, start, runTime = 1.5, shift = 320) {
  const s = play(t, start, runTime, smooth);
  return { s, diagramDx: -shift * s, panelOpacity: s, panelDx: (1 - s) * 80 };
}

/** Optional audience mark. Starts below its rest point and rises. */
export function characterPop(t, start, runTime = 0.5, rise = 28) {
  const s = play(t, start, runTime, smooth);
  return { opacity: s, dy: (1 - s) * rise };
}

/**
 * Discrete recolor of a weight. The step is seeded, so a seek repeats it.
 * It changes color only. It does not move the stroke.
 */
export function trainingFlicker(seed, id, t, period = 0.15) {
  const step = Math.max(0, Math.floor(t / Math.max(period, 0.04)));
  const spin = unitHash(seed, id, step);
  const sign = spin < 0.5 ? 1 : -1;
  const mag = 0.35 + unitHash(seed, id, step + 17) * 0.65;
  return signedInk(sign * mag);
}

/**
 * Shrink a box and park it in a corner. s = 0 is the original place and scale.
 * Apply translate(cx, cy) scale(scale) translate(-box.cx, -box.cy).
 */
export function cornerStow(t, start, box, {
  runTime = 1.2, scale = 0.45, corner = "bottomLeft",
  frameWidth = STAGE.width, frameHeight = STAGE.height, margin = 48,
} = {}) {
  const s = easeInOutCubic(progress(t, start, start + runTime));
  const next = lerp(1, scale, s);
  const halfW = (box.w * scale) / 2;
  const halfH = (box.h * scale) / 2;
  const parked = {
    bottomLeft: { x: margin + halfW, y: frameHeight - margin - halfH },
    bottomRight: { x: frameWidth - margin - halfW, y: frameHeight - margin - halfH },
    topLeft: { x: margin + halfW, y: margin + halfH },
    topRight: { x: frameWidth - margin - halfW, y: margin + halfH },
  }[corner] || { x: margin + halfW, y: frameHeight - margin - halfH };
  return {
    s,
    scale: next,
    cx: lerp(box.cx, parked.x, s),
    cy: lerp(box.cy, parked.y, s),
  };
}

export function cornerStowTransform(stow, box) {
  return `translate(${num(stow.cx)} ${num(stow.cy)}) scale(${num(stow.scale)}) translate(${num(-box.cx)} ${num(-box.cy)})`;
}

/** Bar growth pinned to its base. The returned alpha multiplies the full length. */
export function proportionalGrow(t, start, runTime = 1.5, rateFunc = smooth) {
  return play(t, start, runTime, rateFunc);
}

/** LaggedStart of bars growing from the baseline. lag ratio 0.05. */
export function dataCascade(t, index, start, runTime = 0.7, lagRatio = 0.05) {
  return laggedStart(t, index, start, runTime, lagRatio, smooth);
}

/** A letter settles into a slot. A gentle overshoot, not a wobble. */
export function typingDrop(t, start, runTime = 0.4, drop = 16) {
  const raw = easeOutBack(progress(t, start, start + runTime), 1.15);
  return {
    opacity: clamp(progress(t, start, start + runTime * 0.45)),
    dy: (1 - raw) * drop,
  };
}

/** Compress along x and hold. amount is the final scaleX. */
export function squishSqueeze(t, start, runTime = 1, amount = 0.35) {
  const s = play(t, start, runTime, smooth);
  return { scaleX: lerp(1, amount, s), scaleY: 1 };
}

function formatTick(value) {
  const rounded = Math.round(value * 1000) / 1000;
  if (Object.is(rounded, -0) || rounded === 0) return "0";
  return String(rounded);
}

/**
 * The one axes transform. Ticks, curves, areas, and tracers all use `c2p`.
 * Every domain plots through this frame. Do not invent a second mapping.
 */
export function axesGeometry({
  origin = { x: 160, y: 500 },
  xRange = [-1, 4],
  yRange = [-1, 8],
  xLength = 520,
  yLength = 360,
  xStep = 1,
  yStep = 1,
  minorEvery = 0,
} = {}) {
  const [x0, x1] = xRange;
  const [y0, y1] = yRange;
  function c2p(x, y) {
    return {
      x: origin.x + ((x - x0) / (x1 - x0)) * xLength,
      y: origin.y - ((y - y0) / (y1 - y0)) * yLength,
    };
  }
  function p2c(px, py) {
    return {
      x: x0 + ((px - origin.x) / xLength) * (x1 - x0),
      y: y0 + ((origin.y - py) / yLength) * (y1 - y0),
    };
  }
  const axisX = clamp(0, x0, x1);
  const axisY = clamp(0, y0, y1);
  const ticks = [];
  const grid = [];
  function addGrid(value, step, axis) {
    const minor = Math.abs(value / step - Math.round(value / step)) > 1e-6;
    if (axis === "x") {
      const top = c2p(value, y1);
      const bot = c2p(value, y0);
      const at = c2p(value, axisY);
      grid.push({ x1: top.x, y1: top.y, x2: bot.x, y2: bot.y, minor });
      if (!minor && Math.abs(value) > 1e-6) {
        ticks.push({
          x1: at.x, y1: at.y - 6, x2: at.x, y2: at.y + 6,
          label: formatTick(value), lx: at.x, ly: at.y + 22, anchor: "middle",
        });
      }
    } else {
      const left = c2p(x0, value);
      const right = c2p(x1, value);
      const at = c2p(axisX, value);
      grid.push({ x1: left.x, y1: left.y, x2: right.x, y2: right.y, minor });
      if (!minor && Math.abs(value) > 1e-6) {
        ticks.push({
          x1: at.x - 6, y1: at.y, x2: at.x + 6, y2: at.y,
          label: formatTick(value), lx: at.x - 12, ly: at.y + 5, anchor: "end",
        });
      }
    }
  }
  const xStride = minorEvery > 0 ? xStep / minorEvery : xStep;
  const yStride = minorEvery > 0 ? yStep / minorEvery : yStep;
  if (!(xStride > 0) || !(yStride > 0)) throw new Error("Axis steps must be positive.");
  for (let x = Math.ceil(x0 / xStride - 1e-9) * xStride; x <= x1 + 1e-9; x += xStride) addGrid(x, xStep, "x");
  for (let y = Math.ceil(y0 / yStride - 1e-9) * yStride; y <= y1 + 1e-9; y += yStride) addGrid(y, yStep, "y");
  const xAxis = segmentOf(c2p(x0, axisY), c2p(x1, axisY));
  const yAxis = segmentOf(c2p(axisX, y0), c2p(axisX, y1));
  return { c2p, p2c, ticks, grid, xAxis, yAxis, origin, xRange, yRange };
}

function segmentOf(from, to) {
  return { x1: from.x, y1: from.y, x2: to.x, y2: to.y };
}

/** Axes and grid first. `reveal` is 0..1 along the axis strokes (Create), labels follow. */
export function drawAxes(parent, geom, {
  opacity = 1, reveal = 1, axis = "#FFFFFF", grid = "#888888", gridMinor = "#444444", label = "#FFFFFF",
} = {}) {
  if (opacity <= 0.001 || !geom) return;
  const shown = clamp(reveal);
  for (const line of geom.grid) {
    const span = Math.hypot(line.x2 - line.x1, line.y2 - line.y1);
    const dash = strokeReveal(span, shown);
    drawLine(parent, {
      ...line,
      color: line.minor ? gridMinor : grid,
      width: line.minor ? STROKE.grid : STROKE.hairline,
      opacity: opacity * (line.minor ? 0.45 : 0.7),
      dash: dash.dasharray,
      offset: dash.dashoffset,
    });
  }
  for (const axisLine of [geom.xAxis, geom.yAxis]) {
    const span = Math.hypot(axisLine.x2 - axisLine.x1, axisLine.y2 - axisLine.y1);
    const dash = strokeReveal(span, shown);
    drawLine(parent, { ...axisLine, color: axis, width: STROKE.axis, opacity, dash: dash.dasharray, offset: dash.dashoffset });
  }
  if (shown > 0.82) {
    const labelOpacity = opacity * clamp((shown - 0.82) / 0.18);
    for (const tick of geom.ticks) {
      drawLine(parent, { x1: tick.x1, y1: tick.y1, x2: tick.x2, y2: tick.y2, color: axis, width: STROKE.axis, opacity: labelOpacity });
      drawText(parent, {
        x: tick.lx, y: tick.ly, text: tick.label, size: 20, color: label,
        anchor: tick.anchor, opacity: labelOpacity, halo: 0, font: TYPE.math,
      });
    }
  }
}

/** Create for a plot. Duration is clamped to the 1.5–2.5s manim range. Rate is smooth. */
export function plotReveal(t, start, duration = 2) {
  const span = Math.min(2.5, Math.max(1.5, duration));
  return play(t, start, span, smooth);
}

export function axesReveal(t, start, duration = 1.2) {
  return play(t, start, duration, smooth);
}

function safeValue(fn, x) {
  try {
    const y = fn(x);
    return Number.isFinite(y) ? y : null;
  } catch {
    return null;
  }
}

function dedupePoints(points) {
  const out = [];
  for (const point of points) {
    const prev = out[out.length - 1];
    if (prev && Math.abs(prev.mathX - point.mathX) < 1e-9) continue;
    out.push(point);
  }
  return out;
}

/**
 * Adaptive samples of f. High curvature is subdivided until the chord is
 * within `tolerance` pixels of the curve. Non-finite values and asymptotes
 * that leave the frame split the path so the stroke never bridges the gap.
 */
export function sampleFunction(fn, domain, c2p, yRange, tolerance = 0.75) {
  const [a, b] = domain;
  if (!(b > a) || typeof fn !== "function" || typeof c2p !== "function") return [];
  const [yLo, yHi] = yRange;
  const span = Math.max(Math.abs(yHi - yLo), 1e-6);
  const jump = span * 2.5;
  const pieces = [];
  let current = [];

  function accept(x) {
    const y = safeValue(fn, x);
    if (y == null || y < yLo - span * 1.5 || y > yHi + span * 1.5) {
      if (current.length > 1) pieces.push(dedupePoints(current));
      current = [];
      return;
    }
    const p = c2p(x, y);
    if (!Number.isFinite(p.x) || !Number.isFinite(p.y)) {
      if (current.length > 1) pieces.push(dedupePoints(current));
      current = [];
      return;
    }
    const point = { x: p.x, y: p.y, mathX: x, mathY: y };
    if (current.length && Math.abs(y - current[current.length - 1].mathY) > jump) {
      if (current.length > 1) pieces.push(dedupePoints(current));
      current = [];
    }
    current.push(point);
  }

  function refine(xL, xR, depth) {
    const minDx = (b - a) / 512;
    const yL = safeValue(fn, xL);
    const yR = safeValue(fn, xR);
    const xM = (xL + xR) / 2;
    const yM = safeValue(fn, xM);
    if (depth < 14 && xR - xL > minDx) {
      const broken = yL == null || yR == null || yM == null || Math.abs((yR ?? 0) - (yL ?? 0)) > jump;
      let pixel = 0;
      if (!broken && yL != null && yR != null && yM != null) {
        const pL = c2p(xL, yL);
        const pR = c2p(xR, yR);
        const pM = c2p(xM, yM);
        pixel = Math.hypot(pM.x - (pL.x + pR.x) / 2, pM.y - (pL.y + pR.y) / 2);
      }
      if (broken || pixel > tolerance) {
        refine(xL, xM, depth + 1);
        refine(xM, xR, depth + 1);
        return;
      }
    }
    accept(xL);
    accept(xR);
  }

  const slices = 16;
  for (let i = 0; i < slices; i++) {
    refine(a + (b - a) * (i / slices), a + (b - a) * ((i + 1) / slices), 0);
  }
  if (current.length > 1) pieces.push(dedupePoints(current));
  return pieces.filter(piece => piece.length > 1);
}

/** Prefix of a polyline by fraction of arc length, not by parameter x. */
export function partialByArcLength(points, fraction) {
  if (!points || !points.length) return [];
  if (fraction <= 0) return [points[0]];
  if (fraction >= 1) return points.slice();
  let total = 0;
  const steps = [];
  for (let i = 1; i < points.length; i++) {
    const step = Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y);
    steps.push(step);
    total += step;
  }
  let remain = fraction * total;
  const out = [points[0]];
  for (let i = 0; i < steps.length; i++) {
    if (remain <= steps[i] || i === steps.length - 1) {
      const s = steps[i] === 0 ? 0 : Math.min(1, remain / steps[i]);
      const from = points[i];
      const to = points[i + 1];
      out.push({
        x: lerp(from.x, to.x, s),
        y: lerp(from.y, to.y, s),
        mathX: from.mathX == null || to.mathX == null ? from.mathX : lerp(from.mathX, to.mathX, s),
        mathY: from.mathY == null || to.mathY == null ? from.mathY : lerp(from.mathY, to.mathY, s),
      });
      return out;
    }
    remain -= steps[i];
    out.push(points[i + 1]);
  }
  return out;
}

/**
 * Plot f through the axes transform.
 * `reveal` is 0..1 of arc length, already eased (see plotReveal).
 * The stroke is STROKE.curve (2.5px). Pass the same axes the ticks use.
 */
export function plotFunction(axes, fn, {
  domain,
  reveal = 1,
  color = MANIM_COLORS.BLUE_C,
  width = STROKE.curve,
  tolerance = 0.75,
} = {}) {
  const xDomain = domain || (axes && axes.xRange);
  const yRange = (axes && axes.yRange) || [-1e6, 1e6];
  const c2p = axes && axes.c2p;
  const pieces = sampleFunction(fn, xDomain, c2p, yRange, tolerance).map(points => ({
    points,
    length: polylineLength(points),
  }));
  const total = pieces.reduce((sum, piece) => sum + piece.length, 0);
  let budget = clamp(reveal) * total;
  const shown = [];
  for (const piece of pieces) {
    if (budget <= 1e-6) break;
    if (budget >= piece.length - 1e-6) {
      shown.push(piece.points);
      budget -= piece.length;
    } else {
      shown.push(partialByArcLength(piece.points, piece.length ? budget / piece.length : 0));
      budget = 0;
    }
  }
  const last = shown.length ? shown[shown.length - 1] : null;
  const tracer = last && last.length ? last[last.length - 1] : null;
  return {
    pieces,
    shown,
    points: shown.flat(),
    d: shown.map(points => polylinePath(points)).filter(Boolean).join(" "),
    tracer,
    length: total,
    color,
    width,
    domain: xDomain,
  };
}

export function drawPlot(parent, plot, { opacity = 1, color, width } = {}) {
  if (!plot || opacity <= 0.001) return;
  drawPath(parent, plot.d, {
    color: color || plot.color,
    width: width || plot.width || STROKE.curve,
    opacity,
  });
}

/** Leading dot, and an optional Computer Modern readout of the math coordinates. */
export function drawTracer(parent, plot, { color, opacity = 1, readout = false, size = 18 } = {}) {
  const tracer = plot && plot.tracer;
  if (!tracer || opacity <= 0.001) return;
  const ink = color || plot.color;
  drawCircle(parent, { x: tracer.x, y: tracer.y, r: 5.5, fill: ink, opacity });
  if (readout) {
    drawText(parent, {
      x: tracer.x + 14, y: tracer.y - 14,
      text: `(${formatTick(tracer.mathX)}, ${formatTick(tracer.mathY)})`,
      size, color: ink, opacity, halo: 0, font: TYPE.math,
    });
  }
}

/**
 * Filled area between the curve and a baseline, using the same samples and c2p.
 * `upTo` is a math x. Omit it to fill the whole domain.
 */
export function areaUnderCurve(axes, fn, { domain, upTo = null, baseline = 0, tolerance = 0.75 } = {}) {
  const xDomain = domain || axes.xRange;
  const end = upTo == null ? xDomain[1] : Math.min(xDomain[1], Math.max(xDomain[0], upTo));
  if (!(end > xDomain[0])) return { d: "", area: 0, pieces: [] };
  const plot = plotFunction(axes, fn, { domain: [xDomain[0], end], reveal: 1, tolerance });
  let area = 0;
  const paths = [];
  for (const piece of plot.pieces) {
    const pts = piece.points;
    if (pts.length < 2) continue;
    for (let i = 1; i < pts.length; i++) {
      const dx = pts[i].mathX - pts[i - 1].mathX;
      area += dx * ((pts[i - 1].mathY + pts[i].mathY) / 2 - baseline);
    }
    const start = axes.c2p(pts[0].mathX, baseline);
    const stop = axes.c2p(pts[pts.length - 1].mathX, baseline);
    paths.push(polylinePath([start, ...pts.map(point => ({ x: point.x, y: point.y })), stop], true));
  }
  return { d: paths.join(" "), area, pieces: plot.pieces };
}

export function drawArea(parent, area, { color = MANIM_COLORS.BLUE_C, opacity = 0.22 } = {}) {
  if (!area || !area.d || opacity <= 0.001) return;
  drawPath(parent, area.d, { fill: color, color, width: 0, opacity });
}

/** A short label sitting just off the tracer, in the curve color. */
export function curveLabelAnchor(plot, offset = 18) {
  const pts = plot && plot.points;
  if (!pts || pts.length < 2) return null;
  const a = pts[pts.length - 2];
  const b = pts[pts.length - 1];
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const len = Math.hypot(dx, dy) || 1;
  return { x: b.x + (-dy / len) * offset, y: b.y + (dx / len) * offset + 6 };
}
