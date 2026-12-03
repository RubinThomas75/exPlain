# exPlain

exPlain is a collection of skills for writing, documentation, and coding, and a video generation pipeline with custom components.

Start with a question, an audience, and the material you have. For a short answer, work directly from the supplied text. For a repository or broad concept, gather evidence around the question before choosing what to show. The same project can produce a document, an interactive diagram, or a video.

## Skills

Start with [the exPlain skill](skills/explain/SKILL.md). It routes to focused guides for writing and documentation, coding, diagrams, and video. The [home timeline storyboard](examples/home-timeline.md) shows how one mechanism can become three scenes.

## Video generation

The exporter measures the narration, hands the resulting timeline to an authored HTML scene, and renders it at 30 frames per second. It checks that rewinding reproduces the first frame before encoding the MP4. Video uses custom scenes authored for each storyboard.

Requires macOS with Python 3.10+, Node.js, FFmpeg, Google Chrome, and the Samantha system voice. Use `--voice` or `--chrome` to choose a different system voice or browser binary.

[How exPlain works](examples/how-explain-works/storyboard.json) uses three different kinds of motion and a browser preview. The storyboard owns the narration and takeaways. The [HTML scene](examples/how-explain-works/scene.html) owns the composition and motion.

```sh
mkdir -p out
python3 renderers/video/export_video.py examples/how-explain-works/storyboard.json out/how-explain-works.mp4 \
  --scene examples/how-explain-works/scene.html --preview out/how-explain-works.html
```

The preview has its own play and seek controls beneath the image. The MP4 contains the synthesized narration. The [v1 components](v1_componenets/README.md) are available for reference.

## Live presentation integration

The `explain` package provides narration and validated presentation plans for host applications such as Voice Harness. The host supplies the model responder and handles playback. Shared scene limits and live diagram assets ship with the package. The offline video exporter uses authored HTML scenes.

[Artifacture](https://github.com/theclaymethod/artifacture) is a reference for exPlain’s authoring and rendering workflow.
