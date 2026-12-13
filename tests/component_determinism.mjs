import assert from "node:assert/strict";
import * as Explain from "../components/shared/core.mjs";
import * as MathParts from "../components/math/math.mjs";
import * as Biology from "../components/biology/biology.mjs";
import * as Software from "../components/software/software.mjs";
import * as Product from "../components/product/product.mjs";

function same(label, build) {
  assert.deepEqual(build(), build(), label);
}

same("noise", () => Explain.noise(11, "na-0", 1.7, 2));
assert.notEqual(Explain.noise(11, "na-0", 1.7), Explain.noise(11, "na-1", 1.7));
assert.ok(Math.abs(Explain.noise(3, "a", 0.2)) <= 1);

const keys = [
  { t: 0, cx: 100, cy: 100, zoom: 1 },
  { t: 2, cx: 300, cy: 180, zoom: 2 },
];
same("camera", () => Explain.cameraFrame(keys, 1));
assert.equal(Explain.easeOutExpo(0), 0);
assert.equal(Explain.easeOutExpo(1), 1);
assert.ok(Explain.easeOutExpo(0.5) > 0.9);
assert.equal(Explain.easeOutBack(0), 0);
assert.equal(Explain.easeOutBack(1), 1);
assert.ok(Explain.easeOutBack(0.7) > 1);
assert.equal(Explain.spring(0), 0);
assert.ok(Explain.spring(0.3) > 1);
assert.ok(Math.abs(Explain.spring(2) - 1) < 1e-6);
same("spring", () => Explain.spring(0.3, { stiffness: 180, damping: 16 }));
assert.ok(Explain.stagger(0.2, 0, 0, 0.08, 0.4) > Explain.stagger(0.2, 2, 0, 0.08, 0.4));
assert.equal(Explain.strokeReveal(100, 0).dasharray, "0.00 100.00");
assert.equal(Explain.strokeReveal(100, 1).dasharray, "100.00 100.00");
assert.equal(Explain.strokeReveal(100, 1).dashoffset, "0.00");
const held = { cx: 10, cy: 20, zoom: 2 };
assert.deepEqual(Explain.cameraDrift(held, 1.2, 4, 6), held);
assert.deepEqual(Explain.idle(1, "camera", 3, 8), { x: 0, y: 0, turn: 0 });
assert.equal(Explain.smooth(0), 0);
assert.equal(Explain.smooth(1), 1);
assert.ok(Math.abs(Explain.smooth(0.5) - 0.5) < 1e-12);
assert.ok(Math.abs(Explain.smooth(0.25) - 0.103515625) < 1e-9);
assert.equal(Explain.thereAndBack(0.5), 1);
assert.equal(Explain.composition("pictureOnly").caption, null);
assert.throws(() => Explain.composition("slideshow"));
const mid = Explain.cameraFrame(keys, 1);
const eased = Explain.cameraFrame(keys, 1, Explain.easeOutExpo);
assert.ok(eased.zoom > mid.zoom);
assert.ok(mid.zoom > 1 && mid.zoom < 2);
assert.deepEqual(Explain.cameraFrame(keys, 0), { cx: 100, cy: 100, zoom: 1 });
assert.equal(Explain.hold(1, 0.5, 1.5), 1);
assert.equal(Explain.hold(0, 0.5, 1.5), 0);
assert.deepEqual(Explain.stepped(0, 0, 4, 4, 0.2), { index: 0, next: 0, blend: 0 });

const callout = Explain.calloutGeometry({ text: "sodium potassium pump protein", anchor: { x: 10, y: 10 }, maxWords: 3 });
assert.equal(callout.overLimit, true);
assert.equal(callout.words, 4);
assert.equal(callout.text.split(" ").length, 3);

const bar = Explain.scaleBar({ zoom: 1, micrometersPerWorldUnit: 0.04, targetPx: 120 });
assert.ok(bar.px > 36 && bar.px < 240);
same("scale", () => Explain.scaleBar({ zoom: 2.4, micrometersPerWorldUnit: 0.04 }));

