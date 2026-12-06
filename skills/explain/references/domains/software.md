# Software video

Use this pipeline for code, systems, products, and other mechanisms whose pictures are objects moving through a design. It uses the same shared core as math and biology: camera, `progress` / `smooth` / `hold`, callouts, highlight and dim, palettes, captions, and seeded noise. Read the [video contract](../video.md) and the [component API](../components.md). The software module adds documents, flows, panels, and nodes.

## Stages

1. **Question and evidence.** Start from the reader's question and the sources that support the mechanism. Record the passages behind important claims.
2. **One path.** Follow an object through the mechanism, compare two outcomes under the same conditions, or show how an intervention changes a result. A repository overview can follow one representative workflow and say which parts it covers. The [home timeline storyboard](../../../../examples/home-timeline.md) is one approach.
3. **Scene plan.** For each beat, write the takeaway, narration, starting image, action, and ending image. Check the action without sound. The viewer should see what changed and what caused it. Give the significant object a consistent shape or color. Set `domain` to `"software"`. `palette` may be `"software"` (a clean dark ink), `"paper"`, or `"dusk"`. Two software videos should not share a frame, a palette, and a title treatment just because they share a domain. Change `composition` between beats.
4. **Author from the library.** Marker: `<!--EXPLAIN_COMPONENTS shared software-->`. Draw sheets, fan-out, request arrows, routes, browser and video panels, and code panels from `ExplainSoftware`. Put titles and takeaways in screen space with `Explain.drawText` and `Explain.caption`. Drive the camera with `Explain.cameraFrame` when the mechanism needs a closer look; a locked frame is a keyframe list that stays at zoom 1. Dim what is finished with `Explain.focusOpacity` instead of deleting it. The [v1 graph](../../../../v1_componenets/README.md) is the earlier symbol set; new scenes use `nodeGeometry` rather than copying that file.
5. **Narration and timing.** One WAV per beat. The exporter measures the clips, adds the 12-frame pad, and injects `start` and `frames`.
6. **Checks.** `python3 -m explain.video_domains` when the storyboard names components. The action still reads with the sound off. The exporter's rewind check. A frame from each beat against the spoken line.

## Storyboard

`beats[].narration` is required. `domain` may be omitted; omitted means software. Name `components` on each beat from the shared list and the software list. A beat with no `components` field is still valid for a custom picture, and any id it does name has to exist in the registry.

[How exPlain works](../../../../examples/how-explain-works/storyboard.json) is the worked example: evidence sheets, a fan-out, a seekable route, and the browser and video panels.

## Deferred

A full editor chrome, syntax-colored code, and the live presentation graph in `explain/live_assets`. Those stay with the host. A video that needs them should add a function to `components/software/software.mjs` and a registry entry.
