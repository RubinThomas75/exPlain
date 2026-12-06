# Style addendum: entropy, 14:00–18:00

3Blue1Brown, "How to invent entropy". Primary 2D reference alongside gradient descent. The last stretch of the clip is a deliberate silent letter-by-letter prediction, not a broken download.

Hex values below are estimates from the picture. The manim constants are the source of truth.

## Palette

- Background `#000000`. Text `#FFFFFF`. Axes and inactive items `#888888`.
- Cyan / blue is information. Green is probability, kept distinct by hue. Yellow is an attention box only.
- One concept keeps one color for the whole video.

## Shapes and equations

- Bars are solid fills with no stroke. Pies are a thin grey ring, a dark base, and a green wedge. Axes are about 1px grey. Curves are 2–3px.
- Off-focus objects are stowed or removed, not left shivering.
- Computer Modern. An operation fades in around terms that slide aside (`texMorph`). Equivalent forms transform by matching glyphs.

## Camera

- Locked in this segment. Instead of panning, the current picture shrinks into a corner (`cornerStow`) or fades, and the new idea appears in the center.
- Reconciled with gradient descent: the default is locked. A smooth frame move is a rare exception, never noise.

## Continuity and binding

- Objects persist. Blocks from one scene become the ticks of the next.
- One value tracker drives every linked shape. Information can be a bar's height and probability the wedge of a pie, and they move together because they share the number (`bindValue`).
- Holds run long enough to read a transformed equation. Focal points stay inside a wide margin. Labels sit on their shapes, in the same color, so there is no legend.

## Moves

1. Tex morph, 1 second, ease-in-out.
2. Draw the grid, lagged, about 1.5 seconds.
3. Plot the curve left to right by arc length, about 2 seconds. Discrete bars may precede the curve.
4. Yellow box, 0.5 seconds.
5. Proportional grow from the base edge, about 1.5 seconds.
6. Pie wedge driven by the tracker, about 1.5 seconds.
7. Corner stow, scale about a half, 1.2 seconds.
8. Data cascade of bars, lag ratio about 0.05.
9. A letter drops into its slot, about 0.4 seconds, a gentle settle.
10. Squish on one axis to show compression, about 1 second.

A tracer dot may ride the curve with a live coordinate readout.
