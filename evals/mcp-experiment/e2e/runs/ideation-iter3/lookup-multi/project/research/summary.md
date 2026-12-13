# summary

# How exPlain Turns a Prompt into a Rendered Explainer Video

## 1. MCP Surface and On-Disk State Machine
exPlain exposes 21 MCP tools (`pipeline/mcp_server.py`) over stdio (`Content-Length`) or `--http` (POST `/mcp` or `/`, plus `/health`). The tools map directly onto a gated stage sequence (`pipeline/service.py`):

1. **Intake:** `create_project` -> `write_brief`, `add_research`, `add_ideation_plan` -> `score_ideation`
2. **Planning & Lock:** `list_components`, `lock_storyboard`, `update_storyboard`
3. **Build:** `register_asset`, `submit_scene`, `replace_scene`, `get_job_status`
4. **Review & Export:** `inspect_scene`, `add_review_note`, `assemble_cut`, `get_metrics`

All state persists on disk under the project root: `.lock`, `project.json`, `brief.json`, `usage.json`, `storyboard.json`, and `storyboard.lock.json`, plus subdirectories `research/{summary.md,angles/}`, `ideation/{plans/,scores.json}`, `assets/`, `scenes/<id>/vNNN/`, `reviews/notes.jsonl`, `cuts/`, `jobs/`, and `metrics/`.

## 2. Server-Enforced Gates and the Storyboard Lock
`pipeline/service.py` enforces two explicit gates before any scene can render:
- **`score_ideation`:** Requires >=2 plans, scores of 1–5 across 7 rubric dimensions, and `faithfulness >= 3` for any selected plan.
- **`lock_storyboard`:** Requires `brief.json`, `research/summary.md`, >=2 plans, a selected plan, and storyboard validation (`domain`, `visual_style`, >=2 scenes, and `check_storyboard`).

Before lock, `submit_scene`, `replace_scene`, `update_storyboard`, `inspect_scene`, and `assemble_cut` all fail. After lock, ideation is frozen and re-locking is forbidden; `update_storyboard` can only patch existing scene IDs. Project metadata writes synchronize through `.lock` (`io_util.file_lock`), while spawning renders and `ffmpeg` concat run outside `.lock` so media work does not block state updates.

## 3. Bounded Render Queue and Async Jobs
`submit_scene` creates `v001` and `replace_scene` creates the next `vNNN` (`pipeline/render.py`, `pipeline/job_runner.py`). Each call spawns `job_runner.py` as a detached background CLI job whose status (`running -> done | error`) is persisted in `jobs/<id>.json` and read via `get_job_status`.

Actual rendering runs inside `render_slot()`, which bounds host concurrency via `EXPLAIN_RENDER_SLOTS` (default `2`, minimum `1`) using non-blocking `flock(LOCK_EX | LOCK_NB)` on `EXPLAIN_SLOT_DIR/slot-{i}` with `0.25 s` polling. Rendering executes `ensure_narration`, `export_video.py` (Chrome, not Playwright), and `ffmpeg` (360p preview, 6x4 contact sheet, 4 still PNGs, and final concat).

## 4. Review Loop, Roles, and Governance Nuance
Four roles (`pipeline/roles/*.md`) coordinate execution:
- **Coordinator:** Sequences phases and bounded parallelism; never locks or cuts.
- **Director:** Sole storyboard locker/patcher and final cutter.
- **Scene-Builders:** Cache assets, build/render one scene, and apply fixes.
- **Reviewer:** Inspects renders (`inspect_scene`) and logs structured notes (`{scene_id, version, problem, change, criterion}`) to `reviews/notes.jsonl` via `add_review_note` without editing code.

**Key enforcement nuance (`pipeline/review.py`):** There is no hard server-side verdict or resolve boolean gate in `review.py` (it provides heuristic/Gemini fix suggestions). Instead, role governance enforces the review loop (default 1 round: Reviewer logs notes -> Director orders `replace_scene` to produce `v002+` -> `assemble_cut`), while `assemble_cut` enforces the server-side check that every scene has a `done` render.
