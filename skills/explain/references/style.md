# 3Blue1Brown style

This is the default for software, math, and biology. The source notes live in [the short spec](../../../evals/style/3b1b-short.md), [the gradient-descent addendum](../../../evals/style/gradient-descent.md), and [the entropy addendum](../../../evals/style/entropy.md).

The picture is flat 2D on `#000000`. Type is Computer Modern (`Explain.TYPE`, injected by `installFonts`). Strokes are crisp vectors at manim widths: axes about 1px grey, curves 2.5px (`Explain.STROKE.curve`). No roughen, jitter, `idle`, or `cameraDrift`. `noise` is not applied to outlines.

## Camera

`lockedCamera()` is the default. To make room, `cornerStow` shrinks the current picture into a corner. A `cameraFrame` keyframe list is allowed only as one deliberate smooth move, and it must not reverse during a hold.

## Graphs

Every curve is `plotFunction(axes, f, {domain, reveal, color})` on an `axesGeometry` frame. The function is sampled adaptively, asymptotes split the path, and `reveal` follows arc length via `plotReveal` (1.5–2.5 seconds, `smooth`). Order: axes, then the curve, then a label in the curve's color. `drawTracer` and `areaUnderCurve` use that same transform. Do not hand-draw a path.

## Color and binding

Blue `#58C4DD` is positive, red `#FC6255` is negative, green `#83C167` is a good or low value, yellow `#FFFF00` is attention only. `signedInk` maps sign to hue and magnitude to opacity. `bindValue` drives every linked shape from one number, so a bar and a readout cannot drift apart.

## Motion

`smooth` is manimlib's rate function (zero first and second derivatives at the ends). `writeGlyph` is Write. `drawBorderThenFill` is the 2 second border-then-fill. `laggedStart` uses lag ratio 0.05. `texMorph` slides matching glyphs over 1 second. Holds of 1–2 seconds after a new object are part of the style. The renderer stays the seekable HTML scene. Manim's timings and colors are ported into this core. Shelling out to manim or to LaTeX for each frame would drop the rewind check.

## Named moves

Grid unroll, isolate, layer cascade, target highlight, braced list, value color, panel slide, character pop, weight cells, and training flicker are in the shared module, along with corner stow, proportional grow, squish, and typing drop. Training flicker recolors. It does not move geometry.
