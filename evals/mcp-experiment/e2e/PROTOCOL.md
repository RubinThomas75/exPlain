# End-to-end cell protocol

Each cell starts from the prompt in `evals/mcp-experiment/prompts.json` and makes its own video. Nothing is copied from another cell or from an earlier run.

## Do not read

- `evals/mcp-experiment/today/`
- `evals/mcp-experiment/multi/`
- `evals/mcp-experiment/logs/`
- `evals/mcp-experiment/NOTE.md`
- `evals/mcp-experiment/run_single.py`
- `evals/mcp-experiment/run_multi.py`
- `evals/mcp-experiment/render_multi_cut.py`
- `evals/results/`
- `projects/`
- `/opt/cursor/artifacts/`
- `/tmp/explain-rerun/`
- `/tmp/explain-runs/`
- any `evals/mcp-experiment/e2e/runs/` directory other than this cell

Worked examples under `examples/` and the domain notes under `skills/explain/references/` are format references. Do not reuse their pictures, narration, or names for this prompt.

## Clock

The orchestrator writes `start`. You write stage marks at the moment a stage finishes, before the next stage:

```sh
python3 evals/mcp-experiment/e2e/mark.py CELL stage NAME
```

Names, in order, only for stages you actually finish: `brief`, `research`, `ideation`, `pick`, `visual-plan`, `storyboard`, `build`, `first-cut`, `review`, `revised-cut`.

`first-cut` is the moment a watchable video file exists, after a successful export. A failed export is not a first cut. `review` is the moment the review notes are written. `revised-cut` is the moment the revised video file exists.

## Usage

Do not estimate tokens, turns, or model calls. If the runtime shows you `input_tokens`, `output_tokens`, or `cached_tokens` as integers, record them:

```sh
python3 evals/mcp-experiment/e2e/mark.py CELL usage '{"input_tokens": 10}'
```

If you do not see those integers, do not call `usage`. The orchestrator counts sessions and MCP calls from its own logs.

## Scheduling

One cell runs at a time. A cell does not render while another cell is rendering. An MCP cell uses one server process with `EXPLAIN_RENDER_SLOTS=2`, so two scenes from that cell may render together. A today cell exports one video at a time. Each cell has its own narration cache at `/tmp/explain-e2e/narration/CELL`, so a later cell does not reuse an earlier cell's speech.

## Shared production rules

- Audience, length, and takeaway are the prompt's. About two minutes. After the first successful export, if the duration is outside 90–150 seconds, the single revision may shorten or lengthen the narration. Do not run a second review round.
- Voice is Kokoro `af_heart`. Do not pass a different voice.
- One review uses `evals/rubric.md`. A fix names the object, the change, and the second it happens. A scene that does not need a fix gets no invented change.
- Stay faithful to the research you wrote. Flag where an analogy stops.
- Run from the repository root `/agent/repos/exPlain`.

## Today (one agent, no MCP)

Read `skills/explain/SKILL.md`, then `skills/explain/references/video.md`, the style note, the component note, and the domain note for this cell. Read `skills/ideate/SKILL.md` when you sketch plans. Do not read `pipeline/roles/ideation-rubric.md`. Do not call pipeline tools.

Write this cell's files under `evals/mcp-experiment/e2e/runs/CELL/`:

- `brief.md`
- `research.md` with sources you actually opened
- `plans/` two or three different plans, as the ideation skill describes for someone working alone
- `pick.md` saying which plan you chose and why
- `storyboard.json` in the flat shape `python3 -m explain.video_domains` checks
- `scene.html` one document, with the markers in the video note
- `review.md` after you have looked at frames of the first cut
- `video-cut1.mp4` and `video-cut2.mp4` if the review changed the scene, otherwise the second file can be a copy of the first and `review.md` says nothing needed a change

Export only with:

```sh
EXPLAIN_NARRATION_CACHE=/tmp/explain-e2e/narration/CELL \
  python3 evals/mcp-experiment/e2e/export_today.py CELL \
  evals/mcp-experiment/e2e/runs/CELL/storyboard.json \
  evals/mcp-experiment/e2e/runs/CELL/scene.html \
  evals/mcp-experiment/e2e/runs/CELL/video-cut1.mp4
```

