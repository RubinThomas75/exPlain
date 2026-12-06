# exPlain

exPlain is a collection of skills for writing, documentation, and coding, and a video generation pipeline with custom components.

Start with a question, an audience, and the material you have. For a short answer, work directly from the supplied text. For a repository or broad concept, gather evidence around the question before choosing what to show. The same project can produce a document, an interactive diagram, or a video.

## Skills

Start with [the exPlain skill](skills/explain/SKILL.md). It routes to focused guides for writing and documentation, coding, diagrams, and video. The [home timeline storyboard](examples/home-timeline.md) shows how one mechanism can become three scenes.

## Video generation

The exporter measures the narration, hands the resulting timeline to an authored HTML scene, and renders it at 30 frames per second. It checks that rewinding reproduces the first frame before encoding the MP4.

A narrated video picks a domain. Software topics keep a custom scene. Math and biology topics use the [component library](components/README.md): shared camera, labels, noise, and timeline helpers, plus a domain module. The scene names those modules with one `<!--EXPLAIN_COMPONENTS-->` marker. The exporter inlines them so the HTML it renders is still self-contained. [components/registry.json](components/registry.json) is the list of domains; a new one is a module, a pipeline note, and a registry entry.

Check a math or biology storyboard before drawing:

```sh
python3 -m explain.video_domains examples/derivative-x2/storyboard.json
```

Math checks need [SymPy](https://www.sympy.org/) (`pip install sympy`). The checker refuses a derivative the algebra does not support.

Requires Python 3.10+, Node.js, FFmpeg, and Chrome. The default narration command is the macOS `say` voice (Samantha unless `--voice` names another). On another system, pass `--chrome` and `--narration-dir`.

[How exPlain works](examples/how-explain-works/storyboard.json) uses three different kinds of motion and a browser preview. The storyboard owns the narration and takeaways. The [HTML scene](examples/how-explain-works/scene.html) owns the composition and motion.

```sh
mkdir -p out
python3 renderers/video/export_video.py examples/how-explain-works/storyboard.json out/how-explain-works.mp4 \
  --scene examples/how-explain-works/scene.html --preview out/how-explain-works.html
```

The preview has its own play and seek controls beneath the image. The MP4 contains the synthesized narration. The [v1 components](v1_componenets/README.md) remain a reference for the original graph scene.

[The derivative of x squared](examples/derivative-x2/storyboard.json) is the math example. [The sodium-potassium pump](examples/sodium-potassium-pump/storyboard.json) is the biology example. Pass either scene the same way:

```sh
python3 renderers/video/export_video.py examples/derivative-x2/storyboard.json out/derivative.mp4 \
  --scene examples/derivative-x2/scene.html --narration-dir path/to/clips --preview out/derivative.html
```

## Use exPlain through an agent

Ask an agent with the [exPlain skill](skills/explain/SKILL.md) to explain a specific question using your sources. For example, “Use exPlain to show how a cache miss reaches the origin. Make a narrated animation.” The agent can draft the storyboard, author the scene, and run the exporter.

Prefer AI narration from the invoking agent or host when it can export audio. Otherwise use an authorized AI speech provider, with the system voice as the fallback. Save one WAV per beat as `001.wav`, `002.wav`, and so on, then pass `--narration-dir path/to/clips`. Match each clip to the storyboard text. The exporter measures the clips to set scene timings and embeds the audio in the MP4.

## Live presentation integration

The `explain` package provides narration and validated presentation plans for host applications such as Voice Harness. The host supplies the model responder and handles playback. Shared scene limits and live diagram assets ship with the package. The offline video exporter uses authored HTML scenes.

[Artifacture](https://github.com/theclaymethod/artifacture) is a reference for exPlain’s authoring and rendering workflow.
