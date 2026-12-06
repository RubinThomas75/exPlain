/**
 * Software scene components: documents, flows, panels, and nodes.
 * Motion stays in the shared module. These functions return geometry for a
 * single t, or draw that geometry. They do not remember the previous frame.
 */
import { clamp, lerp, num, svg, drawLine, drawCircle, drawPath, arrowHeadPath } from "../shared/core.mjs";

const SYMBOLS = {
  document: "M19 8h25l10 10v38H19zM44 8v10h10M27 29h19M27 37h15M27 45h19",
  process: "M36 11a25 25 0 1 1 0 50a25 25 0 1 1 0-50M36 23a13 13 0 1 1 0 26a13 13 0 1 1 0-26M36 25v22M25 36h22",
  store: "M13 20c0 4.4 10.3 8 23 8s23-3.6 23-8s-10.3-8-23-8s-23 3.6-23 8zM13 20v32c0 6 10 9 23 9s23-3 23-9V20M13 37c0 6 10 9 23 9s23-3 23-9",
  code: "M25 22L13 36l12 14M47 22l12 14-12 14M41 18L31 54",
  result: "M10 36a26 26 0 1 1 52 0a26 26 0 1 1-52 0M22 36l10 10 19-22",
  clock: "M10 36a26 26 0 1 1 52 0a26 26 0 1 1-52 0M36 19v18l13 8",
};

export function symbolPath(name) {
  const path = SYMBOLS[name];
  if (!path) throw new Error(`Unknown software symbol: ${name}`);
  return path;
}

export function dotField({ x, y, width, height, step = 24, origin = 2, r = 1.25 }) {
  const dots = [];
  const firstCol = origin + Math.ceil((x - origin) / step) * step;
  const firstRow = origin + Math.ceil((y - origin) / step) * step;
  for (let row = firstRow; row < y + height; row += step) {
    for (let col = firstCol; col < x + width; col += step) {
      dots.push({ x: col, y: row, r });
    }
  }
  return dots;
}

export function drawDotField(parent, dots, { color = "#3d3151", opacity = 1 } = {}) {
  if (opacity <= 0.001) return;
  for (const dot of dots) {
    drawCircle(parent, { x: dot.x, y: dot.y, r: dot.r, fill: color, opacity });
  }
}

/** A source sheet. `rotation` is degrees around the sheet's own center. */
export function documentSheet({
  x, y, rotation = 0, width = 126, height = 150, opacity = 1,
}) {
  return { x, y, rotation, width, height, opacity, pivotX: width / 2, pivotY: height / 2 - 1 };
}

export function drawDocumentSheet(parent, sheet, {
  fill = "#2b233e", stroke = "#796794", ink = "#9f8eb9", opacity = 1,
} = {}) {
  const shown = opacity * (sheet.opacity == null ? 1 : sheet.opacity);
  if (shown <= 0.001) return;
  const group = svg(parent, "g", {
    transform: `translate(${num(sheet.x)} ${num(sheet.y)}) rotate(${num(sheet.rotation)} ${num(sheet.pivotX)} ${num(sheet.pivotY)})`,
    opacity: num(shown),
  });
  svg(group, "rect", {
    width: sheet.width, height: sheet.height, rx: 9, fill, stroke, "stroke-width": 2,
  });
  const lines = [
    [21, 34, 80],
    [21, 61, 62],
    [21, 88, 74],
    [21, 115, 48],
  ];
  for (const [lx, ly, length] of lines) {
    drawLine(group, { x1: lx, y1: ly, x2: lx + length, y2: ly, color: ink, width: 4 });
  }
}

export function fanoutGeometry({
  originX = 737, splitX = 858, targetX = 1052, rows = [262, 351, 441],
  box = { x: 702, y: 315, width: 70, height: 72 },
} = {}) {
  const mid = rows[Math.floor(rows.length / 2)];
  return {
    trunk: { x1: originX, y1: mid, x2: splitX, y2: mid },
    spine: { x: splitX, y1: rows[0], y2: rows[rows.length - 1] },
    branches: rows.map(y => ({ y, x1: splitX, x2: targetX + 28 })),
    slots: rows.map(y => ({ x: targetX, y: y - 30, width: 107, height: 60, rowY: y })),
    box,
    splitX,
    rows,
    targetX,
  };
}

export function drawFanout(parent, flow, {
  stroke = "#7c6b9a", fill = "#322540", accent = "#ff906d", slot = "#2b233e", slotStroke = "#796794", opacity = 1,
} = {}) {
  if (opacity <= 0.001) return;
  drawLine(parent, { ...flow.trunk, color: stroke, width: 2, opacity });
  drawLine(parent, { x1: flow.spine.x, y1: flow.spine.y1, x2: flow.spine.x, y2: flow.spine.y2, color: stroke, width: 2, opacity });
  for (const branch of flow.branches) {
    drawLine(parent, { x1: branch.x1, y1: branch.y, x2: branch.x2, y2: branch.y, color: stroke, width: 2, opacity });
  }
  svg(parent, "rect", {
    x: flow.box.x, y: flow.box.y, width: flow.box.width, height: flow.box.height, rx: 9,
    fill, stroke: accent, "stroke-width": 2, opacity: num(opacity),
  });
  drawLine(parent, {
    x1: flow.box.x + 21, y1: flow.trunk.y1, x2: flow.box.x + 49, y2: flow.trunk.y1,
    color: accent, width: 4, opacity,
  });
  for (const card of flow.slots) {
    svg(parent, "rect", {
      x: card.x, y: card.y, width: card.width, height: card.height, rx: 8,
      fill: slot, stroke: slotStroke, "stroke-width": 2, opacity: num(opacity),
    });
  }
}

