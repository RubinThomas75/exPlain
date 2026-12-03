"""Presentation scenes: each scene's output schema, prompt guidance, and validator.

Models fill a scene's schema; this module validates the result. The host application renders the validated result.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

LIMITS_PATH = ROOT / "presentation_limits.json"
PRESENTATION_LIMITS = json.loads(LIMITS_PATH.read_text())
_TITLE = PRESENTATION_LIMITS["title"]
_BRIEF, _REC, _EXP = (PRESENTATION_LIMITS[name] for name in ("brief", "recommendation", "explainer"))


def _text(limit):
    return {"type": "string", "maxLength": limit}


def _object(properties):
    return {"type": "object", "additionalProperties": False, "properties": properties,
            "required": list(properties)}


def _mode(name):
    return {"type": "string", "enum": [name]}


_LINK_INDEX = {"type": "integer", "minimum": 1, "maximum": _EXP["beats"]}

EXPLAINER_SCHEMA = _object({
    "mode": _mode("explainer"), "title": _text(_TITLE),
    "kind": {"type": "string", "enum": _EXP["kinds"]},
    "definition": _text(_EXP["context"]), "source": _text(_EXP["context"]),
    "structure": {"type": "array", "maxItems": _EXP["structure"], "items": _text(_EXP["structure_item"])},
    "downstream": _text(_EXP["context"]),
    "beats": {"type": "array", "minItems": _EXP["beats_min"], "maxItems": _EXP["beats"], "items": _object({
        "label": _text(_EXP["beat_label"]), "detail": _text(_EXP["beat_detail"]),
        "symbol": {"type": "string", "enum": _EXP["symbols"]}, "cue": _text(_EXP["cue"])})},
    "links": {"type": "array", "minItems": 1, "maxItems": _EXP["links"], "items": _object({
        "from": _LINK_INDEX, "to": _LINK_INDEX, "label": _text(_EXP["link_label"]),
        "status": {"type": "string", "enum": ["observed", "proposed"]}})},
})
RECOMMENDATION_SCHEMA = _object({
    "mode": _mode("recommendation"), "title": _text(_TITLE),
    "intent": _text(_REC["intent"]), "outcome": _text(_REC["outcome"]), "verdict": _text(_REC["verdict"]),
    "recommendation": _text(_REC["recommendation"]),
    "reasons": {"type": "array", "maxItems": _REC["reasons"], "items": _text(_REC["reason"])},
})
BRIEF_SCHEMA = _object({
    "mode": _mode("brief"), "title": _text(_TITLE),
    "layout": {"type": "string", "enum": ["focus", "pair", "progression", "list"]},
    "points": {"type": "array", "maxItems": _BRIEF["points"], "items": _object({
        "label": _text(_BRIEF["point_label"]), "text": _text(_BRIEF["point_text"])})},
})

COMMON_GUIDANCE = (
    "Choose a presentation using BOTH the user's request and the actual findings. "
    "Write every visual detail as a complete, concise thought; never stop in the middle of a word or clause. "
    "Keep visual text to the few words that carry meaning. Do not copy full spoken sentences into the visual "
    "or invent filler. The spoken field is the answer to say aloud, not visual labels. Do not invent findings. "
)
EXPLAINER_GUIDANCE = (
    "Explainer only when the answer describes at least two grounded entities or states and a real process, "
    "relationship, or change that benefits from animation. Its beats are things being explained, never user actions; "
    f"give {_EXP['beats_min']}-{_EXP['beats']} short beats with concise labels and details, and 1-{_EXP['links']} "
    "labeled, supported links between them. "
    "Define the central object in plain language, name where its inputs come from, "
    "and distinguish how it is produced from what its internal structure means. Put these in definition, source, "
    f"and a 2-{_EXP['structure']} item structure chain when the answer supports one. Use downstream for a "
    "separately produced result. Leave unsupported fields empty. "
    "Speak the definition, source, key relationships, and outcome naturally, in roughly the order they will appear. "
    "Name important loops and branches; do not flatten a graph into a list. "
    "Order beats by the spoken teaching sequence. Use a comparison for peer alternatives rather than inventing a process. "
    "Name each beat in the spoken answer, in beat order, using its short label so its visual can follow the narration. "
    "For each link, use observed only for a current supported handoff and proposed for an unwired or conditional connection. "
    "For each beat choose one grounded visual symbol from " + ", ".join(_EXP["symbols"]) + ". "
    f"Use a label of at most {_EXP['beat_label']} characters and a cue of at most {_EXP['cue']} characters naming "
    "the one payload or state change worth seeing. Leave cue empty when no such cue is supported. "
    "The visual is an image of the relationships, not a copy of the spoken answer. "
    "Number link references from 1 to the number of beats. Use a backward link only for an actual feedback or repair return. "
    "If the content also ends with a recommendation, keep it in the spoken answer rather than making it a beat. "
    "Choose kind " + ", ".join(_EXP["kinds"]) + " to fit those relationships. "
)
RECOMMENDATION_GUIDANCE = (
    "Recommendation when the main answer is feasibility, judgment, a tradeoff, or what to do, even if the question says how. "
    f"Write a clear recommendation and optional intent, outcome, verdict, and 0-{_REC['reasons']} short reasons. "
    "Leave fields that add no meaning empty; do not invent ordered steps. "
)
BRIEF_GUIDANCE = (
    "For Brief, make a takeaway slide, never a transcript: a short, complete conclusion in title, "
    "plus concise visual points when they help. A title alone is suitable only when that conclusion "
    "fully conveys a single simple finding. Never cut a sentence off to make a title. "
    "Choose layout focus for one conclusion with at most one supporting point, pair for two related points, "
    "progression for a grounded before/after or cause/effect relationship, or list for "
    f"2-{_BRIEF['points']} peer items or types. "
    f"For an inventory or a summary of several distinct findings or work areas, use list with 2-{_BRIEF['points']} "
    "grouped points that preserve the substantive categories and their status. Do not collapse such "
    "an answer to a headline with no points. Lists are peer categories, not ordered process steps. "
    f"Point labels name their real roles (at most {_BRIEF['point_label']} characters); each point text is at most "
    f"{_BRIEF['point_text']} characters. "
)


def brief_presentation(spoken):
    sentence = re.split(r'(?<=[.!?])\s+', " ".join(spoken.split()), maxsplit=1)[0]
    title = sentence.strip(" .,!?:;")
    if len(title) > 80:
        clause = re.split(r'[,;:]\s+', title, maxsplit=1)[0]
        if 20 <= len(clause) <= 80:
            title = clause
        else:
            title = title[:79].rsplit(' ', 1)[0].rstrip(" .,!?:;") + '…'
    return {"mode": "brief", "title": title or "Key point", "layout": "focus", "points": []}


def _clean(value, limit, required=False):
    """Return stripped text within limit, '' for absent optional text, or None when invalid."""
    if value is None and not required:
        return ""
    if not isinstance(value, str) or len(value.strip()) > limit or (required and not value.strip()):
        return None
    return value.strip()


def _brief_plan(plan, title):
    layout, points = plan.get("layout"), plan.get("points")
    if layout not in ("focus", "pair", "progression", "list") or not isinstance(points, list):
        return None, "brief: invalid layout or points"
    allowed = {"focus": (0, 1), "pair": (2, 2), "progression": (2, 2), "list": (2, _BRIEF["points"])}[layout]
    if not allowed[0] <= len(points) <= allowed[1]:
        return None, f"brief: {layout} with {len(points)} points"
    cleaned = [{"label": _clean(point.get("label"), _BRIEF["point_label"], True),
                "text": _clean(point.get("text"), _BRIEF["point_text"], True)}
               for point in points if isinstance(point, dict)]
    if len(cleaned) != len(points) or any(None in point.values() for point in cleaned):
        return None, "brief: point text missing or too long"
    return {"mode": "brief", "title": title, "layout": layout, "points": cleaned}, None


def _recommendation_plan(plan, title):
    recommendation = _clean(plan.get("recommendation"), _REC["recommendation"], True)
    reasons = plan.get("reasons")
    if not recommendation:
        return None, "recommendation: recommendation missing or too long"
    if (not isinstance(reasons, list) or len(reasons) > _REC["reasons"]
            or any(not _clean(reason, _REC["reason"], True) for reason in reasons)):
        return None, "recommendation: invalid reasons"
    # Optional context that runs too long is dropped rather than rejecting the card.
    fields = {name: _clean(plan.get(name), _REC[name]) or "" for name in ("intent", "outcome", "verdict")}
    return {"mode": "recommendation", "title": title, **fields, "recommendation": recommendation,
            "reasons": [reason.strip() for reason in reasons]}, None


def _explainer_plan(plan, title):
    if plan.get("kind") not in _EXP["kinds"]:
        return None, "explainer: unknown kind"
    context = {name: _clean(plan.get(name), _EXP["context"]) for name in ("definition", "source", "downstream")}
    structure = plan.get("structure", [])
    if (None in context.values() or not isinstance(structure, list) or len(structure) > _EXP["structure"]
            or len(structure) == 1 or any(not _clean(value, _EXP["structure_item"], True) for value in structure)):
        return None, "explainer: invalid context or structure"
    beats, links = plan.get("beats"), plan.get("links")
    if not isinstance(beats, list) or not _EXP["beats_min"] <= len(beats) <= _EXP["beats"]:
        return None, "explainer: beat count"
    if any(not isinstance(beat, dict) or not _clean(beat.get("label"), _EXP["beat_label"], True)
           or not _clean(beat.get("detail"), _EXP["beat_detail"], True) for beat in beats):
        return None, "explainer: beat label or detail missing or too long"
    if not isinstance(links, list) or not 1 <= len(links) <= _EXP["links"]:
        return None, "explainer: link count"
    if any(not isinstance(link, dict) or type(link.get("from")) is not int or type(link.get("to")) is not int
           or not 1 <= link["from"] <= len(beats) or not 1 <= link["to"] <= len(beats)
           or link["from"] == link["to"] for link in links):
        return None, "explainer: link endpoint out of range"
    if any(not _clean(link.get("label"), _EXP["link_label"], True)
           or link.get("status", "observed") not in ("observed", "proposed") for link in links):
        return None, "explainer: link label or status invalid"
    connected = {1}
    for _ in beats:
        connected |= {link["to"] for link in links if link["from"] in connected}
        connected |= {link["from"] for link in links if link["to"] in connected}
    if connected != set(range(1, len(beats) + 1)):
        return None, "explainer: disconnected beats"
    return {"mode": "explainer", "title": title, "kind": plan["kind"],
            "visual_style": explainer_visual_style(beats, links),
            **context, "structure": [value.strip() for value in structure],
            "beats": [{"label": beat["label"].strip(), "detail": beat["detail"].strip(),
                       "symbol": beat.get("symbol") if beat.get("symbol") in _EXP["symbols"] else "process",
                       "cue": _clean(beat.get("cue"), _EXP["cue"]) or ""}
                      for beat in beats],
            "links": [{"from": link["from"], "to": link["to"], "label": link["label"].strip(),
                       **({"status": link["status"]} if "status" in link else {})}
                      for link in links]}, None


# Each scene type owns its output schema, prompt guidance, and validator. A new kind of
# visual is added here (plus a renderer in live_view.js), not by branching elsewhere.
SCENES = {
    "explainer": {"schema": EXPLAINER_SCHEMA, "guidance": EXPLAINER_GUIDANCE, "validate": _explainer_plan},
    "recommendation": {"schema": RECOMMENDATION_SCHEMA, "guidance": RECOMMENDATION_GUIDANCE,
                       "validate": _recommendation_plan},
    "brief": {"schema": BRIEF_SCHEMA, "guidance": BRIEF_GUIDANCE, "validate": _brief_plan},
}


def presentation_request(scenes=tuple(SCENES)):
    """Return the output schema and guidance covering only the scenes this answer may use."""
    options = [SCENES[name]["schema"] for name in scenes]
    schema = _object({"spoken": {"type": "string"},
                      "presentation": options[0] if len(options) == 1 else {"anyOf": options}})
    return schema, COMMON_GUIDANCE + "".join(SCENES[name]["guidance"] for name in scenes)


PRESENTATION_SCHEMA, PRESENTATION_GUIDANCE = presentation_request()


def log_plan(source, requested, shown, reason=None):
    """Write one content-free line per plan so fallback rates and reasons can be counted."""
    print("presentation_plan " + json.dumps({
        "source": source, "requested": requested if requested in SCENES else None,
        "shown": shown.get("mode"), "style": shown.get("visual_style"), "reason": reason}),
        file=sys.stderr, flush=True)


def explainer_visual_style(beats, links):
    """Choose a visual grammar from supported graph shape, never from model drawing code."""
    if any(link["from"] >= link["to"] for link in links):
        return "living_graph"
    edges = {(link["from"], link["to"]) for link in links}
    ranks = [0] * len(beats)
    for index in range(len(beats)):
        for source, target in edges:
            if source == index + 1:
                ranks[target - 1] = max(ranks[target - 1], ranks[index] + 1)
    if max(ranks.count(rank) for rank in ranks) <= 3:
        return "visual_scene"
    return "living_graph"


def presentation_result(result, source=None):
    """Validate a model answer, falling back to a Brief title when its visual is weak.

    Pass source to log the outcome; feedback re-validation omits it to keep counts clean.
    """
    if not isinstance(result, dict) or not isinstance(result.get("spoken"), str):
        raise ValueError("Invalid spoken answer")
    spoken = result["spoken"].strip()[:PRESENTATION_LIMITS["spoken"]]
    if not spoken:
        raise ValueError("Empty spoken answer")
    presentation, reason = brief_presentation(spoken), "presentation missing"
    plan = result.get("presentation")
    requested = plan.get("mode") if isinstance(plan, dict) else None
    if isinstance(plan, dict):
        title = _clean(plan.get("title"), _TITLE, True)
        if title:
            presentation["title"] = title
        if requested not in SCENES:
            reason = "unknown mode"
        elif not title:
            reason = "title missing or too long"
        else:
            shown, reason = SCENES[requested]["validate"](plan, title)
            presentation = shown or presentation
    if source:
        log_plan(source, requested, presentation, reason)
    return spoken, presentation
