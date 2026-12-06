/**
 * Biology scene components for schematic mechanism videos.
 * Jitter, misses, and binding poses are pure functions of (seed, id, t).
 * Colors come from the shared biologySchematic palette unless a scene overrides them.
 */
import { clamp, lerp, noise, num, polylinePath, smooth, progress, unitHash, svg, drawLine, drawText, drawPath, drawCircle } from "../shared/core.mjs";

export function ellipseContains(cx, cy, rx, ry, x, y, pad = 0) {
  const nx = (x - cx) / Math.max(rx - pad, 1);
  const ny = (y - cy) / Math.max(ry - pad, 1);
  return nx * nx + ny * ny <= 1;
}

export function cellCrossSection({ cx, cy, rx, ry }) {
  return {
    wall: { cx, cy, rx, ry },
    interior: { cx, cy, rx: rx * 0.93, ry: ry * 0.9 },
    nucleus: {
      cx: cx - rx * 0.14,
      cy: cy + ry * 0.02,
      rx: rx * 0.27,
      ry: ry * 0.33,
    },
  };
}

export function organelle({ kind = "vesicle", cx, cy, rx, ry, rotation = 0 }) {
  const outer = { cx, cy, rx, ry, rotation };
  if (kind === "mitochondrion") {
    const cristae = [];
    for (let i = -2; i <= 2; i++) {
      cristae.push({
        x1: cx - rx * 0.55,
        y1: cy + i * ry * 0.32,
        x2: cx + rx * 0.15,
        y2: cy + i * ry * 0.32 + ry * 0.16,
      });
    }
    return { kind, outer, cristae };
  }
  return { kind, outer, cristae: [] };
}

export function membraneBilayer({
  x, y, length = 420, thickness = 64, lipids = 20, seed = 1, t = 0,
  jiggle = 0, curvature = 0, gaps = [],
}) {
  // jiggle, seed, and t are accepted and ignored. A bilayer is a crisp
  // schematic: even heads, straight tails, no time-varying noise.
  void seed; void t; void jiggle;
  const heads = [];
  const tails = [];
  const step = length / lipids;
  for (let i = 0; i < lipids; i++) {
    const px = x - length / 2 + (i + 0.5) * step;
    if (gaps.some(gap => Math.abs(px - gap.x) < gap.width / 2)) continue;
    const bow = curvature * ((px - x) / (length / 2)) ** 2 * 18;
    const yOut = y - thickness / 2 + bow;
    const yIn = y + thickness / 2 + bow;
    heads.push({ x: px, y: yOut, r: 8, leaflet: "out" });
    heads.push({ x: px, y: yIn, r: 8, leaflet: "in" });
    tails.push({ x1: px, y1: yOut + 8, x2: px, y2: y + bow - 2 });
    tails.push({ x1: px, y1: yIn - 8, x2: px, y2: y + bow + 2 });
  }
  return { heads, tails, midY: y, length, thickness };
}

export function channelState(state) {
  if (state === "open") return 1;
  if (state === "occluded") return 0.45;
  if (state === "closed" || state == null) return 0;
  if (typeof state === "number") return clamp(state);
  throw new Error(`Unknown channel state: ${state}`);
}

export function channelGeometry({ x, y, state = "closed", seed = 1, t = 0, height = 118 }) {
  void seed; void t;
  const open = channelState(state);
  return {
    x,
    y,
    rx: 30,
    ry: height / 2,
    pore: 3.5 + open * 16,
    open,
    jiggle: 0,
  };
}

/** A crisp ellipse. seed, t, and jiggle do not move the outline. */
export function proteinBlob({ x, y, rx, ry, seed = 1, t = 0, jiggle = 0, points = 28 }) {
  void seed; void t; void jiggle; void points;
  const d = [
    `M ${num(x - rx)} ${num(y)}`,
    `A ${num(rx)} ${num(ry)} 0 1 0 ${num(x + rx)} ${num(y)}`,
    `A ${num(rx)} ${num(ry)} 0 1 0 ${num(x - rx)} ${num(y)}`,
    "Z",
  ].join(" ");
  return { d, points: [] };
}