/** One copy of a packet splitting off a trunk. `travel` is 0..1 after easing. */
export function fanoutPacket({ travel, splitX, targetX, fromY, rowY }) {
  const along = clamp(travel);
  return {
    x: lerp(splitX, targetX, clamp((along - 0.39) / 0.61)),
    y: lerp(fromY, rowY, clamp(along * 2.6)),
    opacity: Math.sin(Math.PI * along),
  };
}

export function requestArrow({ x1, y1, x2, y2, progress = 1 }) {
  const along = clamp(progress);
  return {
    x1, y1, x2, y2,
    packet: { x: lerp(x1, x2, along), y: lerp(y1, y2, along) },
    opacity: Math.sin(Math.PI * along),
  };
}

export function drawRequestArrow(parent, arrow, { color = "#ff906d", width = 3, packet = 8, opacity = 1 } = {}) {
  const shown = opacity * (arrow.opacity == null ? 1 : 1);
  if (shown <= 0.001) return;
  drawLine(parent, { x1: arrow.x1, y1: arrow.y1, x2: arrow.x2, y2: arrow.y2, color, width, opacity: shown });
  drawPath(parent, arrowHeadPath(arrow.x1, arrow.y1, arrow.x2, arrow.y2, 12), {
    fill: color, color, width: 1, opacity: shown,
  });
  if (arrow.packet && arrow.opacity > 0.001) {
    drawCircle(parent, { x: arrow.packet.x, y: arrow.packet.y, r: packet, fill: color, opacity: shown * arrow.opacity });
  }
}

export function cubicPoint(p0, c1, c2, p1, t) {
  const u = 1 - t;
  return {
    x: u * u * u * p0.x + 3 * u * u * t * c1.x + 3 * u * t * t * c2.x + t * t * t * p1.x,
    y: u * u * u * p0.y + 3 * u * u * t * c1.y + 3 * u * t * t * c2.y + t * t * t * p1.y,
  };
}

function curvePoints(curves, steps) {
  const points = [];
  for (const curve of curves) {
    for (let i = 0; i <= steps; i++) {
      if (points.length && i === 0) continue;
      points.push(cubicPoint(curve.p0, curve.c1, curve.c2, curve.p1, i / steps));
    }
  }
  return points;
}

/** Point at an arc-length fraction of a cubic chain. Fraction is clamped. */
export function pointAlongCurves(curves, fraction, steps = 48) {
  const points = curvePoints(curves, steps);
  if (points.length < 2) return points[0] || { x: 0, y: 0 };
  const lengths = [0];
  for (let i = 1; i < points.length; i++) {
    lengths.push(lengths[i - 1] + Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y));
  }
  const target = clamp(fraction) * lengths[lengths.length - 1];
  let index = 1;
  while (index < lengths.length - 1 && lengths[index] < target) index += 1;
  const span = lengths[index] - lengths[index - 1] || 1;
  const local = (target - lengths[index - 1]) / span;
  return {
    x: lerp(points[index - 1].x, points[index].x, local),
    y: lerp(points[index - 1].y, points[index].y, local),
  };
}

export function routePath(curves) {
  if (!curves.length) return "";
  const first = curves[0];
  const head = `M ${num(first.p0.x)} ${num(first.p0.y)}`;
  const body = curves.map(curve =>
    `C ${num(curve.c1.x)} ${num(curve.c1.y)} ${num(curve.c2.x)} ${num(curve.c2.y)} ${num(curve.p1.x)} ${num(curve.p1.y)}`).join("");
  return head + body;
}

export function browserPanel({ x, y, width = 198, height = 139, label = "BROWSER PREVIEW" }) {
  return { x, y, width, height, label };
}

