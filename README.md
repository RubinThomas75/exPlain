# exPlain

An authoring toolkit for turning source material into clear writing, diagrams, and narrated videos.

Start with a question, an audience, and the material you have. For a short answer, work directly from the supplied text. For a repository or broad concept, gather evidence around the question before choosing what to show. The same project can produce a document, an interactive diagram, or a video.

## Authoring skill

Start with [the exPlain skill](skills/explain/SKILL.md). It routes to focused guides for writing, diagrams, and video. The [home timeline storyboard](examples/home-timeline.md) shows how one mechanism can become three scenes.

## Video prototype

The local exporter accepts an authored Voice Harness-style graph with a narration line on each beat. It supports forward graphs of two to six beats and exports timed scene cuts. The video guide describes the storyboard and motion workflow for future renderers.

On macOS with Python 3.10+, FFmpeg, Google Chrome, and the Samantha system voice:

```sh
mkdir -p out
python3 renderers/video/export_video.py examples/cache-video.json out/cache.mp4
```

Use `--voice` or `--chrome` to choose a different system voice or browser binary.

[Artifacture](https://github.com/theclaymethod/artifacture) is a reference for exPlain’s authoring and rendering workflow.
