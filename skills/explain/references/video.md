# Narrated video

Classify the topic before authoring. Software architecture, code, algorithms, and protocols use the [software pipeline](domains/software.md). Product workflows and user-facing product flows (which may include engineering detail when it explains how the product works) use the [product pipeline](domains/product.md). Mathematics uses the [math pipeline](domains/math.md). Biology uses the [biology pipeline](domains/biology.md). The LLM chooses between `software` and `product` based on whether the viewer is following internal engineering architecture or a product-facing flow. The registry at `components/registry.json` is the list of domains and the component modules each one is allowed to use. A topic that spans domains follows the pictures the viewer has to track, and the storyboard names that choice in `domain`.

The contract below is the same for every domain.

Record or synthesize the narration, then use measured timings to place scene boundaries and cues. Give dense visuals time to settle before moving on. Keep large text for the takeaway and short labels for objects the viewer needs to track.

When authoring continuous motion, make the scene a function of timestamp and plan data. Derive positions, drawing progress, opacity, and camera movement from time. A direct seek should reproduce the same frame as ordinary playback. Render a few representative frames before exporting the full video.

## Motion

The default is a 3Blue1Brown frame: flat black, Computer Modern, crisp vectors, and `smooth` (manim's ease-in-out) on every appearance. Read [the style guide](style.md). The camera stays locked. A frozen hold of one or two seconds after a new object is correct. Do not add noise to keep a frame alive.

- The default rate is `smooth`. `play`, `plotReveal`, `Write` (`writeGlyph`), and `Create` (`strokeReveal` or arc-length `plotFunction`) use it. `thereAndBack` is for `indicate`. `doubleSmooth` is for `drawBorderThenFill`. Do not use `spring`, `idle`, or `cameraDrift`.
- Several siblings use `laggedStart` (lag ratio 0.05) or `dataCascade`. A layer cascade may stagger by about half a second.
- Graphs use `plotFunction(axes, f, {domain, reveal, color})` only. Sample the real function. Never hand-draw a curve, and never reveal it by x. `plotReveal` is 1.5 to 2.5 seconds of `smooth`, traced by arc length. Draw axes first (`axesReveal` / `drawAxes`), then the curve, then a label in the curve's color. A tracer dot and `areaUnderCurve` use the same axes.
- One number drives linked shapes through `bindValue`. When the subject must leave center, `cornerStow` parks it. A camera keyframe is a rare, explicit, smooth move with no reversal. `lockedCamera()` is the default.
- `cameraDrift` and `idle` return zeros. Do not call them.
- Every value stays a pure function of `t`, the storyboard, and the seed. No `Math.random`, no `Date.now`, no velocity stored from the previous frame.

## Design

Color is welcome. Black and white are options, not the target, and not something to force. The failure mode to avoid is a muddy field, a tracked all-caps title glued to the top-left, and the same footnote on every beat.

- The default palette for software, math, and biology is `manim`: background `#000000`, white and grey for the frame, and the manim constants for the subject. Blue `#58C4DD` is positive, red `#FC6255` is negative, green `#83C167` is a good or low value, yellow `#FFFF00` is attention. Opacity encodes magnitude (`signedInk`). The default palette for `product` is `product`: a crisp light-neutral canvas (`#f4f7fa`), white cards, deep slate ink (`#18202c`), one product-blue accent (`#1261e6`), and clean sans-serif type (`Explain.TYPE.sans`) with monospace pills (`Explain.TYPE.mono`) for engineering detail. `biologySchematic`, `software`, `paper`, and `dusk` remain optional. Do not invent a second palette of unnamed hex values.
- One ground, one ink, one accent, plus `color_bind` for the entities the viewer tracks. Leave a wide margin. One focal object.
- `composition(name)` places an optional phrase. The names are `pictureOnly`, `topCenter`, `leftColumn`, `rightRail`, and `bottomCenter`. Change it between beats. At least one beat is `pictureOnly`. A title, when you use one, is a short serif phrase, not small tracked capitals.
- Equations go through `layoutTex`. The math font stack is `Explain.TYPE.math` (Latin Modern, then TeX Gyre Termes). On a light field pass `halo: 0`.
- Labels sit next to the thing they name, and they are short. The license note is small and out of the way. It is not a second footer.

Author the scene from that domain's pipeline. Software, product, math, and biology all call the [shared component core](components.md) and their own module (and `product` can also include `software` components). To use the [video exporter](../../../renderers/video/export_video.py), write a JSON plan with a `beats` array and a `narration` string per beat. Optional `voice` and `tts` fields choose the speaker: `voice` is a Kokoro id such as `af_heart`, and `tts` is `auto`, `kokoro`, or `system`. Add fields for any content the scene reads. Pass the HTML file to `--scene`. Include one `<!--EXPLAIN_TIMELINE-->` marker before the scene script, and one components marker naming the domain, such as `<!--EXPLAIN_COMPONENTS shared software-->`, `shared software product`, `shared math`, or `shared biology`. The exporter inlines those modules, then inserts a JSON script element with ID `explain-timeline`. It contains the plan, plus `duration` in seconds and `fps`, and adds `start` in seconds and `frames` to each beat. The HTML exposes `window.__seek(seconds)` and lays out the recording area within a 1280 × 720 viewport. Write motion from the timestamp and keep player controls outside the recording area. Use `--preview` to save the HTML with the measured timeline. The worked scenes are [how exPlain works](../../../examples/how-explain-works/scene.html), [smart home assistant](../../../examples/smart-home-assistant/storyboard.json), the [derivative of x squared](../../../examples/derivative-x2/storyboard.json), and the [sodium-potassium pump](../../../examples/sodium-potassium-pump/storyboard.json).

Install Kokoro before exporting. From the repository root:

```sh
pip install -r requirements.txt
python3 renderers/video/tts.py --download
```

The download stores `kokoro-v1.0.onnx` and `voices-v1.0.bin` in `~/.cache/explain/kokoro`. `EXPLAIN_KOKORO_DIR` points at another directory. Kokoro brings its own espeak-ng through the `kokoro-onnx` package. Install system espeak-ng only when the fallback voice needs it. The exporter then synthesizes each beat with Kokoro. The default voice is `af_heart`. `--voice` and `--backend` override the storyboard fields.

`auto` uses Kokoro. If Kokoro cannot load, the exporter prints one warning with the reason and the fix, then uses the system voice: macOS `say`, otherwise `espeak-ng` or `espeak`, and on Windows the built-in speech engine when neither is installed. Install espeak-ng when that fallback is needed and `say` is not available. `--backend kokoro` fails instead of falling back. `--backend system` skips Kokoro. Report the warning to the requester. If you are in an environment that cannot install packages or download weights, run the exporter anyway and rely on the system voice.

Pass `--narration-dir` only when the beats were already rendered to `001.wav`, `002.wav`, and so on. Keep the spoken text identical to the storyboard. The exporter measures those clips, places scene boundaries, and includes the audio in the MP4. The same measurement and padding apply to Kokoro and to the system voice.

Inspect the actual export. Check a visual handoff against the spoken cue, compare a frame before and after a seek, and verify audio and video duration.