export function drawBrowserPanel(parent, panel, {
  fill = "#29213b", stroke = "#9c8ab7", accent = "#ff906d", ink = "#7c6b9a", label = "#d0c4e1", opacity = 1,
} = {}) {
  if (opacity <= 0.001) return;
  const group = svg(parent, "g", { transform: `translate(${num(panel.x)} ${num(panel.y)})`, opacity: num(opacity) });
  svg(group, "rect", { width: panel.width, height: panel.height, rx: 11, fill, stroke, "stroke-width": 2 });
  drawLine(group, { x1: 0, y1: 30, x2: panel.width, y2: 30, color: ink, width: 2 });
  drawLine(group, { x1: 24, y1: 55, x2: 146, y2: 55, color: ink, width: 2 });
  drawLine(group, { x1: 24, y1: 78, x2: 109, y2: 78, color: ink, width: 2 });
  drawLine(group, { x1: 24, y1: 101, x2: 131, y2: 101, color: ink, width: 2 });
  drawCircle(group, { x: 17, y: 15, r: 4, fill: accent });
  drawCircle(group, { x: 31, y: 15, r: 4, fill: stroke });
  if (panel.label) {
    const text = svg(group, "text", {
      x: num(panel.width / 2), y: num(panel.height + 39), fill: label, "font-size": 16, "font-weight": 700,
      "font-family": "system-ui, sans-serif", "text-anchor": "middle", "letter-spacing": "0.11em",
    });
    text.textContent = panel.label;
  }
}

export function videoPanel({ x, y, width = 198, height = 139, playhead = 0.45, label = "NARRATED MP4" }) {
  return { x, y, width, height, playhead: clamp(playhead), label };
}

export function drawVideoPanel(parent, panel, {
  fill = "#29213b", accent = "#ff906d", ink = "#7c6b9a", label = "#d0c4e1", opacity = 1,
} = {}) {
  if (opacity <= 0.001) return;
  const group = svg(parent, "g", { transform: `translate(${num(panel.x)} ${num(panel.y)})`, opacity: num(opacity) });
  svg(group, "rect", { width: panel.width, height: panel.height, rx: 11, fill, stroke: accent, "stroke-width": 2 });
  drawPath(group, "M88 46l37 22-37 22z", { fill: accent, color: accent, width: 0 });
  drawLine(group, { x1: 19, y1: 118, x2: 179, y2: 118, color: ink, width: 2 });
  drawLine(group, { x1: 19, y1: 118, x2: 19 + 160 * panel.playhead, y2: 118, color: accent, width: 3 });
  if (panel.label) {
    const text = svg(group, "text", {
      x: num(panel.width / 2), y: num(panel.height + 39), fill: label, "font-size": 16, "font-weight": 700,
      "font-family": "system-ui, sans-serif", "text-anchor": "middle", "letter-spacing": "0.11em",
    });
    text.textContent = panel.label;
  }
}

/** A code or terminal window. `reveal` shows a prefix of `lines`. */
export function codePanel({ x, y, width = 280, height = 168, lines = [], reveal = 1, prompt = "" }) {
  const count = Math.max(0, Math.min(lines.length, Math.ceil(lines.length * clamp(reveal) - 1e-9)));
  return { x, y, width, height, lines: lines.slice(0, count), prompt, reveal: clamp(reveal) };
}

export function drawCodePanel(parent, panel, {
  fill = "#1b1528", stroke = "#796794", ink = "#e9dcef", accent = "#ff906d", opacity = 1,
} = {}) {
  if (opacity <= 0.001) return;
  const group = svg(parent, "g", { transform: `translate(${num(panel.x)} ${num(panel.y)})`, opacity: num(opacity) });
  svg(group, "rect", { width: panel.width, height: panel.height, rx: 12, fill, stroke, "stroke-width": 2 });
  drawLine(group, { x1: 0, y1: 32, x2: panel.width, y2: 32, color: stroke, width: 2 });
  drawCircle(group, { x: 18, y: 16, r: 4, fill: accent });
  drawCircle(group, { x: 32, y: 16, r: 4, fill: stroke });
  drawCircle(group, { x: 46, y: 16, r: 4, fill: stroke });
  panel.lines.forEach((line, index) => {
    const text = svg(group, "text", {
      x: 18, y: 58 + index * 22, fill: ink, "font-size": 15, "font-family": "ui-monospace, Menlo, Consolas, monospace",
    });
    text.textContent = panel.prompt ? `${panel.prompt} ${line}` : line;
  });
}

export function nodeGeometry({ x, y, symbol = "process", label = "", r = 34 }) {
  if (!SYMBOLS[symbol]) throw new Error(`Unknown software symbol: ${symbol}`);
  return { x, y, symbol, label, r };
}

export function drawNode(parent, node, {
  fill = "#2b233e", stroke = "#ff906d", ink = "#fff3e5", label = "#d0c4e1", opacity = 1,
} = {}) {
  if (opacity <= 0.001) return;
  const group = svg(parent, "g", { transform: `translate(${num(node.x)} ${num(node.y)})`, opacity: num(opacity) });
  drawCircle(group, { x: 0, y: 0, r: node.r, fill, stroke, width: 2 });
  const icon = svg(group, "g", { transform: `translate(${num(-node.r + 8)} ${num(-node.r + 8)}) scale(${num((node.r * 2 - 16) / 72)})` });
  drawPath(icon, symbolPath(node.symbol), { color: ink, width: 3, fill: "none" });
  if (node.label) {
    const text = svg(group, "text", {
      y: num(node.r + 28), fill: label, "font-size": 16, "font-weight": 700,
      "font-family": "system-ui, sans-serif", "text-anchor": "middle",
    });
    text.textContent = node.label;
  }
}
