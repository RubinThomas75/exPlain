# Scene pipeline experiment, 2026-12-10 rerun

**Not an end-to-end comparison.** `run_single.py` reused the today scene HTML, and `run_multi.py` split that same locked picture by beat. These clocks measure rendering and revision mechanics. They do not measure separate research, ideation, or scene authoring. The end-to-end run is a later file in this directory.

Earlier partial renders, including a biology export whose alveolus outline was held still, are not in this table. See [the note](../mcp-experiment/NOTE.md). This rerun uses the split ideation skill and the camera check that allows a shape to grow.

Cells ran one Chrome encode at a time. Durations are seconds. Wall clock is the exclusive cell time from the start of that cell's recorded run to the revised file, not including waits behind another cell.

## Concepts

Same prompt in every setup. Target about two minutes.

| Id | Domain | Prompt |
| --- | --- | --- |
| bio | biology | How oxygen gets from the air in the lungs into a red blood cell. |
| math | math | Why one half plus one quarter plus one eighth, and so on, adds up to one. |
| software | software | How binary search finds a name in a sorted list. |

Final durations: biology 112.7 s, math 114.2 s (today) and 114.3 s (MCP), software 115.3 s (today) and 115.4 s (MCP).

## Metrics

| Cell | Wall (s) | First cut (s) | Review to revised (s) | Render (s) | Scene renders | CPU (s) | Tool calls | Agent sessions | Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| bio-today | 873.7 | 363.9 | 355.2 | 718.9 | 2 | 465.9 | 0 | 1, unmetered turns | not measurable |
| math-today | 579.3 | 258.7 | 252.1 | 510.6 | 2 | 397.6 | 0 | 1, unmetered turns | not measurable |
| software-today | 545.1 | 244.1 | 251.2 | 495.1 | 2 | 383.1 | 0 | 1, unmetered turns | not measurable |
| bio-mcp-single | 516.6 | 347.3 | 75.3 | 404.4 | 5 | 192.4 | 21 | 1, unmetered turns | not measurable |
| math-mcp-single | 504.3 | 244.7 | 84.8 | 313.4 | 5 | 170.4 | 21 | 1, unmetered turns | not measurable |
| software-mcp-single | 506.2 | 235.6 | 96.1 | 314.6 | 5 | 162.5 | 21 | 1, unmetered turns | not measurable |
| bio-mcp-multi | 430.9 | 355.2 | 75.7 | 413.4 | 5 | 191.4 | 22 | 2 ideation sessions | not measurable |
| math-mcp-multi | 298.9 | 243.2 | 55.8 | 282.4 | 5 | 147.2 | 22 | 2 ideation sessions | not measurable |
| software-mcp-multi | 301.9 | 246.6 | 55.2 | 285.1 | 5 | 144.1 | 22 | 2 ideation sessions, plus one launch that failed before the agent ran | not measurable |

Today re-renders the whole video after review, so review-to-revised is about one full encode. MCP replaces one scene, so that interval is one scene encode plus assemble.

Multi wall clock is lock through the revised cut. The research and plan sessions ran before that clock and were not timed. Their tokens and turn counts are not exposed by this runtime.

Scene HTML for the shared pictures was drafted before this timed window. These clocks do not include that earlier drafting. They do include the fresh briefs, plans, renders, reviews, and revisions of this rerun.

## What the review changed

- Biology, today: drop the second "air" label and the hemoglobin label that crossed the outline on the last beat.
- Biology, single and multi: name the sac in white earlier, and bring the oxygen markers in after the sac has grown.
- Math, today: color the remainder during the beat that calls it a red sliver.
- Math, single: bring the equation and the partial-sum dots in during the first half of the graph beat.
- Math, multi: paint the whole unfilled span, not a red square with a black gap beside it.
- Software, today: stroke the card being checked, and show the sorted-list line earlier.
- Software, single: keep discarded names readable.
- Software, multi: put the word "middle" on the mark for the card being checked.

## Judges

`evals/judge/run_judge.py` was run on all nine finals. No `GEMINI_API_KEY` or `GOOGLE_API_KEY` was set, so the script did not return model scores. It wrote a contact sheet and frames and the judge prompt. The contact-sheet writer needed `-update 1` for this ffmpeg; that one-line fix is in `evals/judge/run_judge.py`.

The grades below are from sampled frames of the finals, watched by the experiment agent, not from a video model and not from a full-motion watch. The exporter's camera check passed on every successful render, including the growing alveolus. Setups of one concept share a picture, so a one-point gap would overstate the small review edits. Each concept has one row.

| Concept | Smoothness | Elegance | Creativity | Clarity | Narration sync | Visual design | Camera | Crispness | 3Blue1Brown | Correctness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Biology | 6 | 6 | 6 | 7 | 6 | 7 | 9 | 8 | 6 | 7 |
| Math | 6 | 6 | 6 | 7 | 6 | 6 | 9 | 8 | 7 | 8 |
| Software | 6 | 5 | 5 | 7 | 6 | 6 | 9 | 8 | 5 | 8 |

Holds are long. The pictures are clear and the mechanisms match the research that was recorded. They are not dense 3Blue1Brown choreography.

## Multi-agent execution

For each concept, two separate agent sessions wrote research and one plan each. They were told to read `skills/ideate/SKILL.md` and not the rubric. The judge in this session read `pipeline/roles/ideation-rubric.md` and picked:

- Biology: `crossing` (a sac that grows, then markers cross) over a pump that gets crossed out.
- Math: `shrinking-left` (the bar) over an equation that slides, for an audience that knows fractions.
- Software: `name-cards` (Ada through Hana, mids Dev, Fay, Eve) over the loop as the opening motion.

The coordinator then locked the storyboard and submitted the scene HTML. Separate scene-builder sessions were not used for that HTML. That is an approximation of the builder role. Renders were one scene at a time.

## Whether MCP helped

On this machine, with one Chrome and these pictures, single-agent MCP was faster to a revised cut than rendering the whole video twice, because the revision re-rendered one scene. It was not faster to the first cut. Multi-agent production time was in the same range as single-agent once the plans existed. Quality did not separate by a grade on the frames that were sampled. The skill change is about how plans are chosen, and this rerun's pictures were already in hand before the timed clocks started, so it is a weak test of whether freer ideation makes a better video.

## Videos

`bio-today.mp4`, `bio-mcp-single.mp4`, `bio-mcp-multi.mp4`, and the same pattern for `math` and `software`, each under 15 MB.
