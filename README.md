# exPlain

exPlain is a collection of skills for writing, documentation, and coding, and a video generation pipeline with custom components.

Start with a question, an audience, and the material you have. For a short answer, work directly from the supplied text. For a repository or broad concept, gather evidence around the question before choosing what to show. The same project can produce a document, an interactive diagram, or a video.

## Skills

Start with [the exPlain skill](skills/explain/SKILL.md). It routes to focused guides for writing and documentation, coding, diagrams, and video. The [home timeline storyboard](examples/home-timeline.md) shows how one mechanism can become three scenes.

## 3D anatomy

Browse the [rendered shot library](skills/explain/references/anatomy/README.md) and [direct a scene](skills/explain/references/domains/biology.md) with the biology MCP tools.

## Video generation

The exporter measures the narration, hands the resulting timeline to an authored HTML scene, and renders it at 30 frames per second. It checks that rewinding reproduces the first frame before encoding the MP4.

A narrated video picks a domain. Software, product, math, and biology share one core — camera, timeline, labels, highlight, noise, and palettes — and each adds a module for its own pictures (product can also use software components when engineering detail supports the product flow). The scene names those modules with one `<!--EXPLAIN_COMPONENTS-->` marker. The exporter inlines them so the HTML it renders is still self-contained. [components/registry.json](components/registry.json) is the list of domains; a new one is a module, a pipeline note, and a registry entry.

Check a math or biology storyboard before drawing:

```sh
python3 -m explain.video_domains examples/derivative-x2/storyboard.json
```

Math checks need [SymPy](https://www.sympy.org/) (`pip install sympy`). The checker refuses a derivative the algebra does not support.

Requires Python 3.10+, Node.js, FFmpeg, and Chrome or Chromium (`--chrome` or `CHROME_BIN`). Narration uses [Kokoro-82M](https://github.com/hexgrad/kokoro) through the `kokoro-onnx` package. That package installs from wheels on macOS, Linux, and Windows, and it bundles espeak-ng, so Kokoro does not need PyTorch or a separate espeak install. Python 3.10 through 3.13 can install it.

Install the package and download the model weights once:

```sh
pip install -r requirements.txt
python3 renderers/video/tts.py --download
```

Weights are saved to `~/.cache/explain/kokoro`. Set `EXPLAIN_KOKORO_DIR` to keep them somewhere else. To fetch them by hand, download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [kokoro-onnx model-files-v1.1 release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1) into that directory.

The default voice is `af_heart`. Choose another Kokoro voice with `--voice` (for example `am_michael`) or a storyboard `"voice"` field. `--backend kokoro` requires Kokoro. `--backend system` uses the first engine that exists: macOS `say` (Samantha unless `--voice` names another voice), `espeak-ng` or `espeak` (`en-us` by default), then Windows Speech. Install `espeak-ng` for that fallback when `say` is not available (`brew install espeak-ng` on macOS, `sudo apt-get install espeak-ng` on Debian or Ubuntu).

If Kokoro cannot be imported or its weights cannot be loaded, the exporter prints one warning with the reason and the fix, then uses the system voice. A storyboard `"tts"` field of `auto`, `kokoro`, or `system` selects the backend. `--voice` and `--backend` override the storyboard.

[How exPlain works](examples/how-explain-works/storyboard.json) uses three different kinds of motion and a browser preview. The storyboard owns the narration and takeaways. The [HTML scene](examples/how-explain-works/scene.html) owns the composition and motion.

```sh
mkdir -p out
python3 renderers/video/export_video.py examples/how-explain-works/storyboard.json out/how-explain-works.mp4 \
  --scene examples/how-explain-works/scene.html --preview out/how-explain-works.html
```

The preview has its own play and seek controls beneath the image. The MP4 contains the synthesized narration. The [v1 components](v1_componenets/README.md) remain a reference for the original graph scene.

[Smart home assistant](examples/smart-home-assistant/storyboard.json) is the product example. [The derivative of x squared](examples/derivative-x2/storyboard.json) is the math example. [The sodium-potassium pump](examples/sodium-potassium-pump/storyboard.json) is the biology example. Pass any scene the same way:

```sh
python3 renderers/video/export_video.py examples/derivative-x2/storyboard.json out/derivative.mp4 \
  --scene examples/derivative-x2/scene.html --preview out/derivative.html
```

## Scene pipeline

Several agents can share one video. The project directory holds the brief, research, ideation, locked storyboard, per-scene renders, reviews, and the assembled cut. The exporter above is still the renderer. The MCP server in [pipeline/README.md](pipeline/README.md) exposes that project to one agent or to a coordinator with a builder per scene. Ideation, the step where competing explanations are judged, is [skills/ideate/SKILL.md](skills/ideate/SKILL.md). `list_components` reads the registry and per-component metadata, so a new component shows up without an edit to an agent prompt.

```sh
python3 -m pipeline.mcp_server
python3 -m pipeline.mcp_server --http 127.0.0.1:8765
```

## Use exPlain through an agent

Ask an agent with the [exPlain skill](skills/explain/SKILL.md) to explain a specific question using your sources. For example, “Use exPlain to show how a cache miss reaches the origin. Make a narrated animation.” The agent can draft the storyboard, author the scene, and run the exporter.

Install Kokoro, as shown above, and run the exporter. It speaks with Kokoro unless a warning says it fell back to the system voice. Pass `--narration-dir` only when the beats are already rendered as `001.wav`, `002.wav`, and so on. Match each clip to the storyboard text. The exporter measures those clips the same way it measures synthesized speech and embeds the audio in the MP4.

## Live presentation integration

The `explain` package provides narration and validated presentation plans for host applications such as Voice Harness. The host supplies the model responder and handles playback. Shared scene limits and live diagram assets ship with the package. The offline video exporter uses authored HTML scenes.

[Artifacture](https://github.com/theclaymethod/artifacture) is a reference for exPlain’s authoring and rendering workflow.