const axes = MathParts.axesGeometry({
  origin: { x: 100, y: 400 }, xRange: [-1, 3], yRange: [-1, 5], xLength: 300, yLength: 200,
});
const curve = MathParts.functionCurve({ fn: (x) => x * x, domain: [-1, 2], reveal: 0.5, c2p: axes.c2p, axes });
same("curve", () => curve.d);
assert.ok(curve.d.startsWith("M"));
const plotted = Explain.plotFunction(axes, (x) => x * x, { domain: [0, 2], reveal: 1 });
let worst = 0;
for (const piece of plotted.pieces) {
  for (let i = 1; i < piece.points.length; i++) {
    const left = piece.points[i - 1];
    const right = piece.points[i];
    for (const s of [0, 0.5, 1]) {
      const x = left.mathX + (right.mathX - left.mathX) * s;
      const pixel = axes.c2p(x, x * x);
      const ix = left.x + (right.x - left.x) * s;
      const iy = left.y + (right.y - left.y) * s;
      worst = Math.max(worst, Math.hypot(ix - pixel.x, iy - pixel.y));
    }
  }
}
assert.ok(worst < 1, `curve left the function by ${worst}px`);
const halfway = Explain.plotFunction(axes, (x) => x * x, { domain: [0, 2], reveal: 0.5 });
assert.ok(halfway.tracer.mathX > 1.02, "reveal follows arc length, not x");
const split = Explain.plotFunction(axes, (x) => 1 / x, { domain: [-2, 2], reveal: 1 });
assert.ok(split.pieces.length >= 2);
for (const piece of split.pieces) {
  for (let i = 1; i < piece.points.length; i++) {
    assert.ok(piece.points[i - 1].mathX * piece.points[i].mathX > 0);
  }
}
assert.ok(Explain.areaUnderCurve(axes, (x) => x * x, { domain: [0, 2] }).area > 2);
const quotient = MathParts.differenceQuotient((x) => x * x, 2, 0.25);
assert.ok(Math.abs(quotient - (4 + 0.25)) < 1e-9);

const layout = MathParts.layoutTex("\\frac{(2+h)^2-2^2}{h}", { size: 40, colorMap: { h: "#7ec8e3" }, color: "#fff" });
same("layout", () => layout.glyphs.map((glyph) => [glyph.key, glyph.x, glyph.y, glyph.color]));
assert.ok(layout.glyphs.some((glyph) => glyph.text === "h" && glyph.color === "#7ec8e3"));
assert.ok(layout.glyphs.some((glyph) => glyph.bar));
const morphed = MathParts.morphTex("4+h", "4", 0, { size: 40, color: "#fff" });
const start = MathParts.layoutTex("4+h", { size: 40, color: "#fff" });
const four = start.glyphs.find((glyph) => glyph.key === "4#0");
const moved = morphed.glyphs.find((glyph) => glyph.key === "4#0");
assert.equal(moved.x, four.x);
assert.equal(moved.y, four.y);
assert.throws(() => MathParts.layoutTex("\\frac{1}"));
const summed = MathParts.layoutTex("\\sum_{k=1}^{n}\\frac{1}{k}", { size: 36, color: "#fff" });
assert.ok(summed.glyphs.some((glyph) => glyph.text === "∑"));
assert.ok(MathParts.layoutTex("1+\\cdots", { size: 28, color: "#fff" }).glyphs.some((glyph) => glyph.text === "⋯"));
assert.throws(() => MathParts.layoutTex("\\notACommand"));

const poseArgs = {
  seed: 4, id: "na", t: 1.2, home: { x: 0, y: 0 }, site: { x: 30, y: 10 }, exit: { x: 30, y: -20 },
  missAt: [0.4, 0.8], bindAt: 2, releaseAt: 3,
};
same("pose", () => Biology.bindingPose(poseArgs));
const bound = Biology.bindingPose({ ...poseArgs, t: 2.4 });
assert.ok(Math.hypot(bound.x - 30, bound.y - 10) < 0.5);
assert.ok(bound.bound > 0.99);
const misses = Biology.plannedMisses(9, "na", [0.2, 0.5], 0, 2);
assert.deepEqual(misses, Biology.plannedMisses(9, "na", [0.2, 0.5], 0, 2));
assert.ok(misses[0] < misses[1]);
assert.ok(misses[0] > 0 && misses[1] < 2);

const homes = Biology.scatterHomes(5, 4, {
  x: 0, y: 0, w: 100, h: 80,
  inside: (x, y) => Biology.ellipseContains(50, 40, 40, 30, x, y),
});
assert.equal(homes.length, 4);
same("field", () => Biology.brownianField({ homes, seed: 5, t: 0.8, radius: 6 }));
const helixA = Biology.dnaHelix({ x: 0, y: 0, length: 80, t: 0.2 });
const helixB = Biology.dnaHelix({ x: 0, y: 0, length: 80, t: 1.2 });
assert.equal(helixA.backboneA[3].y, helixB.backboneA[3].y);
const spun = Biology.dnaHelix({ x: 0, y: 0, length: 80, t: 0, phase: 1.2 });
assert.notEqual(helixA.backboneA[3].y, spun.backboneA[3].y);
const blobA = Biology.proteinBlob({ x: 1, y: 2, rx: 20, ry: 30, seed: 2, t: 0.4 });
const blobB = Biology.proteinBlob({ x: 1, y: 2, rx: 20, ry: 30, seed: 9, t: 4 });
assert.equal(blobA.d, blobB.d);
assert.equal(Biology.membraneBilayer({ x: 0, y: 0, t: 0.2, jiggle: 4 }).heads[0].y,
  Biology.membraneBilayer({ x: 0, y: 0, t: 2.2, jiggle: 4 }).heads[0].y);
