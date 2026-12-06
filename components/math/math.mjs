/**
 * Math scene components. Geometry is a pure function of its arguments and t.
 * Timeline helpers, camera, labels, and noise live in the shared module.
 *
 * Equation markup is a small TeX subset: \frac{num}{den}, \cdot, \sum with
 * limits, \infty, \cdots, \to, groups, parentheses, superscripts, and subscripts.
 * Parts morph by matching glyph
 * keys (TransformMatchingTex-style): matched glyphs move, the rest fade.
 */
import {
  clamp, lerp, num, polylinePath, drawLine, drawText, drawPath, drawCircle, arrowHeadPath, focusOpacity, TYPE, STROKE,
  easeInOutCubic, play, axesGeometry as makeAxes, drawAxes as paintAxes, plotFunction,
} from "../shared/core.mjs";

export function formatTick(value) {
  const rounded = Math.round(value * 1000) / 1000;
  if (Object.is(rounded, -0) || rounded === 0) return "0";
  return String(rounded);
}

/** Same frame as Explain.axesGeometry. Curves must use this object, not a second mapping. */
export function axesGeometry(spec) {
  return makeAxes(spec);
}

/** Same painter as Explain.drawAxes. */
export function drawAxes(parent, geom, options) {
  return paintAxes(parent, geom, options);
}

export function numberLine({ x, y, length, min, max, step = 1, value = 0 }) {
  const span = max - min || 1;
  const n2p = (v) => x + ((v - min) / span) * length;
  const ticks = [];
  for (let v = min; v <= max + 1e-9; v += step) {
    ticks.push({ x: n2p(v), y, label: formatTick(v) });
  }
  return {
    axis: { x1: x, y1: y, x2: x + length, y2: y },
    ticks,
    pointer: { x: n2p(clamp(value, min, max)), y },
    n2p,
    min,
    max,
  };
}

export function drawNumberLine(parent, line, { color = "#7ec8e3", label = "", opacity = 1 } = {}) {
  if (opacity <= 0.001) return;
  drawLine(parent, { ...line.axis, color, width: 2, opacity });
  for (const tick of line.ticks) {
    drawLine(parent, { x1: tick.x, y1: tick.y - 6, x2: tick.x, y2: tick.y + 6, color, width: 2, opacity });
    drawText(parent, {
      x: tick.x, y: tick.y + 22, text: tick.label, size: 14, color, anchor: "middle", opacity, halo: 3,
      font: "system-ui, sans-serif",
    });
  }
  drawCircle(parent, { x: line.pointer.x, y: line.pointer.y, r: 7, fill: color, opacity });
  if (label) {
    drawText(parent, {
      x: line.axis.x1 - 16, y: line.axis.y1 + 5, text: label, size: 20, color, anchor: "end", opacity, halo: 4,
    });
  }
}

/**
 * Compatibility wrapper. New scenes call Explain.plotFunction(axes, f, options).
 * Reveal is by arc length. `samples` is ignored: sampling is adaptive.
 */
export function functionCurve({ fn, domain, reveal = 1, c2p, axes, samples = 0 }) {
  void samples;
  const frame = axes || { c2p, xRange: domain, yRange: [-1e6, 1e6] };
  return plotFunction(frame, fn, { domain, reveal });
}

export function drawCurve(parent, curve, { color = "#58c4dd", width = STROKE.curve, opacity = 1 } = {}) {
  drawPath(parent, curve.d, { color, width: width || STROKE.curve, opacity });
}

export function pointOnCurve(fn, x, c2p) {
  const y = fn(x);
  return { ...c2p(x, y), mathX: x, mathY: y };
}

export function vectorGeometry({ from, to, extend = 0 }) {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const length = Math.hypot(dx, dy) || 1;
  const ux = dx / length;
  const uy = dy / length;
  return {
    x1: from.x - ux * extend,
    y1: from.y - uy * extend,
    x2: to.x + ux * extend,
    y2: to.y + uy * extend,
  };
}

