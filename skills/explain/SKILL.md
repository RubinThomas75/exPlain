---
name: explain
description: Create evidence-grounded explanations as prose, documents with diagrams, interactive walkthroughs, or narrated videos. Use for technical writing, documentation, coding tasks, and visual explanations of a system, a mathematical idea, or a biological mechanism.
---

# exPlain

Identify the audience, their question, the available evidence, and the requested deliverable. Use a sensible scope when the brief is broad. A repository overview can follow one representative workflow and say which parts it covers.

Work directly from supplied material when it supports the explanation. When evidence is missing, trace the relevant source paths or consult primary sources. Record the passages that support important claims. Identify assumptions and uncertainty where they affect the explanation.

Sketch the explanation before producing the output. Give each section or scene one takeaway. For motion, give each scene a visible change that explains the sentence. Show the source pages coming together and one line getting selected, or a destination filling as a packet arrives. Choose the composition that makes the change easy to see. Keep the outline and source references editable so the output can be revised.

- For prose and documents, read [Writing](references/writing.md).
- For code changes, reviews, and repository walkthroughs, read [Coding](references/coding.md).
- For diagrams, animations embedded in documents, or interactive walkthroughs, read [Diagrams](references/diagrams.md).
- For a narrated video, read [Video](references/video.md), including the motion and design sections, then the domain pipeline. The domain list lives in [components/registry.json](../../components/registry.json). When several agents share one video, use the [scene pipeline](../../pipeline/README.md) and, before locking a storyboard, the [ideation skill](../ideate/SKILL.md). Call `list_components` instead of pasting a component list into a prompt.
  - Software, code, and product mechanisms: [Software](references/domains/software.md).
  - Mathematics: [Math](references/domains/math.md).
  - Biology: [Biology](references/domains/biology.md).
  Pick the domain whose pictures the viewer has to follow. All three domains share the core in the [component API](references/components.md) and the [3Blue1Brown style](references/style.md): a locked camera, Computer Modern, the manim palette, and `plotFunction` for every graph. Read both before writing a scene, and run `python3 -m explain.video_domains` on the storyboard before drawing. To add a domain such as physics or chemistry, add a pipeline note, a component module, and a registry entry. Reuse the shared core instead of copying it.

For a narrated video, install Kokoro and let the exporter speak. From the repository root run `pip install -r requirements.txt` and `python3 renderers/video/tts.py --download`, then run the exporter with no narration flags. Kokoro (voice `af_heart`) is the default. A storyboard `voice` or `tts` field, or `--voice` and `--backend`, can choose another Kokoro voice or force `kokoro` or `system`. Follow [Video](references/video.md).

If the exporter prints a warning that Kokoro is unavailable, the export continues with the system voice. Tell the requester that warning, including the fix it names. Do not stop the export when a system voice is available. An environment that cannot install packages or download weights, such as a sandbox without a network, should still run the exporter and use that fallback. If there is no Kokoro warning, the video was narrated with Kokoro.

Check the final artifact in its delivery format. Read prose in order, render diagrams at their intended size, and inspect video frames against the narration.
