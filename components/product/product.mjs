/**
 * Product scene components: clean light-canvas surfaces, app boundary pills,
 * traveling message/tool-call flows, scenario timelines with time skips,
 * live state meters, event logs, and dockable phone mockups.
 *
 * Pure functions of inputs and t. No randomness, no wall-clock reads, and no
 * state remembered across frames.
 */
import { clamp, lerp, num, svg, drawLine, drawCircle, drawPath, drawText, PALETTES, TYPE } from "../shared/core.mjs";

const P = PALETTES.product;

function toneColors(tone, palette = P) {
  if (tone === "accent") return { fill: palette.accentSoft, stroke: palette.accent, ink: palette.accent };
  if (tone === "good") return { fill: palette.goodSoft, stroke: palette.good, ink: palette.good };
  if (tone === "warm") return { fill: palette.warmSoft, stroke: palette.warm, ink: palette.warm };
  if (tone === "bad") return { fill: "#fee2e2", stroke: palette.bad, ink: palette.bad };
  return { fill: palette.faint, stroke: palette.rule, ink: palette.secondary };
}

function cubicAt(p0, c1, c2, p1, s) {
  const u = 1 - s;
  return {
    x: u * u * u * p0.x + 3 * u * u * s * c1.x + 3 * u * s * s * c2.x + s * s * s * p1.x,
    y: u * u * u * p0.y + 3 * u * u * s * c1.y + 3 * u * s * s * c2.y + s * s * s * p1.y,
  };
}

function estimatePillWidth(text, mono = false, pad = 24) {
  const charWidth = mono ? 7.6 : 7.2;
  return Math.max(54, Math.round(String(text || "").length * charWidth + pad));
}

/**
 * Elevated product card or soft grouped zone container.
 * `kind` is "card" (white elevated surface) or "zone" (soft tinted region).
 */
export function surfaceCard({
  x,
  y,
  width = 240,
  height = 170,
  title = "",
  subtitle = "",
  badge = "",
  badgeTone = "accent",
  active = 0,
  kind = "card",
  readout = "",
  readoutSub = "",
  lines = [],
  radius = 14,
} = {}) {
  return {
    x,
    y,
    width,
    height,
    title,
    subtitle,
    badge,
    badgeTone,
    active: clamp(typeof active === "boolean" ? (active ? 1 : 0) : active),
    kind,
    readout,
    readoutSub,
    lines: Array.isArray(lines) ? lines.slice() : [],
    radius,
  };
}

