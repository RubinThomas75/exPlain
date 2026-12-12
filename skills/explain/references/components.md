# Scene components

Scenes are pure functions of time. `window.__seek(seconds)` may run at any time, including a seek backward. Positions, opacity, camera, and text all come from `t`, the storyboard, and a declared `seed`. Do not call `Math.random`, read `Date.now` inside the seek, or add a velocity onto last frame's position.

Shared helpers: `progress`, `smooth` (manim's bezier ease-in-out), `linear`, `doubleSmooth`, `thereAndBack`, `play`, `laggedStart`, `writeGlyph`, `drawBorderThenFill`, `indicate`, `plotFunction`, `plotReveal`, `bindValue`, `cornerStow`, `hold`, `beatClock`. `smooth` is the default rate. `idle` and `cameraDrift` are disabled and return no motion.

`cameraFrame(keyframes, t)` eases explicit `{t, cx, cy, zoom}` keyframes with `smooth`. `lockedCamera()` is the frame to use unless a beat truly needs one move. `cameraTransform` is the SVG transform for a 1280×720 stage.

`plotFunction(axes, f, {domain, reveal, color})` samples `f`, including extra samples where the curvature is high, and splits the path at asymptotes. `reveal` is a fraction of arc length. `plotReveal(t, start, duration)` eases that fraction over 1.5 to 2.5 seconds. `drawPlot`, `drawTracer`, `areaUnderCurve`, and `curveLabelAnchor` use the same `axes.c2p` as `drawAxes`. Do not build a curve from a hardcoded path or a list of freehand points.

`bindValue(value, bindings)` is the value tracker: every derived shape is a function of that one number. `cornerStow` shrinks a box into a corner instead of panning. `texMorph` slides matching equation glyphs and fades new operators in around them.

`strokeReveal(length, reveal)` is the dash array and offset that draws a stroke on. `polylineLength` and `pointAlongPolyline(points, fraction)` measure a polyline. `composition(name)` is `pictureOnly`, `topCenter`, `leftColumn`, `rightRail`, or `bottomCenter`. `TYPE.math`, `TYPE.display`, `TYPE.label`, `TYPE.sans`, and `TYPE.mono` are the font stacks. Math type prefers Latin Modern Roman; product scenes use `TYPE.sans` and `TYPE.mono`.

Palettes are `palette(name)`: `manim`, `biologySchematic`, `software`, `product`, `paper`, `dusk`. The registry lists them. Pass colors into components. A scene may bind entities with `color_bind`. It should not invent a second full palette of unnamed hex values.

## How a scene gets the code

Component modules are ES modules so tests can import them. The exporter inlines them into one classic script when the scene contains a single marker:

```html
<!--EXPLAIN_COMPONENTS shared math-->
<!--EXPLAIN_TIMELINE-->
```

List the domain module. `shared` is pulled in automatically if something imports it, and naming it is fine too. After inlining, the scene script calls `Explain`, `ExplainSoftware`, `ExplainProduct`, `ExplainMath`, or `ExplainBiology`. The marker stays out of the recording. A scene with no marker is left untouched.

To add a domain (physics, chemistry, anything else): add `components/<domain>/<domain>.mjs`, a pipeline note under `skills/explain/references/domains/`, and entries in `components/registry.json` for the module, the domain, and the component ids. Reuse the camera, timeline, labels, highlight, noise, scale bar, and license note. Do not copy them.

## Shared

| Id | Function | Role |
| --- | --- | --- |
| camera | `cameraFrame` | Explicit pan and zoom keyframes. `{t, cx, cy, zoom}`. Default frame is `lockedCamera`. |
| plot | `plotFunction` | `(axes, f, {domain, reveal, color})`. Adaptive samples, arc-length Create, 2.5px stroke. |
| valueTracker | `bindValue` | One number, and the shapes derived from it. |
| cornerStow | `cornerStow` | Shrink and park a box. `cornerStowTransform` is the SVG transform. |
| callout | `calloutGeometry` | `{text, anchor, place, gap, maxWords}`. Leader line plus a short label. `overLimit` is true past `maxWords` (3 by default). |
| highlight | `focusOpacity` | Dim ids that are not in `focusIds`. `DIM` is 0.3. |
| scaleBar | `scaleBar` | `{zoom, micrometersPerWorldUnit, targetPx, unit}`. Length snaps to 1, 2, or 5 × 10ⁿ and stays near `targetPx`. |
| timeScale | `timeScaleCaption` | `{mode: "slowed" or "real-time", detail}`. |
| licenseNote | `licenseNote` | `{message, severity}`. Refuses an empty message. |
| caption | `caption` | Takeaway placement `{text, x, y, size}`. |

Drawing helpers (`drawText`, `drawLine`, `drawCircle`, `drawPath`, `drawCallout`, `drawScaleBar`, `drawLicense`, `drawTimeScale`, `svg`, `clear`) write the geometry into an SVG parent. They do not remember previous frames.

## Software

All four domains call the shared module above. Software adds the objects a system diagram needs.

| Id | Function | Role |
| --- | --- | --- |
| documentSheet | `documentSheet` | A source page. `{x, y, rotation, width, height}`. Rotation is around the sheet. |
| dotField | `dotField` | Dots on a stage rectangle, aligned to a fixed grid so a seek cannot shift them. |
| fanout | `fanoutGeometry` | Trunk, spine, branch lines, destination slots, and the packet's box. |
| requestArrow | `requestArrow` | `{x1, y1, x2, y2, progress}`. The packet sits at `progress` along the segment. `fanoutPacket` places one copy after the split. |
| route | `pointAlongCurves` | Arc-length point on a chain of cubics `{p0, c1, c2, p1}`. `routePath` is the SVG `d`. |
| browserPanel | `browserPanel` | Preview-window chrome. |
| videoPanel | `videoPanel` | Player chrome. `playhead` is 0..1 along the bar. |
| codePanel | `codePanel` | Code or terminal window. `reveal` shows a prefix of `lines`. Optional `prompt`. |
| node | `nodeGeometry` | Circle plus a symbol: `document`, `process`, `store`, `code`, `result`, `clock`. `symbolPath` returns the icon. |

## Product

Product scenes can call `Explain`, `ExplainSoftware`, and `ExplainProduct` on the light-canvas `product` palette.

| Id | Function | Role |
| --- | --- | --- |
| surfaceCard | `surfaceCard` | Elevated white product card or soft tinted `zone` container with optional active blue focus ring, badge, KPI readout, and status lines. |
| appPill | `appPill` | Rounded app/channel boundary pill (`Chat`, `Email`, `Calendar`) or monospace engineering tool-call chip (`mono: true`). |
| messageFlow | `messageFlow` | Smooth cubic connector with a traveling message or tool-call pill gliding at `progress` (0..1). |
| timelineBar | `timelineBar` | Persistent horizontal scenario timeline with playhead, milestones, optional hatched time-skip gap (`skip`), labels, and activity ticks. |
| metricBar | `metricBar` | Horizontal state meter with label and smooth semantic fill (`warm`, `accent`, `good`, `bad`). |
| eventLog | `eventLog` | Stacked live event feed rows with timestamp, optional semantic tag chip, and summary text. |
| phoneMockup | `phoneMockup` | Minimalist phone frame with chat bubbles and optional typing indicator, ready to dock into a corner via `Explain.cornerStow`. |

## Math

| Id | Function | Role |
| --- | --- | --- |
| numberLine | `numberLine` | `{x, y, length, min, max, step, value}`. `n2p(value)` places the pointer. |
| axes | `axesGeometry` | `{origin, xRange, yRange, xLength, yLength, xStep, yStep, minorEvery}`. Returns `c2p`, `p2c`, ticks, grid, and the two axes. |
| functionCurve | `functionCurve` | Thin wrapper around `plotFunction`. Prefer `plotFunction(axes, f, options)`. |
| texMorph | `texMorph` | `(fromTex, toTex, t, start, runTime, options)`. Matching glyphs slide. 1 second, ease-in-out. |
| vector | `vectorGeometry` | `{from, to, extend}` in pixel space. |
| equation | `layoutTex` | `{size, colorMap, color}`. Markup: `\frac`, `\cdot`, groups, parentheses, `^`, `_`. |
| equationMorph | `morphTex` | `(fromTex, toTex, s, options)`. Matched glyph keys move; unmatched glyphs fade. `morphLayouts` does the same for two layouts that were built separately. |
| brace | `bracePath` | `(x1, x2, y, depth)` underbrace. Empty when the span is tiny. |
| pinnedLabel | `pinnedLabel` | `{text, anchor, offset}`. |
| valueReadout | `tabularNumber` | Fixed digit slots so a changing decimal does not jitter. `drawValueReadout` anchors the decimal point. |
| stepHighlight | `stepHighlight` | `(ids, focusIds, dimOpacity)` maps each id to an opacity. |

`differenceQuotient(fn, x, h)` is the on-screen slope. A tiny `h` uses a symmetric difference so the readout can sit on the limit. The storyboard's SymPy check is what says that limit is the derivative.

## Biology

| Id | Function | Role |
| --- | --- | --- |
| cellCrossSection | `cellCrossSection` | `{cx, cy, rx, ry}` wall, interior, and nucleus. |
| organelle | `organelle` | `{kind, cx, cy, rx, ry, rotation}`. `mitochondrion` adds cristae. `vesicle` is the plain ellipse. |
| membraneBilayer | `membraneBilayer` | `{x, y, length, thickness, lipids, seed, t, jiggle, curvature, gaps}`. Head and tail positions come from `noise`. |
| channel | `channelGeometry` | `{x, y, state, seed, t, height}`. `state` is `open`, `closed`, `occluded`, or a number 0..1. `channelState` maps the names. |
| proteinBlob | `proteinBlob` | `{x, y, rx, ry, seed, t, jiggle}`. `transporterGeometry({x, y, conformation, seed, t})` is the pump: 0 opens to the cytoplasm, 1 opens outside, 0.5 is occluded. |
| ligand | `ligandStyle` | `na`, `k`, `atp`, `phosphate`. Color still comes from the palette. |
| bindingEvent | `bindingPose` | `{seed, id, t, home, site, exit, wanderRadius, missAt, missReach, bindAt, releaseAt}`. Misses lean toward the site and fall back. After `bindAt` the pose sits on `site` (move `site` with the conformation and the ion follows). `plannedMisses(seed, id, fractions, start, end)` jitters those fractions. |
| brownianField | `brownianField` | `{homes, seed, t, radius, timeScale, tag}`. Homes come from `scatterHomes(seed, count, region)`, not from `Math.random`. |
| dnaHelix | `dnaHelix` | `{x, y, length, amplitude, turns, t, phaseSpeed}`. Phase is `t * phaseSpeed`. |
| processCycle | `processCycle` | `{steps, current, cx, cy, r}`. `current` is the active step index. |

`nucleotide({x, y, phosphates})` is the ATP/ADP body used by the pump scene. The scene moves the transferred phosphate as a function of `t`.
