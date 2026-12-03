# Narrated video

Use the brief to choose a visual story. Follow an object through a mechanism, compare two outcomes under the same conditions, or show how an intervention changes a result. See the [home timeline storyboard](../../../examples/home-timeline.md) for one approach.

For each scene, write its takeaway, narration, starting image, action, and ending image. Ask what the viewer should understand from watching the action itself. When moving from a write to a read, for example, carry the cached list across the cut so the read starts with a familiar object.

Record or synthesize the narration, then use measured timings to place scene boundaries and cues. Give dense visuals time to settle before moving on. Keep large text for the takeaway and short labels for objects the viewer needs to track.

When authoring continuous motion, make the scene a function of timestamp and plan data. Derive positions, drawing progress, opacity, and camera movement from time. A direct seek should reproduce the same frame as ordinary playback. Render a few representative frames before exporting the full video.

The [video exporter](../../../renderers/video/export_video.py) implements this workflow for forward graphs. It measures each spoken beat, moves packets along the graph on arrival, and fades focus between nodes. For a storyboard with custom actions or compositions, implement them as timestamp-driven scenes and use FFmpeg to assemble the frames and narration. Inspect the actual export. Check a visual handoff against the spoken cue, compare a frame before and after a seek, and verify audio and video duration.
