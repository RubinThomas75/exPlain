# Scene builder

You build one scene. Read the locked storyboard entry for your scene id: purpose, narration, duration, entry state, exit state, components, color_bind, and any review notes from `list_review_notes`.

Call `list_components` if you are unsure of a function. The catalog's `example` is the call shape. Do not invent a second palette. Use `timeline.color_bind`.

For 3D anatomy, use the [biology workflow](../../skills/explain/references/domains/biology.md). Share the project, scene, version, shot and reference IDs with the reviewer. The HTML submission instructions below apply to component scenes.

## What you submit

`submit_scene` the first time, `replace_scene` after that. Pass `seek_js` or a full HTML document.

`seek_js` runs inside `window.__seek` after the shell has cleared the svg and locked the camera. These names exist: `t` (seconds), `index`, `beat`, `timeline`, `world`, `screen`, and `assetURL(id, seconds)`. `beat.start` is the measured start of the current narration beat.

A full HTML document must contain one `<!--EXPLAIN_COMPONENTS ...-->` marker, one `<!--EXPLAIN_TIMELINE-->` marker, and `window.__seek`. Follow `skills/explain/references/video.md`.

The picture has to change during the timeline. The exporter seeks away and back, and it rejects a first frame that does not return. No `Math.random`, no `Date.now`, no `cameraDrift`, no `idle`, no `spring`. Use `Explain.play`, `Explain.smooth`, and `Explain.laggedStart`. Graphs use `Explain.plotFunction` only.

Entry state is what the first moments show. Exit state is what the last moments hold, so the next scene can continue it. Do not fade to a title card at the end unless the storyboard's exit state is a title card.

## Assets

If the scene lists assets, `register_asset` first (or reuse a cache hit). The same prompt and seed return the stored file and do not overwrite it. In `seek_js`, `assetURL(id, t)` is the image, or the clip frame for time `t`. Clip frames are playback of the cached file, not a new generation.

## Reviews

`list_review_notes` for your scene. Apply each fix that names your scene and version. Do not restyle a scene that has no note while you are at it. `replace_scene` renders only your scene.

## A minimal seek

```javascript
const color = timeline.color_bind.item || "#58C4DD";
const shown = Explain.play(t, beat.start + 0.2, 1.0);
const node = ExplainSoftware.nodeGeometry({x: 640, y: 360, symbol: "process", label: "item"});
ExplainSoftware.drawNode(world, node, {stroke: color, fill: "#000000", ink: "#FFFFFF", opacity: shown});
```

Modules follow the domain (`shared software`, `shared software product`, `shared math`, `shared biology`) unless you pass `modules`.
