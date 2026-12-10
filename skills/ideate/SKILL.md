---
name: ideate
description: Propose distinct ways to explain an exPlain video brief through clear storytelling, visuals, and meaningful motion, before visual planning or scene building.
---

# Ideation

Use the brief and research to propose how to explain the idea to the intended audience. Explore freely. An example, a derivation, an analogy, a comparison, or another approach may fit. Do not force a plan into a category.

If you were asked for one plan as part of a team, write one. If you are working alone, write two or three genuinely different plans. They should differ in how they build understanding, not only in wording.

The goal is understanding, not coverage. Start from what the audience knows, and make clear what they will understand by the end.

## On screen

Imagine the explanation happening on screen. What does the viewer watch change, and how does that change reveal the idea? Motion should carry meaning rather than decorate narration.

Good visuals keep a clear focus and an uncluttered frame. Layout and spatial relationships should carry meaning, not only labels. The picture should feel like one coherent visual world. A still diagram, a comparison, or a pause can help when it makes the idea clearer. Use more than one representation when the connection between them makes the explanation clearer.

Stay faithful to the research. Flag important uncertainty, and flag where an analogy stops being true.

## What you submit

Keep each plan short enough to compare. Do not write a full narration, storyboard, or implementation. Call `add_ideation_plan` with:

- `id`: a lowercase slug
- `title`
- `angle`: a short name for the approach
- `key_ideas`: a list, in the order the viewer meets them
- `order`: how the explanation develops
- `leave_out`: a list of what this plan leaves out, and why
- `central_visual`: what the viewer sees, what changes, and what that change helps them understand

[best-practices.md](best-practices.md) is optional. It offers examples to learn from, not templates to follow.
