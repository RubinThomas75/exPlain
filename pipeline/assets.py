"""Generated-asset cache keyed by prompt, seed, and kind.

Registering the same prompt and seed again returns the stored file and does
not overwrite it. A scene that only moves a label does not regenerate the asset.
Clips are extracted once to numbered frames and played back by timestamp.
"""

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from pipeline.errors import PipelineError

KINDS = ("image", "svg", "clip")


def asset_key(prompt, seed, kind):
    payload = json.dumps(
        {"prompt": str(prompt), "seed": int(seed), "kind": kind},
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def cache_root(project_dir):
    return Path(project_dir) / "assets" / "cache"


def _meta_path(project_dir, key):
    return cache_root(project_dir) / key / "meta.json"


def lookup(project_dir, prompt, seed, kind):
    path = _meta_path(project_dir, asset_key(prompt, seed, kind))
    if not path.is_file():
        return None
    meta = json.loads(path.read_text(encoding="utf-8"))
    meta["cached"] = True
    return meta


def register_asset(project_dir, prompt, seed, kind, source_path=None, label=None):
    if kind not in KINDS:
        raise PipelineError(f"kind must be one of {', '.join(KINDS)}.")
    if not isinstance(prompt, str) or not prompt.strip():
        raise PipelineError("An asset needs a prompt.")
    try:
        seed = int(seed)
    except (TypeError, ValueError) as error:
        raise PipelineError("seed must be an integer.") from error
    existing = lookup(project_dir, prompt, seed, kind)
    if existing is not None:
        existing["cached"] = True
        return existing
    if not source_path:
        raise PipelineError("No cached asset for that prompt and seed. Pass source_path.")
    source = Path(source_path)
    if not source.is_file():
        raise PipelineError(f"Asset source does not exist: {source}")
    key = asset_key(prompt, seed, kind)
    folder = cache_root(project_dir) / key
    folder.mkdir(parents=True, exist_ok=True)
    if kind == "clip":
        frame_pattern = str(folder / "f-%06d.png")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(source), "-vf", "fps=30", frame_pattern],
            check=True,
        )
        frames = sorted(folder.glob("f-*.png"))
        if not frames:
            raise PipelineError("The clip produced no frames.")
        filename = None
        count = len(frames)
        fps = 30
    else:
        filename = "asset" + source.suffix.lower()
        shutil.copyfile(source, folder / filename)
        count = 1
        fps = None
    meta = {
        "key": key,
        "prompt": prompt,
        "seed": seed,
        "kind": kind,
        "label": label,
        "file": filename,
        "count": count,
        "fps": fps,
        "cached": False,
    }
    (folder / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def stage_assets(project_dir, refs, dest):
    """Copy cached assets into dest/<id>/ and describe them for the timeline."""
    dest = Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    described = []
    for ref in refs:
        if not isinstance(ref, dict) or not ref.get("id"):
            raise PipelineError("Each asset reference needs an id.")
        meta = lookup(project_dir, ref.get("prompt", ""), ref.get("seed", 0), ref.get("kind"))
        if meta is None:
            raise PipelineError(
                f"Asset {ref['id']} is not cached. Call register_asset with its prompt and seed before submitting the scene."
            )
        target = dest / ref["id"]
        shutil.copytree(cache_root(project_dir) / meta["key"], target)
        (target / "meta.json").unlink(missing_ok=True)
        if meta["kind"] == "clip":
            described.append({
                "id": ref["id"],
                "kind": "clip",
                "prefix": f"assets/{ref['id']}/f-",
                "count": meta["count"],
                "fps": meta["fps"] or 30,
                "key": meta["key"],
            })
        else:
            described.append({
                "id": ref["id"],
                "kind": meta["kind"],
                "href": f"assets/{ref['id']}/{meta['file']}",
                "count": 1,
                "key": meta["key"],
            })
    return described
