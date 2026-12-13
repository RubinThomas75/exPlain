"""CLI for the 3D biology body engine and end-to-end Achilles -> Biceps demo.

Examples:
    python3 -m engines.biology.cli search "achilles"
    python3 -m engines.biology.cli demo --out out/bio-demo
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from engines.biology.service import BiologyService


def achilles_spec() -> dict:
    return {
        "title": "How the Achilles Tendon Works",
        "atlas": "ecorche",
        "side": "right",
        "color_bind": {
            "achilles": "#FFB84D",
            "gastrocnemius": "#FF6B5B",
            "soleus": "#58C4DD",
            "calcaneus": "#F0E9DC",
        },
        "shots": [
            {
                "id": "full_body_establish",
                "duration_s": 5.5,
                "transition_s": 0.0,
                "narration": "Your Achilles tendon is the largest and strongest tendon in the human body, anchoring the back of your lower leg.",
                "camera": {"focus": ["full_body"], "view": "anterior", "padding": 1.15},
                "highlights": [
                    {"targets": ["achilles tendon"], "color": "achilles", "pulse": True},
                ],
                "dim_others": 0.25,
                "labels": [],
            },
            {
                "id": "orbit_back_zoom_ankle",
                "duration_s": 8.0,
                "transition_s": 2.8,
                "narration": "Turning to the back of the ankle, the Achilles tendon bridges your calf muscles directly down to the heel bone.",
                "camera": {
                    "focus": ["achilles tendon", "calcaneus", "gastrocnemius"],
                    "view": "posterior",
                    "padding": 1.38,
                },
                "highlights": [
                    {"targets": ["achilles tendon"], "color": "achilles", "pulse": True},
                    {"targets": ["gastrocnemius"], "color": "gastrocnemius"},
                    {"targets": ["calcaneus"], "color": "calcaneus"},
                ],
                "dim_others": 0.68,
                "labels": [
                    {"target": "gastrocnemius", "text": "Gastrocnemius", "color": "gastrocnemius"},
                    {"target": "achilles tendon", "text": "Achilles Tendon", "color": "achilles"},
                    {"target": "calcaneus", "text": "Calcaneus (Heel)", "color": "calcaneus"},
                ],
            },
            {
                "id": "force_transmission",
                "duration_s": 8.5,
                "transition_s": 2.0,
                "narration": "When the gastrocnemius and deeper soleus contract, they pull upward through this elastic cord, lifting your heel with every step.",
                "camera": {
                    "focus": ["achilles tendon", "calcaneus", "soleus"],
                    "view": "posterolateral",
                    "padding": 1.42,
                },
                "highlights": [
                    {"targets": ["achilles tendon"], "color": "achilles", "pulse": True},
                    {"targets": ["soleus"], "color": "soleus"},
                    {"targets": ["calcaneus"], "color": "calcaneus"},
                ],
                "dim_others": 0.72,
                "labels": [
                    {"target": "soleus", "text": "Soleus (Deep Calf)", "color": "soleus"},
                    {"target": "achilles tendon", "text": "Achilles Tendon", "color": "achilles"},
                    {"target": "calcaneus", "text": "Heel Lever", "color": "calcaneus"},
                ],
                "arrows": [
                    {
                        "from_target": "calcaneus",
                        "to_target": "gastrocnemius",
                        "color": "achilles",
                        "label": "Upward Pull",
                    }
                ],
            },
            {
                "id": "closeup_insertion",
                "duration_s": 6.5,
                "transition_s": 1.8,
                "narration": "Like a stiff biological spring, it stores and releases energy cleanly at the heel every time you walk, run, or jump.",
                "camera": {
                    "focus": ["achilles tendon", "calcaneus"],
                    "view": "posterior",
                    "padding": 1.35,
                },
                "highlights": [
                    {"targets": ["achilles tendon"], "color": "achilles", "pulse": True},
                    {"targets": ["calcaneus"], "color": "calcaneus"},
                ],
                "dim_others": 0.75,
                "labels": [
                    {"target": "achilles tendon", "text": "Achilles Tendon", "color": "achilles"},
                    {"target": "calcaneus", "text": "Calcaneal Insertion", "color": "calcaneus"},
                ],
            },
        ],
    }


def biceps_followup_spec() -> dict:
    return {
        "title": "Moving On to the Biceps",
        "atlas": "ecorche",
        "side": "right",
        "color_bind": {
            "biceps": "#FF6B5B",
            "brachialis": "#58C4DD",
            "elbow": "#FFB84D",
            "bone": "#F0E9DC",
        },
        "shots": [
            {
                "id": "turn_to_front",
                "duration_s": 5.5,
                "transition_s": 2.6,
                "narration": "Now let's turn the same body around to face you and move up to the front of the upper arm.",
                "camera": {"focus": ["full_body"], "view": "anterior", "padding": 1.15},
                "highlights": [
                    {"targets": ["biceps brachii"], "color": "biceps", "pulse": True},
                ],
                "dim_others": 0.35,
                "labels": [
                    {"target": "biceps brachii", "text": "Biceps Brachii", "color": "biceps"},
                ],
            },
            {
                "id": "zoom_biceps",
                "duration_s": 9.0,
                "transition_s": 2.4,
                "narration": "The biceps brachii has two heads along the front of the humerus that cross the elbow to flex and rotate your forearm.",
                "camera": {
                    "focus": ["biceps brachii"],
                    "view": "anterior",
                    "padding": 1.45,
                },
                "highlights": [
                    {"targets": ["biceps brachii"], "color": "biceps", "pulse": True},
                    {"targets": ["brachialis"], "color": "brachialis"},
                ],
                "dim_others": 0.70,
                "labels": [
                    {"target": "biceps brachii", "text": "Biceps Brachii", "color": "biceps"},
                    {"target": "brachialis", "text": "Brachialis", "color": "brachialis"},
                ],
                "arrows": [
                    {
                        "from_target": "elbow",
                        "to_target": "biceps brachii",
                        "color": "biceps",
                        "label": "Flexion Pull",
                    }
                ],
            },
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="exPlain 3D Biology Body Engine CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search structures and aliases in the 3D atlas")
    p_search.add_argument("query", nargs="?", default="")
    p_search.add_argument("--layer", default=None)
    p_search.add_argument("--side", default=None)

    scene = sub.add_parser("scene", help="Preview or render a JSON anatomy scene")
    scene.add_argument("spec", type=Path)
    scene.add_argument("--project", default="anatomy")
    scene.add_argument("--scene-id", default="body")
    scene.add_argument("--continue-from")
    scene.add_argument("--keyframes-only", action="store_true")
    scene.add_argument("--no-audio", action="store_true")

    p_demo = sub.add_parser("demo", help="Run the Achilles -> Biceps + steering POC end-to-end")
    p_demo.add_argument("--project", default="bio-poc-demo")
    p_demo.add_argument("--root", default=None)
    p_demo.add_argument("--keyframes-only", action="store_true")
    p_demo.add_argument("--no-audio", action="store_true")

    args = parser.parse_args(argv)
    service = BiologyService(root=getattr(args, "root", None))

    if args.cmd == "search":
        print(json.dumps(service.bio_search_anatomy(args.query, layer=args.layer, side=args.side), indent=2))
        return 0

    if args.cmd == "scene":
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        meta = service.bio_create_scene(args.project, args.scene_id, spec, args.continue_from)
        if args.keyframes_only:
            result = service.bio_preview_keyframes(args.project, args.scene_id, meta["version"])
        else:
            result = service.bio_render_scene(args.project, args.scene_id, meta["version"], audio=not args.no_audio)
        print(json.dumps(result, indent=2))
        return 0

    if args.cmd == "demo":
        proj = args.project
        r1 = service.bio_create_scene(proj, "achilles", achilles_spec())
        r2 = service.bio_create_scene(proj, "biceps", biceps_followup_spec(), continue_from="achilles")
        # Demonstrate steering: "Show it from the side", "Keep the elbow in view", "Slow down the zoom"
        r3 = service.bio_steer_scene(
            proj,
            "biceps",
            [
                {"shot_id": "zoom_biceps", "view": "lateral"},
                {"shot_id": "zoom_biceps", "keep_in_view_add": ["elbow"]},
                {"shot_id": "zoom_biceps", "transition_scale": 1.75},
            ],
        )

        summary = {
            "achilles_created": r1,
            "biceps_followup_created": r2,
            "biceps_steered_v2": r3,
        }
        if args.keyframes_only:
            summary["achilles_preview"] = service.bio_preview_keyframes(proj, "achilles")
            summary["biceps_v1_preview"] = service.bio_preview_keyframes(proj, "biceps", version=r2["version"])
            summary["biceps_v2_steered_preview"] = service.bio_preview_keyframes(proj, "biceps", version=r3["version"])
        else:
            summary["achilles_render"] = service.bio_render_scene(proj, "achilles", audio=not args.no_audio)
            summary["biceps_v1_render"] = service.bio_render_scene(proj, "biceps", version=r2["version"], audio=not args.no_audio)
            summary["biceps_v2_steered_render"] = service.bio_render_scene(proj, "biceps", version=r3["version"], audio=not args.no_audio)
        print(json.dumps(summary, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