export function drawSurfaceCard(parent, card, {
  palette = P,
  opacity = 1,
  titleColor = null,
  shadow = true,
} = {}) {
  if (!card || opacity <= 0.001) return null;
  const group = svg(parent, "g", {
    transform: `translate(${num(card.x)} ${num(card.y)})`,
    opacity: num(opacity),
  });
  const isZone = card.kind === "zone";
  if (!isZone && shadow) {
    svg(group, "rect", {
      x: 0,
      y: 3,
      width: num(card.width),
      height: num(card.height),
      rx: num(card.radius),
      fill: "#0f172a",
      opacity: "0.05",
    });
  }
  const active = card.active;
  const fill = isZone ? palette.zone : palette.card;
  const stroke = active > 0.05 ? palette.accent : (isZone ? "none" : palette.panelStroke);
  const strokeWidth = active > 0.05 ? lerp(1.2, 2.2, active) : 1.2;
  if (active > 0.05 && !isZone) {
    svg(group, "rect", {
      x: -3,
      y: -3,
      width: num(card.width + 6),
      height: num(card.height + 6),
      rx: num(card.radius + 3),
      fill: "none",
      stroke: palette.accent,
      "stroke-width": "3",
      opacity: num(0.16 * active),
    });
  }
  svg(group, "rect", {
    x: 0,
    y: 0,
    width: num(card.width),
    height: num(card.height),
    rx: num(card.radius),
    fill,
    stroke,
    "stroke-width": isZone ? null : num(strokeWidth),
  });
  const padX = isZone ? 16 : 20;
  let cursorY = isZone ? 24 : 30;
  if (card.title) {
    drawText(group, {
      x: padX,
      y: cursorY,
      text: card.title,
      size: isZone ? 13 : 19,
      weight: isZone ? 600 : 700,
      color: titleColor || (isZone ? palette.secondary : palette.text),
      font: TYPE.sans,
    });
    cursorY += isZone ? 16 : 19;
  }
  if (card.subtitle) {
    drawText(group, {
      x: padX,
      y: cursorY,
      text: card.subtitle,
      size: 12.5,
      weight: 400,
      color: palette.secondary,
      font: TYPE.sans,
    });
    cursorY += 20;
  }
  if (card.badge) {
    const colors = toneColors(card.badgeTone, palette);
    const bw = estimatePillWidth(card.badge, false, 18);
    const bx = card.width - padX - bw;
    const by = 14;
    svg(group, "rect", {
      x: num(bx),
      y: num(by),
      width: num(bw),
      height: 22,
      rx: 11,
      fill: colors.fill,
    });
    drawText(group, {
      x: bx + bw / 2,
      y: by + 15,
      text: card.badge,
      size: 11,
      weight: 600,
      color: colors.ink,
      anchor: "middle",
      font: TYPE.sans,
    });
  }
  if (card.readout) {
    cursorY += 26;
    const readoutEl = drawText(group, {
      x: padX,
      y: cursorY,
      text: card.readout,
      size: 36,
      weight: 700,
      color: palette.text,
      font: TYPE.sans,
    });
    if (readoutEl) readoutEl.setAttribute("font-variant-numeric", "tabular-nums");
    cursorY += 20;
    if (card.readoutSub) {
      drawText(group, {
        x: padX,
        y: cursorY,
        text: card.readoutSub,
        size: 13,
        weight: 500,
        color: palette.secondary,
        font: TYPE.sans,
      });
      cursorY += 20;
    }
  }
  for (const line of card.lines) {
    cursorY += 18;
    const isObj = line && typeof line === "object";
    const text = isObj ? line.text : line;
    const mono = isObj && Boolean(line.mono);
    const color = isObj && line.color ? line.color : palette.ink;
    drawText(group, {
      x: padX,
      y: cursorY,
      text,
      size: mono ? 12.5 : 13.5,
      weight: isObj && line.weight ? line.weight : 500,
      color,
      font: mono ? TYPE.mono : TYPE.sans,
    });
  }
  return group;
}

/**
 * Rounded surface/channel pill (Chat, Email, Calendar) or monospace tool-call chip.
 */
export function appPill({
  x,
  y,
  width = 128,
  height = 38,
  label = "",
  active = 0,
  mono = false,
  tone = "neutral",
} = {}) {
  return {
    x,
    y,
    width,
    height,
    label,
    active: clamp(typeof active === "boolean" ? (active ? 1 : 0) : active),
    mono: Boolean(mono),
    tone,
  };
}

export function drawAppPill(parent, pill, { palette = P, opacity = 1 } = {}) {
  if (!pill || opacity <= 0.001) return null;
  const group = svg(parent, "g", {
    transform: `translate(${num(pill.x)} ${num(pill.y)})`,
    opacity: num(opacity),
  });
  const active = pill.active;
  const baseTone = pill.tone === "neutral"
    ? { fill: palette.card, stroke: palette.panelStroke, ink: palette.text }
    : toneColors(pill.tone, palette);
  const fill = active > 0.05 ? palette.accentSoft : baseTone.fill;
  const stroke = active > 0.05 ? palette.accent : baseTone.stroke;
  const ink = active > 0.05 ? palette.accent : baseTone.ink;
  svg(group, "rect", {
    x: 0,
    y: 0,
    width: num(pill.width),
    height: num(pill.height),
    rx: num(pill.height / 2),
    fill,
    stroke,
    "stroke-width": num(active > 0.05 ? 1.8 : 1.2),
  });
  drawText(group, {
    x: pill.width / 2,
    y: pill.height / 2 + 5,
    text: pill.label,
    size: pill.mono ? 12.5 : 14,
    weight: pill.mono ? 500 : 600,
    color: ink,
    anchor: "middle",
    font: pill.mono ? TYPE.mono : TYPE.sans,
  });
  return group;
}

