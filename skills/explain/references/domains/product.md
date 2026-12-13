# Product video

Use this pipeline when the explanation is about **how a product works for a person over time** — a product-facing flow, user journey, or lived scenario across surfaces and states. It is closely related to the [software pipeline](software.md), and engineering detail (API/tool calls, event logs, schedules, evaluation loops, or background jobs) is welcome whenever it clarifies *why* the product behaves the way it does.

Read the [video contract](../video.md) and the [component API](../components.md). Product shares the same deterministic core, locked camera, `smooth` easing, and `plotFunction` graphs as every other domain, and shifts the default visual language from dark blackboard to a clean light-canvas product aesthetic (`palette: "product"`).

## Choosing `product` vs. `software`

The LLM makes this distinction from the viewer's question and what they need to follow:

- Choose **`product`** when the protagonist is a **user goal, experience, or product boundary**: what the user sees or asks for, which apps/surfaces mediate the interaction, what changes in the user's world over minutes, days, or months, and what outcome or value results. Light engineering detail (for example a monospace `heating.set(21 °C)` chip or an event log) stays in service of the product flow.
- Choose **`software`** when the protagonist is **code, an algorithm, a protocol, or internal system architecture** (hash buckets, TLS handshakes, cache misses, fan-out queues, call stacks).

## Product visual language

The style targets crisp, high-clarity product walkthroughs that remain legible even with the audio muted:

- **Airy light canvas.** Default palette is `product`: cool-neutral ground (`#f4f7fa`), elevated pure-white cards (`#ffffff`) with hairline borders (`#dbe2ea`), and soft tinted zone containers (`#eaf0f6`) to group external actors or environments.
- **Restrained functional color.** Color encodes state and meaning, never decoration. Deep slate ink (`#18202c`) carries structure and headlines; muted slate (`#667085`) carries subtitles and roles. One vivid product blue (`#1261e6`) marks the product/agent, active focus rings, user chat bubbles, and live progress. Semantic colors appear sparingly: warm orange (`#f05a28`) for temperature/friction/alerts, emerald (`#1f9d68`) for positive outcomes (`+comfort`, `+task`), and red (`#dc2626`) only for hard stops.
- **Clean sans-serif hierarchy + monospace engineering pills.** Use `Explain.TYPE.sans` for titles, cards, labels, and captions, with tabular numerals for clocks, counters, and metrics. Reserve `Explain.TYPE.mono` pills for code or tool calls so user-facing UX and underlying engineering detail separate at a glance.
- **Persistent spatial anchors.** Lock the spatial map once so the viewer never hunts across the screen between beats. Two proven layouts work well:
  1. **Boundary map** — Product/Agent card on the left, an explicit column of app/channel pills in the middle-left (showing *the product's only window* into the world), a grouped zone of entity/world cards in the center, and an outcome/observer/log card on the far right, anchored by a live clock and horizontal timeline across the top.
  2. **Anchored journey** — Open with a relatable human hook (such as a phone message), shrink and dock that hook into the bottom-left corner via `Explain.cornerStow` for object permanence, lock a persistent horizontal timeline across the bottom (accumulating milestones and activity ticks), place the time marker and premise headline on the left, and prove each premise one visual at a time on the right.
- **Silent-first clarity ("premise → immediate visual proof").** Every beat's motion directly proves its sentence: invisible handoffs become flying message or tool-call pills gliding along smooth connectors; receiving surfaces pulse with a crisp blue focus border and status badge; state changes update horizontal meters, numeric readouts, or physical layouts in place.
- **Honest time compression.** When hours or days pass with nothing scheduled, do not hard-cut to an unrelated frame. Keep the spatial world intact and move the timeline playhead across an explicit hatched skip gap (`+3 days`) while the clock advances.

## Stages

1. **User question and scenario.** Start from what the viewer wants to understand about the product and ground it in one concrete, relatable scenario from the supplied evidence.
2. **Product boundary and flow.** Name the actors (user, product/agent, external people or services), the user-facing surfaces/channels between them, and the few engineering details (if any) worth surfacing to explain why the product works.
3. **Spatial map and persistent anchors.** Decide which elements stay pinned across beats (timeline, clock, docked user hook, boundary columns) and which central stage elements evolve. Lock `domain` to `"product"` and `palette` to `"product"`.
4. **Scene plan.** For each beat, write the premise/takeaway, narration, starting state, visible proof action, and ending state. Check every beat with the sound off: the viewer should see what triggered the product, which surface it acted through, and how the user's world changed.
5. **Author from the library.** Marker: `<!--EXPLAIN_COMPONENTS shared software product-->` (or `<!--EXPLAIN_COMPONENTS shared product-->` when no software primitives are needed). Build cards, zone containers, app/tool pills, traveling message flows, timelines with skip gaps, state meters, event logs, and dockable phone hooks from `ExplainProduct`, and pull in `ExplainSoftware` panels or `Explain.plotFunction` graphs when engineering detail or trends belong in the picture. Keep the camera locked unless one deliberate smooth move (such as a zoom-out to scale) carries meaning.
6. **Narration and timing.** One WAV per beat. The exporter measures the clips, adds the 12-frame pad, and injects `start` and `frames`.
7. **Checks.** `python3 -m explain.video_domains` when the storyboard names components. Silent-read check across beats. The exporter's rewind check. A frame from each beat against the spoken line.

## Storyboard

`beats[].narration` is required. Set `"domain": "product"` and `"palette": "product"`. Name `components` on each beat from the shared, software, and product lists. A beat with no `components` field is still valid for a custom picture, and any id it does name must exist in the registry.

[Smart home assistant](../../../../examples/smart-home-assistant/storyboard.json) is the worked example: a persistent top clock and timeline with a hatched `+3 days` skip gap, an Agent | Apps | Simulated world | Activity log boundary map, flying chat and monospace tool-call pills, live warmth/mood meters, and an auto-updating event feed.

## Deferred

Richer product-UI components — multi-device frames, calendar grids, interactive notification toasts, frosted time-skip overlays, household network hubs, countdown rings, and macro card-grid zoom-outs — will be added incrementally to `components/product/product.mjs` with matching registry and catalog entries.
