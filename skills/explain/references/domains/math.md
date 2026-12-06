# Math video

Use this pipeline when the picture is a quantity, a graph, a geometric object, or an equation changing. Read the [video contract](../video.md) and the [component API](../components.md). Ground the claims before drawing.

## Stages

1. **Concept and correctness.** Write `concept.claim`, the derivation, and a worked example. Put the symbolic claim in `checks`. A derivative uses `expression`, `derivative`, `quotient`, `samples`, and `concrete` when a number is on screen (`kind` may be omitted or `"derivative"`). A series uses `kind: "series"`, `term`, `index`, and `partial_sums`. Run `python3 -m explain.video_domains path/storyboard.json`. SymPy must agree. Do not draw a curve or a partial sum the check does not support.
2. **Prerequisites and misconceptions.** Each prereq is `taught` in an early beat or marked `assumed`. Each misconception names the later beat that answers it. The derivative example assumes "slope is rise over run" and answers "the height of the point is the slope" with a readout that moves while the point stays put.
3. **Scene plan.** Hook, then intuition, then a concrete example, then the general statement, then a recap. One takeaway and one visible change per beat. Do not unfold a full derivation in a single beat.
4. **Storyboard and notation.** Beats carry `narration`, `takeaway`, `components`, and — when algebra is on screen — `latex` or `latex_steps`. `color_bind` gives each entity one color, used for the symbol, the curve, the vector, and the readout. Introduce a symbol before it is used. `h` appears with the secant, `x = 2` with the concrete quotient, and the bare `x` with the general step. `cues` record which spoken phrase should trigger a change. Until word-level timestamps exist, place those changes as fractions of the beat in the same order as the narration.
5. **Author from the library.** The palette is `manim`. Use `Explain.axesGeometry` and `Explain.plotFunction` for every graph. Pass the axes object into `plotFunction` so the curve lands on the same ticks. Reveal with `plotReveal` (about 2 seconds, arc length, `smooth`). Then `drawTracer` and, when the narration is about accumulation, `areaUnderCurve` with `upTo` set to the tracer's `mathX`. Do not hand-draw a curve, do not sample `f` yourself, and do not put a path string in the scene. Equations go through `layoutTex` / `texMorph`, in `TYPE.math`. The supported markup is `\frac{num}{den}`, `\cdot`, `\cdots`, `\sum_{}^{}`, `\infty`, `\to`, `{groups}`, parentheses, `^`, and `_`. A parenthesized group takes a following superscript, so `(2+h)^2` squares the group. The camera stays `lockedCamera` unless one beat needs a single smooth keyframed move. `cornerStow` is how a previous picture makes room.
6. **Narration and timing.** One WAV per beat. The exporter sets the clock. The 12-frame pad is the hold after the line.
7. **Checks, in order.** Domain schema and SymPy (`python3 -m explain.video_domains`). The scene's plotted function must be the checked expression (the derivative example plots `x * x` because `checks.expression` is `x**2`). Exporter rewind check. Then a frame from each beat against the narration: the hook has no formula, the concrete steps end at the numeric limit, the general steps end at the derivative.
8. **Export.** [export_video.py](../../../../renderers/video/export_video.py), unchanged contract. Pass the scene; the components marker is inlined automatically.
9. **Repair.** Fix the failing stage and rerun it. Do not redraw a scene whose SymPy check failed.

## Worked example

[The derivative of x squared](../../../../examples/derivative-x2/storyboard.json) uses `color_bind` for `x`, `h`, and the slope. The secant shrinks after `h` is introduced. The concrete steps are the quotient at 2, the expansion, `4+h`, and `4`. The general steps end at `2x`. The recap states `\frac{d}{dx}x^2=2x`.

## Deferred

Riemann sums, area under a curve, complex planes, matrix maps, unit squares, angle marks, a full TeX engine, word-level bookmark timing, and automatic overlap lint. Add a component to `components/math/math.mjs` and the registry when one of those becomes the picture a video needs.