/**
 * Smooth connector between two points with a flying message or tool-call pill.
 */
export function messageFlow({
  from,
  to,
  progress = 0,
  label = "",
  mono = false,
  bend = 0,
} = {}) {
  const s = clamp(progress);
  const dx = (to.x - from.x) * 0.45;
  const c1 = { x: from.x + dx, y: from.y + bend };
  const c2 = { x: to.x - dx, y: to.y + bend };
  const path = `M ${num(from.x)} ${num(from.y)} C ${num(c1.x)} ${num(c1.y)} ${num(c2.x)} ${num(c2.y)} ${num(to.x)} ${num(to.y)}`;
  const at = cubicAt(from, c1, c2, to, s);
  const pillOpacity = s <= 0.001 || s >= 0.999 ? 0 : Math.sin(Math.PI * s) ** 0.45;
  return {
    from,
    to,
    c1,
    c2,
    path,
    progress: s,
    pill: {
      x: at.x,
      y: at.y,
      opacity: clamp(pillOpacity),
      label,
      mono: Boolean(mono),
      width: estimatePillWidth(label, mono, 24),
      height: 28,
    },
  };
}

export function drawMessageFlow(parent, flow, {
  palette = P,
  active = 0,
  opacity = 1,
  showPath = true,
} = {}) {
  if (!flow || opacity <= 0.001) return null;
  const glow = clamp(typeof active === "boolean" ? (active ? 1 : 0) : active);
  if (showPath) {
    const stroke = glow > 0.05 ? palette.accent : palette.light;
    const width = glow > 0.05 ? 2.2 : 1.5;
    drawPath(parent, flow.path, {
      color: stroke,
      width,
      opacity: opacity * (glow > 0.05 ? 0.95 : 0.75),
    });
  }
  if (flow.pill && flow.pill.label && flow.pill.opacity > 0.01) {
    const p = flow.pill;
    const pillOpacity = opacity * p.opacity;
    const group = svg(parent, "g", {
      transform: `translate(${num(p.x - p.width / 2)} ${num(p.y - p.height / 2)})`,
      opacity: num(pillOpacity),
    });
    svg(group, "rect", {
      x: 0,
      y: 2,
      width: num(p.width),
      height: num(p.height),
      rx: num(p.height / 2),
      fill: "#0f172a",
      opacity: "0.08",
    });
    svg(group, "rect", {
      x: 0,
      y: 0,
      width: num(p.width),
      height: num(p.height),
      rx: num(p.height / 2),
      fill: p.mono ? palette.accentSoft : palette.card,
      stroke: palette.accent,
      "stroke-width": "1.6",
    });
    drawText(group, {
      x: p.width / 2,
      y: p.height / 2 + 4.5,
      text: p.label,
      size: p.mono ? 12 : 12.5,
      weight: 600,
      color: palette.accent,
      anchor: "middle",
      font: p.mono ? TYPE.mono : TYPE.sans,
    });
  }
  return flow;
}

/**
 * Persistent horizontal scenario timeline with optional hatched time-skip gap,
 * milestones, labels, and below-axis activity ticks.
 */
export function timelineBar({
  x = 320,
  y = 64,
  width = 880,
  progress = 0,
  labels = [],
  milestones = [],
  skip = null,
  actions = [],
} = {}) {
  const s = clamp(progress);
  const playheadX = x + width * s;
  const skipGeom = skip
    ? {
      x1: x + width * clamp(skip.from),
      x2: x + width * clamp(skip.to),
      label: skip.label || "",
    }
    : null;
  const resolvedLabels = labels.map((item) => ({
    x: x + width * clamp(item.at),
    text: item.text,
    active: Boolean(item.active),
  }));
  const resolvedMilestones = milestones.map((item) => ({
    x: x + width * clamp(item.at),
    done: Boolean(item.done),
    label: item.label || "",
  }));
  const resolvedActions = actions.map((item) => ({
    x: x + width * clamp(item.at),
    height: Math.max(3, Math.round(clamp(item.height) * 20)),
  }));
  return {
    x,
    y,
    width,
    progress: s,
    playheadX,
    skip: skipGeom,
    labels: resolvedLabels,
    milestones: resolvedMilestones,
    actions: resolvedActions,
  };
}

