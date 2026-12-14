# Scene pipeline

Shared production for one exPlain video. The project directory holds the brief, research, ideation, locked storyboard, versioned scenes, reviews, cuts, and metrics. `renderers/video/export_video.py` is still the renderer: 30 fps, Kokoro by default (`af_heart`), rewind check, then FFmpeg.

Agents call an MCP server. One agent can call every tool itself. A coordinator can hand research to one lead, who may start helpers, and can hand ideation to workers, one builder per scene, and a reviewer.

## Tools

`create_project`, `write_brief`, `add_research`, `add_ideation_plan`, `score_ideation`, `lock_storyboard`, `update_storyboard`, `list_components`, `register_asset`, `submit_scene`, `replace_scene`, `get_job_status`, `preview_scene`, `inspect_scene`, `add_review_note`, `list_review_notes`, `assemble_cut`, `get_cut`, `get_metrics`, `get_project`, `record_usage`.

Roles: [director](roles/director.md), [scene builder](roles/scene-builder.md), [reviewer](roles/reviewer.md), [coordinator](roles/coordinator.md). The research lead reads [skills/research/SKILL.md](../skills/research/SKILL.md) and writes the summary. Ideation workers read [skills/ideate/SKILL.md](../skills/ideate/SKILL.md). The judge and the reviewer read [pipeline/roles/ideation-rubric.md](roles/ideation-rubric.md) when scoring plans. Drafters do not.

### 3D anatomy

Use `bio_list_references` for discovery, `bio_get_reference` for an image and editable spec, and `bio_search_anatomy` for valid structures. The [review workflow](../skills/explain/references/domains/biology.md) covers `bio_create_scene`, `bio_preview_keyframes`, `bio_steer_scene` and `bio_render_scene`. MCP returns JSON first and inline image blocks in `image_order`. The client agent performs the visual comparison.

## Clients

Stdio (Content-Length framing):

```sh
python3 -m pipeline.mcp_server
```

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

HTTP, one JSON-RPC message per POST, JSON response:

```sh
python3 -m pipeline.mcp_server --http 127.0.0.1:8765
```

`POST /mcp` with `Content-Type: application/json` and `Accept: application/json, text/event-stream`. `GET /health` checks the process.

The shell entry is the same code:

```sh
python3 -m pipeline.cli list_components '{"domain": "biology"}'
```

## Catalog

`list_components` reads `components/registry.json`, every `components/**/catalog.json`, and every `components/**/*.meta.json`. Adding a component is a function in the module, an id in the registry, and either a catalog entry or a `*.meta.json` file. The next `list_components` call returns it. Agent prompts do not list components.

A meta file for an id the registry does not know yet is returned with `registered: false`, so it is visible before it is wired in.

## Assets and renders

`register_asset` keys an image, SVG, or clip by prompt, seed, and kind. A second register with the same key returns the stored bytes and does not overwrite them. Clips are extracted to frames once. A scene plays a frame with `assetURL(id, t)` from the shell, or from `timeline.assets` in hand-written HTML. The exporter copies that directory next to the stage when `--asset-dir` is set. The worker passes it.

`submit_scene` and `replace_scene` start `python -m pipeline.job_runner`, which renders that version only. Narration wavs are cached by backend, voice, and text, so a label change does not resynthesize speech. `assemble_cut` concatenates the chosen versions and writes a final pass over pacing and scene boundaries.

`EXPLAIN_RENDER_SLOTS` (default 2) caps concurrent Chrome renders. `EXPLAIN_PROJECTS` moves the project root. `CHROME_BIN` selects Chrome.

## Review

`inspect_scene` writes a contact sheet and a low-resolution preview, and full-resolution frames when asked. Fixes name the scene id and the version. The criteria are `evals/rubric.md`. With `GEMINI_API_KEY` or `GOOGLE_API_KEY`, the existing judge in `evals/judge/` watches the preview. Without a key, the heuristics still run and a person or another model watches the preview.


### Include the shared body in a local cut

Set a storyboard scene's `approach` to `anatomy` wherever a body shot helps orient the viewer. Submit it through the same CLI and render queue as a diagram.

```sh
python -m pipeline.cli submit_scene '{"project_id":"demo","scene_id":"body-context"}'
```

The default is the studio body at the planned duration. Supply `anatomy_spec` for a custom camera path or anatomy reveal, with one shot per narration beat. Narration text, voice, and backend come from the storyboard. Set `tts` to `kokoro` to require that backend.

Use `get_job_status` to check each render and `assemble_cut` to join the chosen versions in storyboard order.
