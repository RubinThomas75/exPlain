# Narrated video

Use the brief to choose a visual story. Follow an object through a mechanism, compare two outcomes under the same conditions, or show how an intervention changes a result. See the [home timeline storyboard](../../../examples/home-timeline.md) for one approach.

For each scene, write its takeaway, narration, starting image, action, and ending image. Check the action without sound. The viewer should be able to see what changed and what caused it. Give the significant object a consistent shape or color, and let supporting details stay quiet. When moving from a write to a read, for example, carry the cached list across the cut so the read starts with a familiar object.

Record or synthesize the narration, then use measured timings to place scene boundaries and cues. Give dense visuals time to settle before moving on. Keep large text for the takeaway and short labels for objects the viewer needs to track.

When authoring continuous motion, make the scene a function of timestamp and plan data. Derive positions, drawing progress, opacity, and camera movement from time. A direct seek should reproduce the same frame as ordinary playback. Render a few representative frames before exporting the full video.

Author a custom scene for each storyboard. Give the agent room to choose the visual metaphor, layout, and motion based on the explanation. To use the [video exporter](../../../renderers/video/export_video.py), write a JSON plan with a `beats` array and a `narration` string per beat. Add fields for any content the scene reads. Pass a self-contained HTML file to `--scene`. Include one `<!--EXPLAIN_TIMELINE-->` marker before the scene script. The exporter inserts a JSON script element with ID `explain-timeline`. It contains the plan, plus `duration` in seconds and `fps`, and adds `start` in seconds and `frames` to each beat. The HTML exposes `window.__seek(seconds)` and lays out the recording area within a 1280 × 720 viewport. Write motion from the timestamp and keep player controls outside the recording area. Use `--preview` to save the HTML with the measured timeline. See the [exPlain storyboard](../../../examples/how-explain-works/storyboard.json) and [its authored scene](../../../examples/how-explain-works/scene.html).

Choose narration in this order:

1. Generate speech with the invoking agent or host’s AI voice when it can export usable audio. For an explainer, favor a warm, resonant delivery with clear consonants, measured pacing, and pauses at visual reveals. Describe the delivery in those terms.
2. If the host cannot export speech, use an authorized AI speech provider, such as OpenAI text to speech when configured.
3. Use the system voice only when neither AI option is available. Tell the requester when the export uses that fallback.

For AI narration, save one WAV per storyboard beat as `001.wav`, `002.wav`, and so on. Keep the spoken text identical to the storyboard. Pass the directory with `--narration-dir`. The exporter measures the clips, places scene boundaries, and includes the audio in the MP4.

Inspect the actual export. Check a visual handoff against the spoken cue, compare a frame before and after a seek, and verify audio and video duration.