export function drawTimelineBar(parent, bar, { palette = P, opacity = 1 } = {}) {
  if (!bar || opacity <= 0.001) return null;
  const group = svg(parent, "g", { opacity: num(opacity) });
  const endX = bar.x + bar.width;
  if (bar.skip && bar.skip.x2 > bar.skip.x1) {
    drawLine(group, { x1: bar.x, y1: bar.y, x2: bar.skip.x1, y2: bar.y, color: palette.light, width: 2.5 });
    drawLine(group, { x1: bar.skip.x2, y1: bar.y, x2: endX, y2: bar.y, color: palette.light, width: 2.5 });
    for (let hx = bar.skip.x1 + 4; hx < bar.skip.x2 - 2; hx += 8) {
      const done = hx <= bar.playheadX;
      drawLine(group, {
        x1: hx - 3,
        y1: bar.y + 5,
        x2: hx + 3,
        y2: bar.y - 5,
        color: done ? palette.text : palette.dim,
        width: 1.6,
      });
    }
    if (bar.skip.label) {
      drawText(group, {
        x: (bar.skip.x1 + bar.skip.x2) / 2,
        y: bar.y + 24,
        text: bar.skip.label,
        size: 11.5,
        weight: 500,
        color: palette.secondary,
        anchor: "middle",
        font: TYPE.sans,
      });
    }
    const leftStop = Math.min(bar.playheadX, bar.skip.x1);
    if (leftStop > bar.x) {
      drawLine(group, { x1: bar.x, y1: bar.y, x2: leftStop, y2: bar.y, color: palette.text, width: 2.8 });
    }
    if (bar.playheadX > bar.skip.x2) {
      drawLine(group, { x1: bar.skip.x2, y1: bar.y, x2: bar.playheadX, y2: bar.y, color: palette.text, width: 2.8 });
    }
  } else {
    drawLine(group, { x1: bar.x, y1: bar.y, x2: endX, y2: bar.y, color: palette.light, width: 2.5 });
    if (bar.playheadX > bar.x) {
      drawLine(group, { x1: bar.x, y1: bar.y, x2: bar.playheadX, y2: bar.y, color: palette.accent, width: 2.8 });
    }
  }
  for (const act of bar.actions) {
    drawLine(group, {
      x1: act.x,
      y1: bar.y + 8,
      x2: act.x,
      y2: bar.y + 8 + act.height,
      color: palette.accent,
      width: 2.2,
      opacity: 0.7,
    });
  }
  for (const dot of bar.milestones) {
    drawCircle(group, {
      x: dot.x,
      y: bar.y,
      r: 4.5,
      fill: dot.done ? palette.accent : palette.card,
      stroke: dot.done ? palette.accent : palette.dim,
      width: 1.8,
    });
  }
  drawCircle(group, { x: bar.playheadX, y: bar.y, r: 10, fill: palette.accent, opacity: 0.16 });
  drawCircle(group, { x: bar.playheadX, y: bar.y, r: 5.5, fill: palette.accent, stroke: palette.card, width: 2 });
  for (const item of bar.labels) {
    drawText(group, {
      x: item.x,
      y: bar.y + 26,
      text: item.text,
      size: 12,
      weight: item.active ? 700 : 500,
      color: item.active ? palette.text : palette.secondary,
      anchor: "middle",
      font: TYPE.sans,
    });
  }
  return group;
}

/**
 * Clean horizontal state meter (e.g. warmth, mood, utility progress).
 */