/** Numeric difference quotient. A tiny h uses a symmetric difference so the readout can hold the limit. */
export function differenceQuotient(fn, x, h) {
  if (Math.abs(h) < 1e-6) {
    const epsilon = 1e-4;
    return (fn(x + epsilon) - fn(x - epsilon)) / (2 * epsilon);
  }
  return (fn(x + h) - fn(x)) / h;
}

function measureChar(text, size) {
  if (text === "·") return size * 0.46;
  if ("il.,'".includes(text)) return size * 0.32;
  if ("mwMW".includes(text)) return size * 0.84;
  if ("()[]{}".includes(text)) return size * 0.42;
  if ("+−-=<>".includes(text) || text === "-") return size * 0.62;
  if (/[0-9]/.test(text)) return size * 0.58;
  return size * 0.6;
}

function shiftGlyphs(glyphs, dx, dy) {
  return glyphs.map(glyph => ({ ...glyph, x: glyph.x + dx, y: glyph.y + dy }));
}

function parseTex(tex) {
  const src = String(tex);
  let i = 0;

  function parseGroup() {
    if (src[i] !== "{") throw new Error(`expected { in "${tex}"`);
    i += 1;
    const items = [];
    while (i < src.length && src[i] !== "}") items.push(parseItem());
    if (src[i] !== "}") throw new Error(`unclosed group in "${tex}"`);
    i += 1;
    return items;
  }

  const SYMBOLS = {
    cdot: "·",
    cdots: "⋯",
    infty: "∞",
    to: "→",
    rightarrow: "→",
    times: "×",
    le: "≤",
    ge: "≥",
    ne: "≠",
  };

  function parseCommand() {
    const match = /^\\([A-Za-z]+)/.exec(src.slice(i));
    if (!match) throw new Error(`bad command in "${tex}"`);
    i += match[0].length;
    return match[1];
  }

  function parseLimits() {
    let sub = null;
    let sup = null;
    for (let guard = 0; guard < 2; guard++) {
      while (src[i] === " ") i += 1;
      if (src[i] === "_" && sub == null) {
        i += 1;
        while (src[i] === " ") i += 1;
        sub = src[i] === "{" ? { type: "row", items: parseGroup() } : parseAtom();
      } else if (src[i] === "^" && sup == null) {
        i += 1;
        while (src[i] === " ") i += 1;
        sup = src[i] === "{" ? { type: "row", items: parseGroup() } : parseAtom();
      } else break;
    }
    return { sub, sup };
  }

  function parseAtom() {
    while (src[i] === " ") i += 1;
    if (src[i] === "\\") {
      const name = parseCommand();
      if (name === "frac") return { type: "frac", num: parseGroup(), den: parseGroup() };
      if (name === "sum") return { type: "sum", ...parseLimits() };
      if (SYMBOLS[name]) return { type: "char", text: SYMBOLS[name] };
      throw new Error(`unsupported command \\${name} in "${tex}"`);
    }
    if (src[i] === "{") return { type: "row", items: parseGroup() };
    if (src[i] === "(") {
      i += 1;
      const items = [{ type: "char", text: "(" }];
      while (i < src.length && src[i] !== ")") items.push(parseItem());
      if (src[i] !== ")") throw new Error(`unclosed parenthesis in "${tex}"`);
      i += 1;
      items.push({ type: "char", text: ")" });
      return { type: "row", items };
    }
    if (i >= src.length || src[i] === "}" || src[i] === ")") {
      throw new Error(`unexpected "${src[i] ?? "end"}" in "${tex}"`);
    }
    const text = src[i];
    i += 1;
    return { type: "char", text };
  }

  function parseItem() {
    while (src[i] === " ") i += 1;
    let node = parseAtom();
    while (src[i] === "^" || src[i] === "_") {
      const kind = src[i] === "^" ? "sup" : "sub";
      i += 1;
      while (src[i] === " ") i += 1;
      const exp = src[i] === "{" ? { type: "row", items: parseGroup() } : parseAtom();
      node = { type: kind, base: node, exp };
    }
    return node;
  }

  const items = [];
  while (i < src.length) {
    if (src[i] === " ") {
      i += 1;
      continue;
    }
    items.push(parseItem());
  }
  return items;
}

