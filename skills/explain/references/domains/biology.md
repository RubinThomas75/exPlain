# Biology video

Use this pipeline for cells, molecules, and physiology. Read the [video contract](../video.md), the [style guide](../style.md), and the [component API](../components.md). Lock the narration and the sources before drawing. This build renders one style: a crisp schematic on the `manim` palette. Molecules are ellipses and even bilayers, not wobbling blobs. A spike or any other graph is `plotFunction`. `biologySchematic` remains an optional palette. Do not fall back to a muddy navy with every pastel at once.

## Stages

1. **Source grounding.** `concept.claim`, `sources` (`id` and `claim`), `unknowns`, and `artistic_license`. Every beat lists `source_ids` that point at those sources. If the mechanism is uncertain, keep the schematic and say so in the license note. Do not invent a measured scale for a magnified cartoon.
2. **Objectives and misconceptions.** Two to four objectives. A misconception checklist: each entry has a visual counter, not only a spoken correction. For the pump, "suction" is countered by misses before the bind, and "it is a channel" is countered by a pump label beside a closed channel that never opens. Record the principles the video has to show (`no-agency`, `many-misses`, `no-suction`, `energy-source`, and so on). Background ions keep moving on every beat.
3. **Narration first.** Write the spoken lines before the scene. One takeaway per beat. One process step per beat, with a hold after a bind or a release.
4. **Scene plan.** Establish the recognizable scale, zoom to the mechanism, step through the process in causal order, then recap. When the mechanism is a counted pump, `stoichiometry` (`na_out`, `k_in`, `atp`) is what the scene counts. Omit it for a mechanism that is not that pump. `scale` declares the cell in micrometers and in world units so the overview scale bar is derived from the camera. The close-up is labeled magnified and not to scale; a nanometer bar on a schematic pump would be a false measurement. `time_scale.mode` is `slowed` or `real-time`, and a slowed video says so on screen. Prefer one continuous camera from the wide cell into the mechanism over a hard cut between those views. Change `composition` between beats.
5. **Author from the library.** Cell, organelle, membrane bilayer, channel, protein (a crisp ellipse), ligand, binding pose, DNA helix, process cycle, plus the shared camera, scale bar, and `plotFunction` when a quantity is a graph. Strokes do not use `noise`. The default camera is locked; a scale change is a `cornerStow`, not a shaky zoom. No `Math.random`. The pump is not drawn as an open pore.
6. **Animatic, then audio.** Preview with draft timing before committing to a read. One WAV per beat. If a bind cannot settle inside the line plus the 12-frame pad, split the beat.
7. **Checks, in order.** `python3 -m explain.video_domains` (schema, stoichiometry fields, sources, license, palette). Accuracy against the evidence pack: counts, direction, energy source, and which side of the membrane is which. Exporter rewind check. A frame from each beat against the narration, including the license note.
8. **Export.** The same exporter as every other domain.
9. **Repair.** Fix the failing stage only.

## Worked example

[The sodium-potassium pump](../../../../examples/sodium-potassium-pump/storyboard.json) follows the OpenStax Biology for AP Courses account of the pump (section 5.3): three sodium ions out, two potassium ions in, one ATP. The overview scale bar uses a 20 µm cell. The close-up drops that bar and says the magnification is not to scale. The license note stays on screen.

## Deferred

Goodsell mesoscale and atomic close-up palettes, vesicles, RNA strands, polymerase and ribosome walks, cytoskeleton motors, signal cascades, and ribbon or CPK protein detail. Add a module function and a registry entry when a video needs one. Do not describe an unimplemented style as available.
