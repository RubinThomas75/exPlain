# Narrated video

Classify the topic before authoring. Software, code, and product mechanisms use the [software pipeline](domains/software.md). Mathematics uses the [math pipeline](domains/math.md). Biology uses the [biology pipeline](domains/biology.md). The registry at `components/registry.json` is the list of domains and the component modules each one is allowed to use. A topic that spans domains follows the pictures the viewer has to track, and the storyboard names that choice in `domain`.

The contract below is the same for every domain.

Record or synthesize the narration, then use measured timings to place scene boundaries and cues. Give dense visuals time to settle before moving on. Keep large text for the takeaway and short labels for objects the viewer needs to track.

When authoring continuous motion, make the scene a function of timestamp and plan data. Derive positions, drawing progress, opacity, and camera movement from time. A direct seek should reproduce the same frame as ordinary playback. Render a few representative frames before exporting the full video.

Author the scene from that domain's pipeline. Software scenes are custom. Math and biology scenes call the [component library](components.md) and name those components on each beat. To use the [video exporter](../../../renderers/video/export_video.py), write a JSON plan with a `beats` array and a `narration` string per beat. Add fields for any content the scene reads. Pass the HTML file to `--scene`. Include one `<!--EXPLAIN_TIMELINE-->` marker before the scene script. A math or biology scene also includes one `<!--EXPLAIN_COMPONENTS shared math-->` marker (use `biology` for that domain). The exporter inlines those modules, then inserts a JSON script element with ID `explain-timeline`. It contains the plan, plus `duration` in seconds and `fps`, and adds `start` in seconds and `frames` to each beat. The HTML exposes `window.__seek(seconds)` and lays out the recording area within a 1280 × 720 viewport. Write motion from the timestamp and keep player controls outside the recording area. Use `--preview` to save the HTML with the measured timeline. See the [exPlain storyboard](../../../examples/how-explain-works/storyboard.json) and [its authored scene](../../../examples/how-explain-works/scene.html). The [derivative](../../../examples/derivative-x2/storyboard.json) and [sodium-potassium pump](../../../examples/sodium-potassium-pump/storyboard.json) scenes show the two domain libraries.

Choose narration in this order:

1. Generate speech with the invoking agent or host’s AI voice when it can export usable audio. For an explainer, favor a warm, resonant delivery with clear consonants, measured pacing, and pauses at visual reveals. Describe the delivery in those terms.
2. If the host cannot export speech, use an authorized AI speech provider, such as OpenAI text to speech when configured.
3. Use the system voice only when neither AI option is available. Tell the requester when the export uses that fallback.

For AI narration, save one WAV per storyboard beat as `001.wav`, `002.wav`, and so on. Keep the spoken text identical to the storyboard. Pass the directory with `--narration-dir`. The exporter measures the clips, places scene boundaries, and includes the audio in the MP4.

Inspect the actual export. Check a visual handoff against the spoken cue, compare a frame before and after a seek, and verify audio and video duration.