function layoutNode(node, size, colorMap, fallback) {
  if (node.type === "char") {
    const baseline = size * 0.8;
    return {
      w: measureChar(node.text, size),
      h: size,
      baseline,
      glyphs: [{
        text: node.text, x: 0, y: baseline, size, color: colorMap[node.text] || fallback, bar: false,
        italic: /^[A-Za-z]$/.test(node.text),
      }],
    };
  }
  if (node.type === "row") return layoutItems(node.items, size, colorMap, fallback);
  if (node.type === "frac") {
    const num = layoutItems(node.num, size * 0.68, colorMap, fallback);
    const den = layoutItems(node.den, size * 0.68, colorMap, fallback);
    const w = Math.max(num.w, den.w) + size * 0.28;
    const gap = size * 0.12;
    const barWidth = Math.max(8, w - size * 0.08);
    const denDy = num.h + gap * 2;
    const glyphs = [
      ...shiftGlyphs(num.glyphs, (w - num.w) / 2, 0),
      {
        text: "", x: (w - barWidth) / 2, y: num.h + gap, size, color: fallback,
        bar: true, barWidth,
      },
      ...shiftGlyphs(den.glyphs, (w - den.w) / 2, denDy),
    ];
    return { w, h: denDy + den.h, baseline: num.h + gap, glyphs };
  }
  if (node.type === "sum") {
    const glyphSize = size * 1.15;
    const limits = [];
    if (node.sup) {
      const sup = layoutNode(node.sup, size * 0.45, colorMap, fallback);
      limits.push(...shiftGlyphs(sup.glyphs, (glyphSize - sup.w) / 2, -size * 0.15));
    }
    if (node.sub) {
      const sub = layoutNode(node.sub, size * 0.45, colorMap, fallback);
      limits.push(...shiftGlyphs(sub.glyphs, (glyphSize - sub.w) / 2, glyphSize * 0.72));
    }
    const glyphs = [
      { text: "∑", x: 0, y: glyphSize * 0.78, size: glyphSize, color: fallback, bar: false },
      ...limits,
    ];
    return fitBox(glyphs, glyphSize + size * 0.2, glyphSize * 0.78);
  }
  if (node.type === "sup" || node.type === "sub") {
    const base = layoutNode(node.base, size, colorMap, fallback);
    const exp = layoutNode(node.exp, size * 0.62, colorMap, fallback);
    const raise = node.type === "sup" ? size * 0.48 : -size * 0.18;
    const glyphs = [
      ...base.glyphs,
      ...shiftGlyphs(exp.glyphs, base.w + size * 0.03, base.baseline - raise - exp.baseline),
    ];
    return fitBox(glyphs, base.w + exp.w + size * 0.04, base.baseline);
  }
  throw new Error(`unknown equation node ${node.type}`);
}

function fitBox(glyphs, w, baselineHint) {
  let minTop = 0;
  let maxBottom = 0;
  for (const glyph of glyphs) {
    const top = glyph.bar ? glyph.y - 2 : glyph.y - glyph.size * 0.8;
    const bottom = glyph.bar ? glyph.y + 3 : glyph.y + glyph.size * 0.25;
    minTop = Math.min(minTop, top);
    maxBottom = Math.max(maxBottom, bottom);
  }
  const shift = minTop < 0 ? -minTop : 0;
  return {
    w,
    h: Math.max(maxBottom + shift, 1),
    baseline: baselineHint + shift,
    glyphs: glyphs.map(glyph => ({ ...glyph, y: glyph.y + shift })),
  };
}