/** conformation: 0 cytoplasm-open, 1 extracellular-open, ~0.5 occluded. */
export function transporterGeometry({ x, y, conformation = 0, seed = 1, t = 0 }) {
  const body = proteinBlob({ x, y, rx: 54, ry: 74, seed, t, jiggle: 1.5, points: 32 });
  const conf = clamp(conformation);
  const opening = Math.abs(conf - 0.5) * 2;
  return {
    body,
    pocket: {
      x,
      y: lerp(y + 32, y - 32, conf),
      rx: 16 + opening * 4,
      ry: 9 + opening * 12,
    },
    opening,
    side: conf < 0.5 ? "in" : "out",
    conformation: conf,
    x,
    y,
  };
}

export function ligandStyle(kind) {
  const styles = {
    na: { label: "Na⁺", r: 16, colorKey: "na" },
    k: { label: "K⁺", r: 18, colorKey: "k" },
    atp: { label: "ATP", r: 15, colorKey: "atp" },
    phosphate: { label: "P", r: 11, colorKey: "phosphate" },
  };
  const found = styles[kind];
  if (!found) throw new Error(`Unknown ligand: ${kind}`);
  return { kind, ...found };
}

export function nucleotide({ x, y, phosphates = 3 }) {
  const parts = [{ kind: "base", x, y, rx: 18, ry: 13 }];
  for (let i = 0; i < phosphates; i++) {
    parts.push({ kind: "phosphate", index: i, x: x + 28 + i * 18, y, r: 8 });
  }
  return parts;
}

export function brownianPoint(seed, id, t, origin, radius, timeScale = 1) {
  const time = t * timeScale;
  return {
    x: origin.x + noise(seed, id, time, 1) * radius,
    y: origin.y + noise(seed, id, time, 2) * radius,
  };
}

export function brownianField({ homes, seed, t, radius = 10, timeScale = 1, tag = "bg" }) {
  return homes.map((home, index) => ({
    ...brownianPoint(seed, `${tag}:${index}`, t, home, radius, timeScale),
    index,
  }));
}

export function scatterHomes(seed, count, region) {
  const homes = [];
  let salt = 0;
  while (homes.length < count && salt < count * 40) {
    const x = region.x + unitHash(seed, "scatter-x", salt) * region.w;
    const y = region.y + unitHash(seed, "scatter-y", salt) * region.h;
    salt += 1;
    if (region.inside && !region.inside(x, y)) continue;
    homes.push({ x, y });
  }
  return homes;
}

/** Miss instants near planned fractions of [start, end], jittered by the seed. */
export function plannedMisses(seed, id, fractions, start, end) {
  const span = end - start;
  return fractions.map((fraction, index) => {
    const jitter = (unitHash(seed, `${id}:miss`, index) - 0.5) * 0.06;
    return start + span * clamp(fraction + jitter, 0.04, 0.94);
  });
}

/**
 * One particle's place at time t.
 * Misses lean toward `site` and fall back. After bindAt the particle sits on
 * `site` (which the caller may move). After releaseAt it wanders around `exit`.
 */
export function bindingPose({
  seed, id, t, home, site, exit = null, wanderRadius = 0,
  missAt = [], missReach = 0.8, bindAt = null, releaseAt = null,
}) {
  const wander = brownianPoint(seed, id, t, home, wanderRadius, 1);
  let reach = 0;
  for (const when of missAt) {
    if (bindAt != null && when >= bindAt) continue;
    const u = (t - when) / 0.24;
    reach = Math.max(reach, Math.exp(-u * u * 3.1));
  }
  const approach = {
    x: lerp(wander.x, site.x, reach * missReach),
    y: lerp(wander.y, site.y, reach * missReach),
  };
  const bind = bindAt == null ? 0 : smooth(progress(t, bindAt - 0.3, bindAt));
  const docked = {
    x: lerp(approach.x, site.x, bind),
    y: lerp(approach.y, site.y, bind),
  };
  const release = releaseAt == null ? 0 : smooth(progress(t, releaseAt, releaseAt + 0.42));
  const away = exit ? brownianPoint(seed, `${id}:exit`, t, exit, wanderRadius, 1) : docked;
  return {
    x: lerp(docked.x, away.x, release),
    y: lerp(docked.y, away.y, release),
    bound: bind * (1 - release),
    reaching: reach * (1 - bind),
  };
}

