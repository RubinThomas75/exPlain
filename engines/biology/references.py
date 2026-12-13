"""Bundled anatomy examples. Browsing the catalog never loads a renderer or model."""

import argparse
import tempfile
from pathlib import Path

from pipeline.errors import PipelineError
from pipeline.io_util import read_json

ROOT = Path(__file__).resolve().parents[2] / "skills/explain/references/anatomy"


def list_references(query=""):
    catalog = read_json(ROOT / "catalog.json")
    if not isinstance(query, str):
        raise PipelineError("query must be text.")
    terms = query.lower().replace("-", " ").split()
    matches = []
    for entry in catalog["references"]:
        summary = {k: v for k, v in entry.items() if k != "checks"}
        text = " ".join(
            [entry["id"], entry["title"], entry["use"], *entry["tags"]]
        ).lower()
        if all(term in text for term in terms):
            matches.append(summary)
    return {**catalog, "references": matches}


def get_reference(reference_id):
    catalog = read_json(ROOT / "catalog.json")
    for entry in catalog["references"]:
        if entry["id"] == reference_id:
            spec = read_json(ROOT / (entry["id"] + ".json"))
            return {
                **entry,
                "spec": spec,
                "image": str(ROOT / (entry["id"] + ".png")),
                "width": catalog["width"],
                "height": catalog["height"],
                "timestamp_s": round(
                    sum(s["duration_s"] for s in spec["shots"]) - 0.1, 4
                ),
            }
    raise PipelineError("Unknown reference. Choose an ID from bio_list_references.")


def preflight(spec, timeline):
    """Check settled framing directly from the camera matrices, without rendering."""
    from engines.biology.camera import verify_framing
    from engines.biology.spec import validate_spec

    cropped = {}
    for shot in timeline.shots:
        boxes = [(t.query, t.bbox_min, t.bbox_max) for t in shot.framing_targets]
        report = verify_framing(shot.to_pose, boxes)
        if not report["all_in_frame"]:
            cropped[shot.id] = [
                t["target"] for t in report["targets"] if not t["in_frame"]
            ]

    def visual_key(scene):
        # Narration and title changes leave uncaptioned reference compositions intact.
        return {
            **{
                k: v
                for k, v in scene.items()
                if k not in ("title", "tts", "voice", "shots")
            },
            "shots": [
                {k: v for k, v in shot.items() if k != "narration"}
                for shot in scene["shots"]
            ],
        }

    matched = None
    if spec.get("style") == "studio" and not cropped:
        key = visual_key(spec)
        for entry in list_references()["references"]:
            candidate = validate_spec(get_reference(entry["id"])["spec"])
            if visual_key(candidate) == key:
                matched = entry["id"]
                break
    return {
        "aspect": "16:9",
        "cropped_targets": cropped,
        "matched_reference": matched,
        "next_action": "steer" if cropped else "render" if matched else "preview_once",
    }


def review_times(shot):
    """Sample the camera move, the reveal and the hold in scene seconds."""
    times = []
    if shot.transition_s:
        times = [shot.start_s + shot.transition_s * f for f in (0, 0.5, 0.8)]
    times.append(
        shot.end_s - min(0.1, (shot.end_s - shot.start_s - shot.transition_s) / 2)
    )
    return [round(t, 5) for t in times]


def rebuild(check):
    from PIL import Image, ImageChops

    from engines.biology.renderer import render_keyframes
    from engines.biology.spec import validate_spec

    changed = []
    with tempfile.TemporaryDirectory() as tmp:
        for summary in list_references()["references"]:
            ref = get_reference(summary["id"])
            result = render_keyframes(
                validate_spec(ref["spec"]),
                Path(tmp) / ref["id"],
                timestamps=[ref["timestamp_s"]],
                width=ref["width"],
                height=ref["height"],
            )
            frame = result["keyframes"][0]
            if frame["shot_id"] != ref["shot_id"] or not result["all_targets_in_frame"]:
                raise PipelineError(f"Check target and framing for {ref['id']}")
            output = Path(ref["image"])
            if check:
                with Image.open(output) as old, Image.open(frame["path"]) as new:
                    if (
                        old.size != new.size
                        or ImageChops.difference(old, new).getbbox()
                    ):
                        changed.append(ref["id"])
            else:
                output.write_bytes(Path(frame["path"]).read_bytes())
            print(ref["id"], ref["timestamp_s"])
    if changed:
        raise PipelineError(
            f"Reference pixels changed. Inspect {changed} before updating."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare pixels without updating the library",
    )
    rebuild(parser.parse_args().check)