function layoutItems(items, size, colorMap, fallback) {
  const parts = items.map(item => layoutNode(item, size, colorMap, fallback));
  if (!parts.length) return { w: 0, h: size, baseline: size * 0.8, glyphs: [] };
  const baseline = Math.max(...parts.map(part => part.baseline));
  let x = 0;
  let h = 0;
  const glyphs = [];
  for (const part of parts) {
    const dy = baseline - part.baseline;
    glyphs.push(...shiftGlyphs(part.glyphs, x, dy));
    h = Math.max(h, dy + part.h);
    x += part.w;
  }
  return { w: x, h, baseline, glyphs };
}

function assignKeys(glyphs) {
  const seen = new Map();
  return glyphs.map(glyph => {
    const base = glyph.bar ? "bar" : glyph.text;
    const index = seen.get(base) || 0;
    seen.set(base, index + 1);
    return { ...glyph, key: `${base}#${index}` };
  });
}

export function layoutTex(tex, { size = 44, colorMap = {}, color = "#ffffff" } = {}) {
  const box = layoutItems(parseTex(tex), size, colorMap, color);
  return {
    width: box.w,
    height: box.h,
    baseline: box.baseline,
    glyphs: assignKeys(box.glyphs),
  };
}

export function morphLayouts(from, to, s) {
  const blend = clamp(s);
  const used = new Set();
  const glyphs = [];
  for (const glyph of from.glyphs) {
    let match = -1;
    for (let i = 0; i < to.glyphs.length; i++) {
      if (!used.has(i) && to.glyphs[i].key === glyph.key) {
        match = i;
        break;
      }
    }
    if (match >= 0) {
      used.add(match);
      const next = to.glyphs[match];
      glyphs.push({
        ...next,
        x: lerp(glyph.x, next.x, blend),
        y: lerp(glyph.y, next.y, blend),
        size: lerp(glyph.size, next.size, blend),
        barWidth: lerp(glyph.barWidth || 0, next.barWidth || 0, blend),
        opacity: 1,
        text: blend < 0.5 ? glyph.text : next.text,
        color: blend < 0.5 ? glyph.color : next.color,
        bar: glyph.bar || next.bar,
      });
    } else {
      glyphs.push({ ...glyph, opacity: 1 - blend });
    }
  }
  for (let i = 0; i < to.glyphs.length; i++) {
    if (!used.has(i)) glyphs.push({ ...to.glyphs[i], opacity: blend });
  }
  return {
    width: lerp(from.width, to.width, blend),
    height: Math.max(from.height, to.height),
    baseline: lerp(from.baseline, to.baseline, blend),
    glyphs,
  };
}

export function morphTex(fromTex, toTex, s, options) {
  return morphLayouts(layoutTex(fromTex, options), layoutTex(toTex, options), s);
}

export function drawEquation(parent, layout, { x, baseline, opacity = 1, halo = null, font = null }) {
  if (!layout || opacity <= 0.001) return;
  for (const glyph of layout.glyphs) {
    const shown = opacity * (glyph.opacity == null ? 1 : glyph.opacity);
    if (shown <= 0.01) continue;
    const gy = baseline + (glyph.y - layout.baseline);
    const gx = x + glyph.x;
    if (glyph.bar) {
      drawLine(parent, {
        x1: gx, y1: gy, x2: gx + (glyph.barWidth || 0), y2: gy,
        color: glyph.color, width: Math.max(2, glyph.size * 0.045), opacity: shown,
      });
    } else {
      drawText(parent, {
        x: gx, y: gy, text: glyph.text, size: glyph.size, color: glyph.color,
        opacity: shown, anchor: "start",
        font: glyph.italic ? TYPE.mathItalic : (font || TYPE.math),
        italic: Boolean(glyph.italic),
        halo: halo == null ? 0 : halo,
      });
    }
  }
}

/**
 * Crisp curly brace. The arms stay monotone and meet at one tip, so the
 * stroke cannot kink the way a looping control point does.
 * Positive depth hangs below y. Negative depth rises above y.
 */