Use a new output path for the revised cut. Check frames with ffmpeg and read the images before writing `review.md`. Then revise the scene and export the revised cut.

## Single-agent MCP

One agent does every stage. Talk to the pipeline only through:

```sh
python3 evals/mcp-experiment/e2e/mcp_call.py CELL TOOL '{"project_id":"PROJECT"}'
```

or with the JSON object on stdin when it is large. The server is already running. Project id is `e2e-CELL` with the cell name's underscores removed... the orchestrator gives the exact project id in the task.

Read `pipeline/roles/coordinator.md` and follow it from brief through metrics. For ideation, read `skills/ideate/SKILL.md` and not the rubric. Write two or three plans. When you switch to judging, then read `pipeline/roles/ideation-rubric.md` and call `score_ideation`. Then read `pipeline/roles/director.md` and `pipeline/roles/scene-builder.md` as you change jobs. You are the reviewer for the one review round: read `pipeline/roles/reviewer.md` and `evals/rubric.md`, call `inspect_scene`, and write notes you can act on.

`list_components` for the catalog. `approach` may be `custom`. Build the scenes yourself in this session. Wait for renders with `get_job_status`. Assemble `cut-1`, review, `replace_scene` only where a note requires it, assemble `cut-2`.

Call `record_usage` only with integers you measured. Leave tokens unset when you do not have them.

## Multi-agent MCP

The orchestrator starts a separate session per role. You do only the role named in your task.

Workers call the same `mcp_call.py` command. Research workers call `add_research` and do not write plans. Ideation workers read `skills/ideate/SKILL.md`, not `pipeline/roles/ideation-rubric.md`, and each submits one plan with `add_ideation_plan`. The judge reads the rubric and calls `score_ideation`. The director locks the storyboard and assembles cuts. Each scene builder reads `pipeline/roles/scene-builder.md`, authors only its scene, and calls `submit_scene` or `replace_scene`. The reviewer reads `pipeline/roles/reviewer.md`, watches the cut, and calls `add_review_note`. Builders do not approve the cut. The director does.

Ideation workers do not call `update_storyboard` and do not edit `skills/ideate/best-practices.md`.

## Lead-researcher front

This section is the written procedure for the partial cells in `runs/lead/`. It does not change the today or multi-agent sections above, and it is not a reason to rerun those cells. Do not produce a video.

Scope is the prompt through the picked plan. Stop before the visual plan. Do not storyboard, build, render, or export.

One cell runs at a time. Each cell starts from its prompt in `evals/mcp-experiment/prompts.json` and from an empty project. Do not reuse research, plans, or files from another cell. While producing the cell, do not read another directory under `evals/mcp-experiment/e2e/runs/`, or the paths listed under "Do not read".

Set `EXPLAIN_E2E_RUNS` to `evals/mcp-experiment/e2e/runs/lead` and use the cell id `bio` or `math`, so marks land in `runs/lead/bio` or `runs/lead/math`.

The brief is `create_project` and `write_brief` from that prompt. `research_source` is `online`.

Research is one lead session. The lead reads `skills/research/SKILL.md` and follows it. The lead decides which questions need a lookup and is the session that starts helper sessions, in parallel, only for those questions. The coordinator does not assign a research roster and does not start a merge session. The lead writes the summary with `add_research` and `kind` `summary`. A helper, when started, gets one narrow question and returns facts, sources, and caveats, not a report. If the host cannot start sessions, the lead does the lookup itself.

Ideation follows the coordinator. Two or three workers each read `skills/ideate/SKILL.md` and not `pipeline/roles/ideation-rubric.md`, and each submits one plan with `add_ideation_plan`. A judge who wrote none of the plans then reads the rubric and calls `score_ideation`.

Stage marks, at the moment the stage finishes: `brief`, `research`, `ideation`, `pick`. Also record orchestrator marks `prompt`, `research-start`, `research-notes-done`, `ideation-start`, and `judge-start`. When a helper session starts, record `helper-spawn-<slug>`. When it returns, record `helper-return-<slug>`.

Call pipeline tools only through `python3 evals/mcp-experiment/e2e/mcp_call.py CELL TOOL JSON`.
