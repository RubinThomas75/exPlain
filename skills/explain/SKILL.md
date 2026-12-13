---
name: explain
description: Create evidence-grounded explanations as prose, documents with diagrams, interactive walkthroughs, or narrated videos. Use for technical writing, documentation, coding tasks, and visual explanations of a system, a product flow, a mathematical idea, or a biological mechanism.
---

# exPlain

Identify the audience, their question, the available evidence, and the requested deliverable. Use a sensible scope when the brief is broad. A repository overview can follow one representative workflow and say which parts it covers.

Work directly from supplied material when it supports the explanation. When evidence is missing, trace the relevant source paths or consult primary sources. Record the passages that support important claims. Identify assumptions and uncertainty where they affect the explanation.

Sketch the explanation before producing the output. Give each section or scene one takeaway. For motion, give each scene a visible change that explains the sentence. Show the source pages coming together and one line getting selected, or a destination filling as a packet arrives. Choose the composition that makes the change easy to see. Keep the outline and source references editable so the output can be revised.

- For prose and documents, read [Writing](references/writing.md).
- For code changes, reviews, and repository walkthroughs, read [Coding](references/coding.md).
- For diagrams, animations embedded in documents, or interactive walkthroughs, read [Diagrams](references/diagrams.md).
- For a 3D human anatomy video, follow the [anatomy review workflow](references/domains/biology.md) and select from the [rendered shot library](references/anatomy/README.md). Use the biology renderer for these scenes.

- For a narrated video, read [Video](references/video.md), including the motion and design sections, then the domain pipeline. The domain list lives in [components/registry.json](../../components/registry.json). When several agents share one video, use the [scene pipeline](../../pipeline/README.md) and, before locking a storyboard, the [ideation skill](../ideate/SKILL.md). Call `list_components` instead of pasting a component list into a prompt.
  - Software architecture, code, algorithms, and protocols: [Software](references/domains/software.md).
  - Product workflows, user-facing flows, and lived scenarios (engineering detail is fine when it serves the product story): [Product](references/domains/product.md).
  - Mathematics: [Math](references/domains/math.md).
  - Biology: [Biology](references/domains/biology.md).
  Pick the domain whose pictures the viewer has to follow. Make the `software` vs. `product` distinction from the explanation's focus: `software` explains how code or system architecture works under the hood; `product` explains how a product works for a user across surfaces and time. All four domains share the core in the [component API](references/components.md): a locked camera, deterministic pure-function-of-time motion, `smooth` easing, and `plotFunction` for every graph. Software, math, and biology default to the [3Blue1Brown style](references/style.md) (Computer Modern and the `manim` palette on black); `product` defaults to the clean light-canvas `product` palette and sans-serif product-flow style in [Product](references/domains/product.md). Read the relevant guides before writing a scene, and run `python3 -m explain.video_domains` on the storyboard before drawing. To add a domain such as physics or chemistry, add a pipeline note, a component module, and a registry entry. Reuse the shared core instead of copying it.

For a narrated video, install Kokoro and let the exporter speak. From the repository root run `pip install -r requirements.txt` and `python3 renderers/video/tts.py --download`, then run the exporter with no narration flags. Kokoro (voice `af_heart`) is the default. A storyboard `voice` or `tts` field, or `--voice` and `--backend`, can choose another Kokoro voice or force `kokoro` or `system`. Follow [Video](references/video.md).

If the exporter prints a warning that Kokoro is unavailable, the export continues with the system voice. Tell the requester that warning, including the fix it names. Do not stop the export when a system voice is available. An environment that cannot install packages or download weights, such as a sandbox without a network, should still run the exporter and use that fallback. If there is no Kokoro warning, the video was narrated with Kokoro.

Check the final artifact in its delivery format. Read prose in order, render diagrams at their intended size, and inspect video frames against the narration.