export function dnaHelix({ x, y, length = 120, amplitude = 16, turns = 4.5, samples = 64, t = 0, phase = 0, phaseSpeed = 0 }) {
  const backboneA = [];
  const backboneB = [];
  const rungs = [];
  // phaseSpeed stays available for an explicit spin. The default is a still helix.
  const spin = phase + t * phaseSpeed;
  for (let i = 0; i <= samples; i++) {
    const u = i / samples;
    const along = x - length / 2 + u * length;
    const angle = spin + u * turns * Math.PI * 2;
    const a = Math.sin(angle);
    const b = Math.sin(angle + Math.PI);
    const top = { x: along, y: y + a * amplitude };
    const bottom = { x: along, y: y + b * amplitude };
    backboneA.push(top);
    backboneB.push(bottom);
    if (i % 2 === 0) rungs.push({ x1: top.x, y1: top.y, x2: bottom.x, y2: bottom.y, depth: a });
  }
  return { backboneA, backboneB, rungs };
}

export function processCycle({ steps, current = 0, cx, cy, r = 132 }) {
  const count = steps.length || 1;
  const active = ((Math.round(current) % count) + count) % count;
  return {
    steps: steps.map((label, index) => {
      const angle = -Math.PI / 2 + (index / count) * Math.PI * 2;
      return {
        label,
        index,
        x: cx + Math.cos(angle) * r,
        y: cy + Math.sin(angle) * r,
        labelX: cx + Math.cos(angle) * (r + 46),
        labelY: cy + Math.sin(angle) * (r + 46) + 5,
        active: index === active,
      };
    }),
  };
}

export function drawCell(parent, cell, { membrane, interior, nucleus, opacity = 1 }) {
  if (opacity <= 0.001) return;
  const wall = cell.wall;
  const fill = cell.interior;
  svg(parent, "ellipse", {
    cx: num(fill.cx), cy: num(fill.cy), rx: num(fill.rx), ry: num(fill.ry),
    fill: interior, opacity: num(opacity),
  });
  svg(parent, "ellipse", {
    cx: num(wall.cx), cy: num(wall.cy), rx: num(wall.rx), ry: num(wall.ry),
    fill: "none", stroke: membrane, "stroke-width": 16, opacity: num(opacity),
  });
  const core = cell.nucleus;
  svg(parent, "ellipse", {
    cx: num(core.cx), cy: num(core.cy), rx: num(core.rx), ry: num(core.ry),
    fill: nucleus, opacity: num(opacity * 0.9),
  });
}

export function drawOrganelle(parent, item, { fill = "#d98b6a", stroke = "#f2c2ae", opacity = 1 } = {}) {
  if (opacity <= 0.001) return;
  const { outer } = item;
  svg(parent, "ellipse", {
    cx: num(outer.cx), cy: num(outer.cy), rx: num(outer.rx), ry: num(outer.ry),
    fill, stroke, "stroke-width": 2, opacity: num(opacity),
    transform: outer.rotation ? `rotate(${num(outer.rotation)} ${num(outer.cx)} ${num(outer.cy)})` : null,
  });
  for (const line of item.cristae || []) {
    drawLine(parent, { ...line, color: stroke, width: 2, opacity: opacity * 0.85 });
  }
}

export function drawMembrane(parent, membrane, { head = "#8fd19a", tail = "#1d6b42", opacity = 1 } = {}) {
  if (opacity <= 0.001) return;
  for (const line of membrane.tails) drawLine(parent, { ...line, color: tail, width: 2.4, opacity });
  for (const lipid of membrane.heads) drawCircle(parent, { x: lipid.x, y: lipid.y, r: lipid.r, fill: head, opacity });
}

