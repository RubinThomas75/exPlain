# Software video

Use this pipeline for code, systems, products, and other mechanisms whose pictures are objects moving through a design. The shared [video contract](../video.md) still applies: measured narration, a self-contained scene, and a seek that matches playback.

## Stages

1. **Question and evidence.** Start from the reader's question and the sources that support the mechanism. Record the passages behind important claims.
2. **One path.** Follow an object through the mechanism, compare two outcomes under the same conditions, or show how an intervention changes a result. A repository overview can follow one representative workflow and say which parts it covers. The [home timeline storyboard](../../../../examples/home-timeline.md) is one approach.
3. **Scene plan.** For each beat, write the takeaway, narration, starting image, action, and ending image. Check the action without sound. The viewer should see what changed and what caused it. Give the significant object a consistent shape or color.
4. **Author the scene.** Software scenes are custom. Use the shared component module when a camera move, label, or highlight would otherwise be rewritten, and leave the domain-specific picture to the scene. The [v1 graph](../../../../v1_componenets/README.md) remains a reference for small system maps, not the default renderer.
5. **Narration and timing.** One WAV per beat. The exporter measures the clips, adds the 12-frame pad, and injects `start` and `frames`.
6. **Checks.** Schema (narration on every beat), the action still reads with the sound off, the exporter's rewind check, and a frame from each beat against the spoken line.

## Storyboard

A software storyboard is the existing plan: a `beats` array and a `narration` string per beat. `domain` may be omitted or set to `"software"`. Add fields the scene reads. Do not invent a component list the scene does not use.

[How exPlain works](../../../../examples/how-explain-works/storyboard.json) is the worked example.
