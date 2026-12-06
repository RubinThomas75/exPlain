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
- For a narrated video, read [Video](references/video.md), then the domain pipeline. The domain list lives in [components/registry.json](../../components/registry.json).
  - Software, code, and product mechanisms: [Software](references/domains/software.md).
  - Mathematics: [Math](references/domains/math.md).
  - Biology: [Biology](references/domains/biology.md).
  Pick the domain whose pictures the viewer has to follow. All three domains share the core in the [component API](references/components.md): camera, timeline, callouts, highlight, palettes, and captions. Read that API before writing a scene, and run `python3 -m explain.video_domains` on the storyboard before drawing. To add a domain such as physics or chemistry, add a pipeline note, a component module, and a registry entry. Reuse the shared core instead of copying it.

For narrated videos, use AI-generated speech from the invoking host when it can export audio. Otherwise use an authorized AI voice provider. Use the system voice only when neither AI option is available. Follow the video guide for voice direction and clip handoff.

Check the final artifact in its delivery format. Read prose in order, render diagrams at their intended size, and inspect video frames against the narration.