export function drawChannel(parent, channel, { fill = "#8ea2d6", pore = "#071525", opacity = 1 } = {}) {
  if (opacity <= 0.001) return;
  svg(parent, "rect", {
    x: num(channel.x - channel.rx), y: num(channel.y - channel.ry),
    width: num(channel.rx * 2), height: num(channel.ry * 2), rx: 18,
    fill, opacity: num(opacity),
  });
  svg(parent, "rect", {
    x: num(channel.x - channel.pore / 2), y: num(channel.y - channel.ry * 0.72),
    width: num(channel.pore), height: num(channel.ry * 1.44), rx: 3,
    fill: pore, opacity: num(opacity * 0.95),
  });
}

export function drawTransporter(parent, pump, { fill = "#d7a6e3", deep = "#8e6299", pocket = "#071525", opacity = 1 } = {}) {
  if (opacity <= 0.001) return;
  drawPath(parent, pump.body.d, { fill, color: deep, width: 3, opacity });
  svg(parent, "ellipse", {
    cx: num(pump.pocket.x), cy: num(pump.pocket.y), rx: num(pump.pocket.rx), ry: num(pump.pocket.ry),
    fill: pocket, opacity: num(opacity * (0.35 + pump.opening * 0.6)),
  });
}

export function drawLigand(parent, { x, y, style, fill, opacity = 1, showLabel = true }) {
  if (opacity <= 0.001) return;
  drawCircle(parent, { x, y, r: style.r, fill, stroke: "#041018", width: 2, opacity });
  if (showLabel && style.r >= 12) {
    drawText(parent, {
      x, y: y + style.r * 0.28, text: style.label, size: Math.max(10, style.r * 0.72),
      color: "#071525", anchor: "middle", weight: 750, font: "system-ui, sans-serif",
      opacity, halo: 0,
    });
  }
}

export function drawDna(parent, helix, { backbone = "#f0d78c", rung = "#e07a5f", opacity = 1 } = {}) {
  if (opacity <= 0.001) return;
  const back = helix.rungs.filter(rungLine => rungLine.depth < 0);
  const front = helix.rungs.filter(rungLine => rungLine.depth >= 0);
  for (const line of back) drawLine(parent, { ...line, color: rung, width: 2, opacity: opacity * 0.45 });
  drawPath(parent, polylinePath(helix.backboneA), { color: backbone, width: 3, opacity: opacity * 0.75 });
  for (const line of front) drawLine(parent, { ...line, color: rung, width: 3, opacity });
  drawPath(parent, polylinePath(helix.backboneB), { color: backbone, width: 3.4, opacity });
}

export function drawNucleotide(parent, parts, { base = "#e07a5f", phosphate = "#f4e29a", opacity = 1, detachedIndex = null, detachedAt = null } = {}) {
  if (opacity <= 0.001) return;
  for (const part of parts) {
    if (part.kind === "base") {
      svg(parent, "ellipse", {
        cx: num(part.x), cy: num(part.y), rx: num(part.rx), ry: num(part.ry),
        fill: base, opacity: num(opacity),
      });
      drawText(parent, {
        x: part.x, y: part.y + 4, text: "A", size: 12, color: "#071525", anchor: "middle",
        weight: 700, font: "system-ui, sans-serif", opacity, halo: 0,
      });
    } else if (part.index === detachedIndex && detachedAt) {
      drawCircle(parent, { x: detachedAt.x, y: detachedAt.y, r: part.r, fill: phosphate, opacity });
    } else {
      drawCircle(parent, { x: part.x, y: part.y, r: part.r, fill: phosphate, opacity });
    }
  }
}

export function drawProcessCycle(parent, cycle, { color = "#f4f7fb", active = "#8fd19a", dim = "#8aa0b4" } = {}) {
  if (cycle.steps.length > 1) {
    drawPath(parent, polylinePath(cycle.steps.map(step => ({ x: step.x, y: step.y })), true), {
      color: dim, width: 2, dash: "5 6",
    });
  }
  for (const step of cycle.steps) {
    const on = step.active;
    drawCircle(parent, { x: step.x, y: step.y, r: on ? 16 : 10, fill: on ? active : "#143044", stroke: on ? active : dim, width: 2 });
    drawText(parent, {
      x: step.labelX, y: step.labelY, text: step.label, size: on ? 16 : 14,
      color: on ? color : dim, anchor: "middle", weight: 650, font: "system-ui, sans-serif", halo: 0,
    });
  }
}