export function bracePath(x1, x2, y, depth = 16) {
  const left = Math.min(x1, x2);
  const right = Math.max(x1, x2);
  const width = right - left;
  if (width < 8) return "";
  const mid = (left + right) / 2;
  const dir = depth < 0 ? -1 : 1;
  const h = Math.min(Math.abs(depth), width * 0.38);
  const rise = h * dir;
  const hook = Math.min(h * 0.42, width * 0.09);
  const yArm = y + rise * 0.62;
  const tip = y + rise;
  return [
    `M ${num(left)} ${num(y)}`,
    `C ${num(left)} ${num(y + rise * 0.34)}, ${num(left + hook)} ${num(yArm)}, ${num(mid - hook)} ${num(yArm)}`,
    `C ${num(mid - hook * 0.2)} ${num(yArm)}, ${num(mid)} ${num(y + rise * 0.78)}, ${num(mid)} ${num(tip)}`,
    `C ${num(mid)} ${num(y + rise * 0.78)}, ${num(mid + hook * 0.2)} ${num(yArm)}, ${num(mid + hook)} ${num(yArm)}`,
    `C ${num(right - hook)} ${num(yArm)}, ${num(right)} ${num(y + rise * 0.34)}, ${num(right)} ${num(y)}`,
  ].join(" ");
}

/**
 * TexMorph. Matching glyphs slide; new operators fade in around them.
 * Default is 1 second of ease-in-out cubic, the entropy-segment timing.
 */
export function texMorph(fromTex, toTex, t, start, runTime = 1, options) {
  const s = easeInOutCubic(play(t, start, runTime, (value) => value));
  return morphTex(fromTex, toTex, s, options);
}

export function pinnedLabel({ text, anchor, offset = { x: 14, y: -16 } }) {
  return { text, x: anchor.x + offset.x, y: anchor.y + offset.y };
}

export function tabularNumber(value, decimals = 2) {
  const negative = value < 0;
  const [whole, frac] = Math.abs(value).toFixed(decimals).split(".");
  return { negative, whole, frac, text: `${negative ? "-" : ""}${whole}.${frac}` };
}

export function drawValueReadout(parent, {
  value, decimals = 2, x, y, color = "#ffffff", size = 28, label = "", unit = "", opacity = 1, halo = 3,
}) {
  if (opacity <= 0.001 || !Number.isFinite(value)) return;
  const digits = tabularNumber(value, decimals);
  const slot = size * 0.62;
  const font = "ui-monospace, 'Cascadia Mono', 'SF Mono', Menlo, Consolas, monospace";
  const whole = `${digits.negative ? "-" : ""}${digits.whole}`;
  if (label) {
    drawText(parent, {
      x: x - slot * (whole.length + 0.4), y: y - size * 0.95, text: label, size: size * 0.46,
      color, anchor: "end", opacity, font: "system-ui, sans-serif", weight: 650, halo,
    });
  }
  for (let i = 0; i < whole.length; i++) {
    drawText(parent, {
      x: x - slot * (whole.length - i), y, text: whole[i], size, color, anchor: "start",
      opacity, font, halo,
    });
  }
  drawText(parent, { x, y, text: ".", size, color, anchor: "middle", opacity, font, halo });
  for (let i = 0; i < digits.frac.length; i++) {
    drawText(parent, {
      x: x + slot * 0.35 + slot * i, y, text: digits.frac[i], size, color, anchor: "start",
      opacity, font, halo,
    });
  }
  if (unit) {
    drawText(parent, {
      x: x + slot * (digits.frac.length + 0.8), y, text: unit, size: size * 0.7, color,
      anchor: "start", opacity, font: "system-ui, sans-serif", halo,
    });
  }
}

export function stepHighlight(ids, focusIds, dimOpacity = 0.3) {
  const opacity = {};
  for (const id of ids) opacity[id] = focusOpacity(id, focusIds, dimOpacity);
  return opacity;
}
