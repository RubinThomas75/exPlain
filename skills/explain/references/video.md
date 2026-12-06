# Narrated video

Classify the topic before authoring. Software, code, and product mechanisms use the [software pipeline](domains/software.md). Mathematics uses the [math pipeline](domains/math.md). Biology uses the [biology pipeline](domains/biology.md). The registry at `components/registry.json` is the list of domains and the component modules each one is allowed to use. A topic that spans domains follows the pictures the viewer has to track, and the storyboard names that choice in `domain`.

The contract below is the same for every domain.

Record or synthesize the narration, then use measured timings to place scene boundaries and cues. Give dense visuals time to settle before moving on. Keep large text for the takeaway and short labels for objects the viewer needs to track.

When authoring continuous motion, make the scene a function of timestamp and plan data. Derive positions, drawing progress, opacity, and camera movement from time. A direct seek should reproduce the same frame as ordinary playback. Render a few representative frames before exporting the full video.

Author the scene from that domain's pipeline. Software, math, and biology all call the [shared component core](components.md) and their own module. To use the [video exporter](../../../renderers/video/export_video.py), write a JSON plan with a `beats` array and a `narration` string per beat. Optional `voice` and `tts` fields choose the speaker: `voice` is a Kokoro id such as `af_heart`, and `tts` is `auto`, `kokoro`, or `system`. Add fields for any content the scene reads. Pass the HTML file to `--scene`. Include one `<!--EXPLAIN_TIMELINE-->` marker before the scene script, and one components marker naming the domain, such as `<!--EXPLAIN_COMPONENTS shared software-->`, `shared math`, or `shared biology`. The exporter inlines those modules, then inserts a JSON script element with ID `explain-timeline`. It contains the plan, plus `duration` in seconds and `fps`, and adds `start` in seconds and `frames` to each beat. The HTML exposes `window.__seek(seconds)` and lays out the recording area within a 1280 × 720 viewport. Write motion from the timestamp and keep player controls outside the recording area. Use `--preview` to save the HTML with the measured timeline. The worked scenes are [how exPlain works](../../../examples/how-explain-works/scene.html), the [derivative of x squared](../../../examples/derivative-x2/storyboard.json), and the [sodium-potassium pump](../../../examples/sodium-potassium-pump/storyboard.json).

Install Kokoro before exporting. From the repository root:

```sh
pip install -r requirements.txt
python3 renderers/video/tts.py --download
```

The download stores `kokoro-v1.0.onnx` and `voices-v1.0.bin` in `~/.cache/explain/kokoro`. `EXPLAIN_KOKORO_DIR` points at another directory. Kokoro brings its own espeak-ng through the `kokoro-onnx` package. Install system espeak-ng only when the fallback voice needs it. The exporter then synthesizes each beat with Kokoro. The default voice is `af_heart`. `--voice` and `--backend` override the storyboard fields.

`auto` uses Kokoro. If Kokoro cannot load, the exporter prints one warning with the reason and the fix, then uses the system voice: macOS `say`, otherwise `espeak-ng` or `espeak`, and on Windows the built-in speech engine when neither is installed. Install espeak-ng when that fallback is needed and `say` is not available. `--backend kokoro` fails instead of falling back. `--backend system` skips Kokoro. Report the warning to the requester. If you are in an environment that cannot install packages or download weights, run the exporter anyway and rely on the system voice.

Pass `--narration-dir` only when the beats were already rendered to `001.wav`, `002.wav`, and so on. Keep the spoken text identical to the storyboard. The exporter measures those clips, places scene boundaries, and includes the audio in the MP4. The same measurement and padding apply to Kokoro and to the system voice.

Inspect the actual export. Check a visual handoff against the spoken cue, compare a frame before and after a seek, and verify audio and video duration.
