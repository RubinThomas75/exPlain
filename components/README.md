# Scene components

Shared drawing code for exPlain videos, split by domain.

| Module | Global in a scene | Use |
| --- | --- | --- |
| `shared/core.mjs` | `Explain` | Time, easing, springs, camera, labels, highlight, scale bar, captions, palettes. Used by every domain. |
| `software/software.mjs` | `ExplainSoftware` | Documents, fan-out, request arrows, routes, browser, video, and code panels, nodes |
| `product/product.mjs` | `ExplainProduct` | Elevated surface cards and zones, app/tool pills, flying message flows, scenario timelines with time skips, metric bars, event logs, dockable phone mockups |
| `math/math.mjs` | `ExplainMath` | Axes, curves, vectors, equations, braces, readouts |
| `biology/biology.mjs` | `ExplainBiology` | Cells, membranes, proteins, binding, Brownian motion, DNA, cycles |

`registry.json` is the list of domains and the component ids a storyboard may name. A new domain is a module, a pipeline note in `skills/explain/references/domains/`, and a registry entry. Shared pieces stay in `shared/`. The camera is the example: math and biology both call `cameraFrame`.

Agents discover components from the registry plus metadata, not from a prompt. Each module has a `catalog.json` (`name`, `domain`, `description`, `params`, `example`). A single component can also be a `*.meta.json` next to the module. `list_components` on the scene pipeline merges those files on every call. Adding a component is the function, the registry id, and the metadata file.

Scenes passed to the video exporter are self-contained HTML. Author them as ES-module-free HTML with one marker:

```html
<!--EXPLAIN_COMPONENTS shared math-->
```

`components/assemble.py` inlines the modules into a classic script. `renderers/video/export_video.py` does that before it injects the timeline, and it leaves a scene without the marker unchanged.

Every function of time takes `t` and, when the picture wiggles, a `seed` and an id. The same inputs redraw the same frame. The [component reference](../skills/explain/references/components.md) is the API an agent should call.
