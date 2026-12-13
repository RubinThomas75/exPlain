---
name: ideate
description: Propose distinct ways to explain an exPlain video brief through clear storytelling, visuals, and meaningful motion, before visual planning or scene building.
---

# Ideation

Use the brief and research to propose how to explain the idea to the intended audience. Explore freely. An example, a derivation, an analogy, a comparison, or another approach may fit. Do not force a plan into a category.

If you were asked for one plan as part of a team, write one. If you are given a distinct pedagogical lens or framing direction, commit to it so the team's plans genuinely compete in how they build understanding rather than converging on the same picture. If you are working alone, write two or three genuinely different plans. They should differ in how they build understanding, not only in wording.

The goal is understanding, not coverage. Start from what the audience knows, and make clear what they will understand by the end. Prune aggressively for a 2-minute lay explanation: pick the 3–5 ideas that carry the takeaway, and use `leave_out` to deliberately cut specialist numbers, secondary caveats, and textbook data dumps that would overload the viewer. Commit to one single coherent arc across the 120 seconds — do not tack on a bonus second concept, divergent-case detour, or extra proof in the final 30 seconds, and double-check any concrete example counts or numbers you include.

## On screen

Imagine the explanation happening on screen. What does the viewer watch change, and how does that change reveal the idea? Motion should carry meaning rather than decorate narration.

Good visuals keep a clear focus and an uncluttered frame. Layout and spatial relationships should carry meaning, not only labels. The picture should feel like one coherent visual world. A still diagram, a comparison, or a pause can help when it makes the idea clearer. Use more than one representation when the connection between them makes the explanation clearer.

Stay faithful to the research. Flag important uncertainty, and flag where an analogy stops being true.

## What you submit

Keep each plan a concise comparable sketch (~1.5–2.5 KB of JSON; roughly 150–300 words total across fields). Do not write a full narration, storyboard, textbook dump, or implementation. Call `add_ideation_plan` with:

- `id`: a lowercase slug
- `title`
- `angle`: a short name for the approach
- `key_ideas`: a list, in the order the viewer meets them
- `order`: how the explanation develops
- `leave_out`: a list of what this plan leaves out, and why
- `central_visual`: what the viewer sees, what changes, and what that change helps them understand

[best-practices.md](best-practices.md) is optional. It offers examples to learn from, not templates to follow.
