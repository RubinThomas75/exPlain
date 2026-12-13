"""Per-scene review.

Heuristics always run, and they name a scene, a version, and a change.
When a Gemini key is set, the existing video judge watches the scene preview
and its JSON fixes are appended. The rubric is the one in evals/rubric.md.
"""

import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
JUDGE = REPO / "evals" / "judge"


def _fix(scene_id, version, problem, change, criterion):
    return {
        "scene_id": scene_id,
        "version": version,
        "problem": problem,
        "change": change,
        "criterion": criterion,
    }


def heuristic_fixes(html, scene_id, version, actual_s, target_s, color_bind):
    fixes = []
    if "Math.random" in html or "Date.now" in html:
        fixes.append(_fix(
            scene_id, version,
            "The seek function calls Math.random or Date.now.",
            "Drive every position from t, the storyboard, and the seed. Remove Math.random and Date.now.",
            "correctness",
        ))
    if "cameraDrift(" in html or re.search(r"\bidle\s*\(", html):
        fixes.append(_fix(
            scene_id, version,
            "The scene calls cameraDrift or idle, which the style guide disables.",
            "Delete the call. Use lockedCamera, or one explicit cameraFrame that does not reverse.",
            "camera stability",
        ))
    if "spring(" in html:
        fixes.append(_fix(
            scene_id, version,
            "The scene uses spring. The default rate is smooth.",
            "Replace spring with Explain.smooth or Explain.play.",
            "smoothness",
        ))
    if color_bind and "color_bind" not in html:
        fixes.append(_fix(
            scene_id, version,
            "The locked color_bind is not referenced, so concept colors can drift.",
            "Paint each tracked concept from timeline.color_bind and do not introduce a second palette.",
            "resemblance to 3Blue1Brown",
        ))
    if target_s and actual_s and abs(actual_s - target_s) / target_s > 0.2:
        direction = "Shorten" if actual_s > target_s else "Lengthen"
        fixes.append(_fix(
            scene_id, version,
            f"The scene is {actual_s:.1f}s and the storyboard asked for about {target_s:.1f}s.",
            f"{direction} the narration so the measured duration lands within 20 percent of {target_s:.0f}s.",
            "narration sync",
        ))
    return fixes


def scene_prompt(question, domain, scene_id, version, purpose, narration):
    path = JUDGE / "scene_prompt.md"
    text = path.read_text(encoding="utf-8")
    note = ""
    if domain == "math":
        note = "Are equations transformed in place, or swapped?"
    elif domain == "product":
        note = (
            "This is a product-domain video: the target style is a light neutral canvas (#f4f7fa), "
            "white surface cards, clean sans-serif hierarchy, one product-blue accent (#1261e6), "
            "monospace pills for engineering/tool calls, persistent spatial anchors, and clear "
            "user-facing state changes that read even with the sound off."
        )
    return (
        text.replace("{QUESTION}", question or "")
        .replace("{DOMAIN_NOTE}", note)
        .replace("{SCENE_ID}", scene_id)
        .replace("{VERSION}", str(version))
        .replace("{PURPOSE}", purpose or "")
        .replace("{NARRATION}", narration or "")
    )


def parse_judge_payload(text):
    """Pull a JSON object with a fixes list out of a judge reply."""
    if not text:
        return None
    fenced = re.search(r"```json\s*(\{.*\})\s*```", text, re.S)
    raw = fenced.group(1) if fenced else None
    if raw is None:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            raw = text[start:end + 1]
    if not raw:
        return None
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None
    return payload


def gemini_scene_review(video, prompt):
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        return None
    if str(JUDGE) not in sys.path:
        sys.path.insert(0, str(JUDGE))
    import run_judge

    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    text = run_judge.judge_with_gemini(video, prompt, model)
    return {"model": model, "text": text, "payload": parse_judge_payload(text)}