same("helix", () => Biology.dnaHelix({ x: 10, y: 4, t: 0.5 }));
same("blob", () => Biology.proteinBlob({ x: 1, y: 2, rx: 20, ry: 30, seed: 2, t: 0.4 }).d);
assert.equal(Biology.channelState("open"), 1);
assert.equal(Biology.channelState("closed"), 0);
const pump = Biology.transporterGeometry({ x: 0, y: 0, conformation: 0, seed: 1, t: 0 });
const flipped = Biology.transporterGeometry({ x: 0, y: 0, conformation: 1, seed: 1, t: 0 });
assert.ok(flipped.pocket.y < pump.pocket.y);

const route = [
  { p0: { x: 0, y: 0 }, c1: { x: 10, y: 0 }, c2: { x: 10, y: 20 }, p1: { x: 30, y: 20 } },
];
same("route", () => Software.pointAlongCurves(route, 0.35));
const routeStart = Software.pointAlongCurves(route, 0);
const routeEnd = Software.pointAlongCurves(route, 1);
assert.ok(routeEnd.x > routeStart.x);
same("packet", () => Software.fanoutPacket({ travel: 0.62, splitX: 10, targetX: 80, fromY: 0, rowY: 30 }));
const code = Software.codePanel({ x: 0, y: 0, lines: ["one", "two", "three"], reveal: 0.5 });
assert.deepEqual(code.lines, ["one", "two"]);
assert.equal(Software.codePanel({ x: 0, y: 0, lines: ["one"], reveal: 0 }).lines.length, 0);
same("dots", () => Software.dotField({ x: 10, y: 10, width: 80, height: 40 }).length);
assert.equal(Software.nodeGeometry({ x: 1, y: 2, symbol: "code", label: "run" }).symbol, "code");

const line = MathParts.numberLine({ x: 0, y: 10, length: 100, min: 0, max: 1, step: 0.5, value: 0.25 });
assert.equal(line.n2p(0.25), 25);
assert.deepEqual(MathParts.stepHighlight(["curve", "point"], ["point"], 0.3), { curve: 0.3, point: 1 });

same("productCard", () => Product.surfaceCard({ x: 40, y: 80, width: 220, height: 180, title: "Agent", active: 0.7 }));
const pill = Product.appPill({ x: 10, y: 20, label: "heating.set(21 °C)", mono: true, active: 1 });
assert.equal(pill.mono, true);
assert.equal(pill.active, 1);
const flow = Product.messageFlow({ from: { x: 0, y: 0 }, to: { x: 200, y: 40 }, progress: 0.5, label: "hi" });
same("productFlow", () => Product.messageFlow({ from: { x: 0, y: 0 }, to: { x: 200, y: 40 }, progress: 0.5, label: "hi" }));
assert.ok(flow.pill.x > 0 && flow.pill.x < 200);
assert.ok(flow.pill.opacity > 0.9);
const tbar = Product.timelineBar({ x: 100, y: 50, width: 500, progress: 0.4, skip: { from: 0.5, to: 0.7, label: "+3 days" } });
assert.equal(tbar.playheadX, 300);
assert.equal(tbar.skip.x1, 350);
assert.equal(tbar.skip.x2, 450);
const mbar = Product.metricBar({ x: 0, y: 0, width: 200, label: "Warmth", value: 0.5, max: 1, labelWidth: 80 });
assert.equal(mbar.fillWidth, 60);
const elog = Product.eventLog({ x: 0, y: 0, items: [{ time: "07:42", text: "Cold" }, { time: "07:43", text: "Heat" }], maxItems: 1 });
assert.equal(elog.items.length, 1);
const phone = Product.phoneMockup({ x: 100, y: 100, width: 200, height: 400, messages: [{ from: "user", text: "Help!" }] });
assert.deepEqual(phone.box, { cx: 200, cy: 300, w: 200, h: 400 });

console.log("component determinism ok");
