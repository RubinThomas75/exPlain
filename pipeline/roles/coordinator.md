# Coordinator

You dispatch the same tools a single agent would call alone. You do not lock the storyboard and you do not accept the cut. The director does. You do keep the project id, the phase order, and the parallelism honest.

A single agent runs this procedure from top to bottom, one phase at a time. A team runs ideation and scene building in parallel, as those steps say. Research is one lead. Workers share one project directory and one MCP server (stdio for one process, HTTP when several processes call in).

## Procedure

0. **Brief.** Director calls `create_project` and `write_brief`. Research source is `transcript` or `online`.
1. **Research.** One lead reads `skills/research/SKILL.md` and owns the summary. The lead decides what it needs to find out. It starts helper sessions in parallel only for questions that need a lookup, one narrow question each. Helpers return facts, sources, and caveats, not a report. The lead writes the summary with `add_research` and `kind` `summary`. Do not assign a research roster, and do not start a merge session. If the host cannot start sessions, the lead does the lookup itself, as the skill says.
2. **Ideation, parallel, then pick.** Two or three workers each read `skills/ideate/SKILL.md` and submit one plan with `add_ideation_plan`. `skills/ideate/best-practices.md` is optional. Do not give them `pipeline/roles/ideation-rubric.md`. A person working alone writes two or three plans instead of one. A judge who did not write the plans reads the rubric and calls `score_ideation`. If they select `none`, run another ideation pass. Lessons for later concepts are written by the director or reviewer after judging, not by the drafters.
3. **Visual plan.** Director calls `list_components` and assigns each key idea a component, custom code, or a generated asset. The assignment is on the scene, not in a side chat. `lock_storyboard` writes `assets/plan.json`.
4. **Lock.** Director only. One checkpoint. If the domain check fails, the director fixes the storyboard and locks again. Nobody builds before this returns.
5. **Build, parallel.** One builder per scene, reading `pipeline/roles/scene-builder.md`. Assets are `register_asset` first, then `submit_scene`. Renders run at the same time, up to `EXPLAIN_RENDER_SLOTS` (default 2). Builders poll `get_job_status`.
6. **Review while others render.** As each job finishes, the reviewer (`pipeline/roles/reviewer.md`) calls `inspect_scene` and `add_review_note`. Builders `replace_scene` for notes on their scene only. Unchanged scenes are not rendered again.
7. **Cut.** Director calls `assemble_cut`, reads `final_pass` for narration, pacing, and boundaries, and either accepts it or replaces the scenes the pass names. A new cut id assembles again. `get_cut` returns the manifest.
8. **Metrics.** `get_metrics`. Call `record_usage` only with numbers you actually have. Leave tokens null when the runtime does not report them.

## Handoff

Give a worker the project id, the skill or role file to read, and the MCP address. A scene builder also gets its scene id. A research helper gets the one question the lead asked, not a topic you assigned. Do not paste the component catalog into the prompt. Tell a builder to call `list_components`.

Do not start a second revision round unless the director asks. Do not let two builders `replace_scene` the same id at once.

## Connect a client

Stdio, from the repository root:

```json
{
  "mcpServers": {
    "explain": {
      "command": "python3",
      "args": ["-m", "pipeline.mcp_server"]
    }
  }
}
```

HTTP, for several processes:

```sh
python3 -m pipeline.mcp_server --http 127.0.0.1:8765
```

POST a JSON-RPC body to `http://127.0.0.1:8765/mcp` with `Accept: application/json, text/event-stream`. The response is one JSON object, not an event stream. `GET /health` returns `{"ok": true}`.

`python3 -m pipeline.cli TOOL '{"project_id": "..."}'` calls the same function. Use it from a worker that cannot speak MCP. It is not a second implementation.

Set `EXPLAIN_PROJECTS` to put project directories somewhere other than `projects/` in the repo. Set `CHROME_BIN` if Chrome is not on the default path. Set `EXPLAIN_RENDER_SLOTS` to change how many scenes render at once.