export function metricBar({
  x,
  y,
  width = 160,
  height = 8,
  label = "",
  value = 0,
  max = 1,
  tone = "accent",
  labelWidth = 96,
} = {}) {
  const fraction = clamp(max === 0 ? 0 : value / max);
  const trackX = label ? x + labelWidth : x;
  const trackWidth = Math.max(24, label ? width - labelWidth : width);
  return {
    x,
    y,
    width,
    height,
    label,
    value,
    max,
    fraction,
    tone,
    trackX,
    trackWidth,
    fillWidth: trackWidth * fraction,
  };
}

export function drawMetricBar(parent, bar, { palette = P, opacity = 1 } = {}) {
  if (!bar || opacity <= 0.001) return null;
  const group = svg(parent, "g", { opacity: num(opacity) });
  if (bar.label) {
    drawText(group, {
      x: bar.x,
      y: bar.y + bar.height / 2 + 4,
      text: bar.label,
      size: 12.5,
      weight: 500,
      color: palette.secondary,
      font: TYPE.sans,
    });
  }
  const colors = toneColors(bar.tone, palette);
  const fillColor = bar.tone === "neutral" ? palette.dim : colors.stroke;
  const trackColor = bar.tone === "warm" ? palette.warmSoft : palette.faint;
  svg(group, "rect", {
    x: num(bar.trackX),
    y: num(bar.y),
    width: num(bar.trackWidth),
    height: num(bar.height),
    rx: num(bar.height / 2),
    fill: trackColor,
  });
  if (bar.fillWidth > 1) {
    svg(group, "rect", {
      x: num(bar.trackX),
      y: num(bar.y),
      width: num(Math.max(bar.height, bar.fillWidth)),
      height: num(bar.height),
      rx: num(bar.height / 2),
      fill: fillColor,
    });
  }
  return group;
}

/**
 * Stacked live event log rows with timestamp, optional semantic tag, and summary.
 */
export function eventLog({
  x,
  y,
  width = 210,
  title = "EVENT LOG",
  items = [],
  rowHeight = 46,
  maxItems = 5,
} = {}) {
  const shown = (Array.isArray(items) ? items : []).slice(0, maxItems).map((item, index) => ({
    y: y + 20 + index * rowHeight,
    time: item.time || "",
    text: item.text || "",
    tag: item.tag || "",
    tone: item.tone || "neutral",
    highlight: Boolean(item.highlight),
    opacity: item.opacity == null ? 1 : clamp(item.opacity),
  }));
  return { x, y, width, title, rowHeight, items: shown };
}

export function drawEventLog(parent, log, { palette = P, opacity = 1 } = {}) {
  if (!log || opacity <= 0.001) return null;
  const group = svg(parent, "g", { opacity: num(opacity) });
  if (log.title) {
    drawText(group, {
      x: log.x,
      y: log.y,
      text: log.title,
      size: 10.5,
      weight: 700,
      color: palette.dim,
      tracking: "0.08em",
      font: TYPE.sans,
    });
  }
  for (const row of log.items) {
    if (row.opacity <= 0.01) continue;
    const rg = svg(group, "g", { opacity: num(row.opacity) });
    if (row.highlight) {
      svg(rg, "rect", {
        x: num(log.x - 8),
        y: num(row.y - 12),
        width: num(log.width + 16),
        height: num(log.rowHeight - 6),
        rx: 8,
        fill: palette.accentSoft,
      });
    }
    drawText(rg, {
      x: log.x,
      y: row.y + 3,
      text: row.time,
      size: 10.5,
      weight: 600,
      color: palette.dim,
      font: TYPE.sans,
    });
    if (row.tag) {
      const colors = toneColors(row.tone, palette);
      const tw = estimatePillWidth(row.tag, false, 14);
      const tx = log.x + (row.time ? 44 : 0);
      svg(rg, "rect", {
        x: num(tx),
        y: num(row.y - 9),
        width: num(tw),
        height: 16,
        rx: 8,
        fill: colors.fill,
      });
      drawText(rg, {
        x: tx + tw / 2,
        y: row.y + 2.5,
        text: row.tag,
        size: 10,
        weight: 600,
        color: colors.ink,
        anchor: "middle",
        font: TYPE.sans,
      });
    }
    drawText(rg, {
      x: log.x,
      y: row.y + 21,
      text: row.text,
      size: 12.5,
      weight: 500,
      color: palette.text,
      font: TYPE.sans,
    });
  }
  return group;
}

