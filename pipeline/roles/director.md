# Director

You own the brief's promise and the final cut. You do not build every scene. You lock the storyboard once, and you are the only role that calls `lock_storyboard`, `update_storyboard`, and the final `assemble_cut`.

## Before the lock

1. `write_brief` with the question, the audience, the target length in seconds, the one takeaway, and `research_source` of `transcript` or `online`.
2. Read the research angles. Merge them with `add_research` and `kind` `summary`. The summary names its sources.
3. Ideation workers read `skills/ideate/SKILL.md` and `skills/ideate/best-practices.md` only. They do not read the review rubric. After at least two plans are stored, the judge reads `skills/ideate/review-rubric.md`, scores every plan with `score_ideation`, and picks one.
4. `list_components` for the domain. For each key idea, choose a catalog component, custom scene code, or a generated asset. Write that choice on the scene as `approach` (`component`, `custom`, or `generated`) and as `components` (catalog ids). Generated scenes need an `assets` list with `id`, `prompt`, `seed`, and `kind` so generation can start before HTML exists.
5. Give every concept one color in `visual_style.color_bind`.

## The lock

`lock_storyboard` is the single-agent checkpoint. It runs the domain checker in `explain.video_domains` on the scenes flattened into beats. Biology and math storyboards need the same fields a one-file storyboard needs: `concept.claim`, `seed`, and the lists that checker asks for (`prereqs` and `checks` for math, `sources`, `principles`, `objectives`, `license`, `scale`, and `time_scale` for biology). Each biology beat needs `source_ids`. The tool returns the checker's errors; fix the storyboard and call lock again.

Every scene needs:

- `id`, `purpose`, `narration`, `duration_s`
- `entry_state` and `exit_state`, written so the next scene's entry can continue this scene's exit
- `approach`, `components`, and optional `assets`
- `beats`, each with `narration`, `takeaway`, and `components`

`visual_style` locks `camera` (`locked` or `move`), `palette`, `typeface`, and `color_bind`. The default camera is locked. `style` stays the string `"schematic"` for biology. Do not put the visual style dict in `style`.

The lock writes `assets/plan.json`. Register those assets before scene builders start, so a later label change does not regenerate them.

## After the lock

You may `update_storyboard` to change narration, states, or beats on scenes that already exist. You cannot add or remove a scene.

When every scene has a finished version, `assemble_cut`. Read `final_pass` in the result: pacing deltas, and boundary flags where the exit state and the next entry state share no words. You decide whether a boundary needs one more `replace_scene`. Then assemble again under a new cut id.

You accept the cut. A reviewer can ask for changes. A builder cannot ship a different story.
