# summary

# How exPlain Turns a Prompt into an Explainer Video

## 1. MCP Surface and On-Disk State
`pipeline/mcp_server.py` exposes 21 MCP tools over stdio (`Content-Length`) or `--http` (`POST /mcp` or `/`, `GET /health`):
- **Intake**: `create_project`, `write_brief`, `add_research` (`angle`|`summary`), `add_ideation_plan`, `score_ideation`
- **Plan/Lock**: `list_components`, `lock_storyboard`, `update_storyboard`
- **Build**: `register_asset`, `submit_scene`, `replace_scene`, `get_job_status`, `preview_scene`
- **Review/Cut**: `inspect_scene`, `add_review_note`, `list_review_notes`, `assemble_cut`, `get_cut`, `get_metrics`, `get_project`, `record_usage`

`pipeline/service.py` enforces gated stage progression: `create_project -> write_brief -> add_research -> add_ideation_plan (>=2) -> score_ideation -> lock_storyboard -> submit_scene/replace_scene -> optional add_review_note -> assemble_cut`. On-disk state: `project.json`, `brief.json`, `research/{summary.md,angles/*.md}`, `ideation/{plans/*.json,scores.json}`, `storyboard.json`, `storyboard.lock.json`, `assets/plan.json`, `scenes/{id}/vNNN/{plan.json,scene.html,meta.json}`, `reviews/notes.jsonl`, `cuts/{cut_id}/{video.mp4,manifest.json}`, `jobs/`, `metrics/`, `.lock`.

## 2. Gates and Storyboard Lock
`score_ideation` requires >=2 plans and `faithfulness >= 3` (`FAITHFULNESS_GATE`) for non-`none` selection. `lock_storyboard` checks `brief.json`, `research/summary.md`, >=2 plans, truthy `selected` (not `another_pass`), and `check_storyboard`, writing `storyboard.json`, `storyboard.lock.json`, and `assets/plan.json`.

Pre-lock, scene/update/inspect/cut fail ("The storyboard is not locked yet."). Post-lock, `storyboard.lock.json` freezes `add_ideation_plan`/`score_ideation`, re-lock fails ("already locked"), and `update_storyboard` patches existing scene IDs only ("Add and remove are locked."). Mutating writes synchronize via `file_lock(path / ".lock")`.

## 3. Render Queue and Bounded Slots
`pipeline/job_runner.py` and `pipeline/render.py` decouple submission from rendering: `submit_scene` (`v001`) and `replace_scene` (`vNNN`) launch detached `python -m pipeline.job_runner JOB.json` processes so agents can disconnect. Under `.lock`, `jobs/<job>.json` and `meta.json` transition `running -> done | error` and log `scene_rendered`/`scene_render_failed`.

`render_slot()` enforces `EXPLAIN_RENDER_SLOTS` (default `2`, min `1`) via non-blocking `fcntl.flock(LOCK_EX|LOCK_NB)` on `slot-{0..count-1}` (`EXPLAIN_SLOT_DIR` or `~/.cache/explain/slots`, `0.25 s` poll). `render_version` runs `ensure_narration`, Chrome `renderers/video/export_video.py` (refusing to overwrite `video.mp4`), and `ffmpeg` (360p preview, contact sheet, full frames, `concat_videos`).

## 4. Review Loop: Role Governance vs. Server Gates
`pipeline/roles/*.md` separates roles: Coordinator sequences stages/parallelism (never locks/cuts); Director solely locks/patches the storyboard and cuts; Scene-Builder owns one scene and applies `replace_scene` fixes; Reviewer inspects versions (`inspect_scene`) and writes `{scene_id, version, problem, change, criterion}` notes via `add_review_note` to `reviews/notes.jsonl` without editing scenes.

**Key nuance**: `pipeline/review.py` enforces no server-side verdict/resolve gate (it exports heuristic checks and optional Gemini fix helpers). Role governance drives the loop (Reviewer logs notes -> Scene-Builder calls `replace_scene` -> Director calls `assemble_cut`), while `assemble_cut` enforces the server-side gate that every storyboard scene's chosen version has `meta.status == "done"`.