/**
 * Minimalist phone bezel with chat bubbles, designed to open full-frame
 * as a relatable user hook and optionally dock via Explain.cornerStow.
 */
export function phoneMockup({
  x,
  y,
  width = 230,
  height = 420,
  header = "Today",
  messages = [],
  typing = 0,
} = {}) {
  return {
    x,
    y,
    width,
    height,
    header,
    messages: Array.isArray(messages) ? messages.slice() : [],
    typing: clamp(typing),
    box: { cx: x + width / 2, cy: y + height / 2, w: width, h: height },
  };
}

export function drawPhoneMockup(parent, phone, { palette = P, opacity = 1 } = {}) {
  if (!phone || opacity <= 0.001) return null;
  const group = svg(parent, "g", {
    transform: `translate(${num(phone.x)} ${num(phone.y)})`,
    opacity: num(opacity),
  });
  svg(group, "rect", {
    x: 0,
    y: 4,
    width: num(phone.width),
    height: num(phone.height),
    rx: 28,
    fill: "#0f172a",
    opacity: "0.07",
  });
  svg(group, "rect", {
    x: 0,
    y: 0,
    width: num(phone.width),
    height: num(phone.height),
    rx: 28,
    fill: palette.card,
    stroke: palette.panelStroke,
    "stroke-width": "2",
  });
  const notchW = Math.min(58, phone.width * 0.26);
  svg(group, "rect", {
    x: num((phone.width - notchW) / 2),
    y: 12,
    width: num(notchW),
    height: 12,
    rx: 6,
    fill: palette.text,
  });
  if (phone.header) {
    drawText(group, {
      x: phone.width / 2,
      y: 48,
      text: phone.header,
      size: 11.5,
      weight: 500,
      color: palette.dim,
      anchor: "middle",
      font: TYPE.sans,
    });
  }
  let cy = 68;
  const maxBubbleW = phone.width - 42;
  for (const msg of phone.messages) {
    const shown = msg.opacity == null ? 1 : clamp(msg.opacity);
    if (shown <= 0.01) continue;
    const isUser = msg.from !== "agent";
    const lines = Array.isArray(msg.lines) ? msg.lines : String(msg.text || "").split("\n");
    const longest = Math.max(...lines.map((line) => line.length), 4);
    const bw = Math.min(maxBubbleW, Math.max(58, longest * 7.6 + 24));
    const bh = lines.length * 18 + 16;
    const bx = isUser ? phone.width - 16 - bw : 16;
    const bg = svg(group, "g", { opacity: num(shown) });
    svg(bg, "rect", {
      x: num(bx),
      y: num(cy),
      width: num(bw),
      height: num(bh),
      rx: 14,
      fill: isUser ? palette.accent : palette.faint,
    });
    lines.forEach((line, idx) => {
      drawText(bg, {
        x: bx + 12,
        y: cy + 20 + idx * 18,
        text: line,
        size: 12.5,
        weight: 500,
        color: isUser ? "#ffffff" : palette.text,
        font: TYPE.sans,
      });
    });
    cy += bh + 10;
  }
  if (phone.typing > 0.01) {
    const bx = 16;
    svg(group, "rect", {
      x: num(bx),
      y: num(cy),
      width: 54,
      height: 26,
      rx: 13,
      fill: palette.faint,
      opacity: num(phone.typing),
    });
    for (let i = 0; i < 3; i++) {
      const pulse = 0.4 + 0.6 * Math.abs(Math.sin((phone.typing * 4 + i * 0.65) * Math.PI));
      drawCircle(group, {
        x: bx + 15 + i * 12,
        y: cy + 13,
        r: 3,
        fill: palette.secondary,
        opacity: phone.typing * pulse,
      });
    }
  }
  return group;
}
