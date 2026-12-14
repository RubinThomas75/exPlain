# Biology video

## Human anatomy

Use the 3D tools for questions about human muscles, tendons, bones and their relationships. The client agent chooses shots and evaluates the images. The renderer supplies the shared body, particles, lighting and tissue materials. Check names with `bio_search_anatomy` and use joints as camera landmarks. Use the schematic workflow below for unsupported organs.

### Add the shared body to a local storyboard

Use a body shot wherever it gives the viewer useful context. It can appear after independent diagrams or be omitted. In the local pipeline, set the scene's `approach` to `anatomy` and call `submit_scene`. Omit `anatomy_spec` for the studio body, or pass an edited reference with one shot per storyboard beat. The shared queue and cut assembler also accept schematic scenes.

### Direct and review a shot

1. **Choose the teaching moment.** Call `bio_list_references` with a short keyword or no query. Read the closest one or two with `bio_get_reference`. Without MCP, use the [shot library](../anatomy/README.md). Select by what changes on screen, even if the example shows a different region.
2. **Adapt the spec.** Pass the returned `spec` to `bio_create_scene` after editing it for the question. Keep `style` set to `studio` for this look. Adjust the side, focus, reveal, narration, camera and pacing. Mirror explicit azimuth angles when switching sides. When combining examples, copy the target shots and avoid duplicating lead-ins. Give each shot a unique ID. Use [the longer example](../../../../examples/shared-body/scene.json) for a continuous sequence.
3. **Use the fast path by default.** Read `preflight` from creation. The framing check uses the settled camera and 16:9 target boxes without rendering pixels. For `render`, the composition matches a bundled example. Skip the preview. For `preview_once` or a different aspect ratio, inspect one scene-wide contact sheet at 960×540 or the equivalent aspect ratio. Check the silhouette, separation of structures and labels. For `steer`, use the named crops to correct the framing directly.
4. **Limit automated review to one preview and one corrective steer per scene.** Batch all needed fixes into one `bio_steer_scene` call with the original `base_version`. Increase padding for crops or change azimuth for overlap. Read the new preflight instead of starting another inspection loop. If framing still fails, flag the affected shot. Never claim a visual review based only on geometry.
5. **Export** the selected version with `bio_render_scene`. Use `continue_from` for a follow-up. Do not start an additional review cycle unless requested.

### Detailed review on request

For a specific transition, use `review_shot` and an optional `reference_id`. Compare the reference, transition sheet and settled frame. A target can enter during the approach, so use `settled_in_frame` for the hold. Use `timestamps` separately for a precise moment.

For example, after creating the `achilles-fibula` spec, send this to `bio_preview_keyframes` using the version returned by creation.

```json
{"project_id":"lesson","scene_id":"leg","version":1,"review_shot":"compare","reference_id":"achilles-fibula","width":1920,"height":1080}
```

If the comparison crops the top of the fibula after a camera edit, restore the previous shot's padding with `bio_steer_scene` and inspect the returned version.

```json
{"project_id":"lesson","scene_id":"leg","base_version":1,"changes":{"shot_id":"compare","padding":1.2}}
```

The default `selective` system shows requested structures. Use `skeletal`, `muscular` or `combined` for broader context. Titles, orientation and captions are opt-in under `studio`. For local preview, install requirements and FFmpeg. The first run downloads [Ecorche](https://github.com/Charleeh/ecorche) (BodyParts3D and Z-Anatomy, CC BY-SA 4.0). The default `particles` style derives its surface from that atlas.

For final video, use scene-level `"style": "studio"` and render at 1920×1080 or 2560×1440. The example uses this preset. It also downloads and checksum-verifies the [CC0 MakeHuman base](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj) and two CC0 shape targets once in the atlas cache. The studio pose applies to camera focus, labels, arrows and revealed meshes. Start around 137° azimuth for a rear three-quarter view. For the right Achilles and fibula, use −125° with zero elevation and hold the same camera for both reveals. The surface fit and procedural fibers are illustrative. The Achilles uses tapered strands extending into the calf. The other muscles use the atlas geometry with softened tips. Inspect close-ups from the intended camera angle before publishing, particularly at the hands, shoulders and feet. Use the atlas for landmarks and avoid taking measurements from the skin.

## Schematics

Use this pipeline for cells, molecules, and physiology. Read the [video contract](../video.md), the [style guide](../style.md), and the [component API](../components.md). Lock the narration and the sources before drawing. For schematics, use a crisp schematic on the `manim` palette. Molecules are ellipses and even bilayers, not wobbling blobs. A spike or any other graph is `plotFunction`. `biologySchematic` remains an optional palette. Do not fall back to a muddy navy with every pastel at once.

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
