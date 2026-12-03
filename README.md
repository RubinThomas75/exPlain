# exPlain

An authoring toolkit for turning source material into clear writing, diagrams, and narrated videos.

Start with a question, an audience, and the material you have. For a short answer, work directly from the supplied text. For a repository or broad concept, gather evidence around the question before choosing what to show. The same project can produce a document, an interactive diagram, or a video.

## Authoring skill

Start with [the exPlain skill](skills/explain/SKILL.md). It routes to focused guides for writing, diagrams, and video. The [home timeline storyboard](examples/home-timeline.md) shows how one mechanism can become three scenes.

## Video

The local exporter accepts an authored Voice Harness-style graph with two to six beats and a narration line on each beat. The graph stays in view while packets follow its connectors and each destination comes into focus. Narration cues drive a seekable SVG scene rendered at 30 frames per second. The exporter checks that rewinding reproduces the first frame before encoding the MP4.

On macOS with Python 3.10+, Node.js, FFmpeg, Google Chrome, and the Samantha system voice:

```sh
mkdir -p out
python3 renderers/video/export_video.py examples/cache-video.json out/cache.mp4
```

Use `--voice` or `--chrome` to choose a different system voice or browser binary.

### Custom storyboard

[How exPlain works](examples/how-explain-works/storyboard.json) uses three different kinds of motion and a browser preview. The storyboard owns the narration and takeaways. The [HTML scene](examples/how-explain-works/scene.html) owns the composition and motion.

```sh
mkdir -p out
python3 renderers/video/export_video.py examples/how-explain-works/storyboard.json out/how-explain-works.mp4 \
  --scene examples/how-explain-works/scene.html --preview out/how-explain-works.html
```

The preview has its own play and seek controls beneath the image. The MP4 contains the synthesized narration.

[Artifacture](https://github.com/theclaymethod/artifacture) is a reference for exPlain’s authoring and rendering workflow.
