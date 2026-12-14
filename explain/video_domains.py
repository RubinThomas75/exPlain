"""Validate a narrated-video storyboard for its domain, and ground math claims.

The exporter only requires narration. This module is the earlier gate: it checks
the domain registry, the storyboard fields each pipeline asks for, and — for
math — the SymPy identity behind every plotted derivative. Run it before drawing.

    python3 -m explain.video_domains examples/derivative-x2/storyboard.json
"""

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HEX = re.compile(r"#[0-9a-fA-F]{6}")


def registry():
    return json.loads((REPO / "components" / "registry.json").read_text(encoding="utf-8"))


def component_ids(reg, domain):
    names = set()
    for module_name in reg["domains"][domain]["modules"]:
        names.update(reg["modules"][module_name]["components"])
    return names


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _narration_errors(plan):
    beats = plan.get("beats")
    if not isinstance(beats, list) or not beats:
        return ["Add at least one beat with narration."]
    errors = []
    for index, beat in enumerate(beats, start=1):
        if not isinstance(beat, dict) or not _text(beat.get("narration")):
            errors.append(f"Beat {index} needs narration.")
    return errors


def _beat_components(plan, known):
    errors = []
    for index, beat in enumerate(plan["beats"], start=1):
        if not _text(beat.get("takeaway")):
            errors.append(f"Beat {index} needs a takeaway.")
        components = beat.get("components")
        if beat.get("approach") == "anatomy" and components == []:
            continue
        if not isinstance(components, list) or not components:
            errors.append(f"Beat {index} needs a components list from the domain library.")
            continue
        unknown = [name for name in components if name not in known]
        if unknown:
            errors.append(f"Beat {index} uses unknown components: {', '.join(unknown)}.")
    return errors


def _color_errors(plan):
    colors = plan.get("color_bind")
    if not isinstance(colors, dict) or not colors:
        return ["A math storyboard needs color_bind."]
    errors = []
    for name, value in colors.items():
        if not _text(name) or not isinstance(value, str) or not HEX.fullmatch(value):
            errors.append(f"color_bind.{name} must be a #rrggbb color.")
    return errors


def _record_errors(plan, key, fields):
    items = plan.get(key)
    if not isinstance(items, list) or not items:
        return [f"Add at least one {key} entry."]
    errors = []
    for item in items:
        if not isinstance(item, dict):
            errors.append(f"{key} entries must be objects.")
            continue
        for field in fields:
            if not _text(item.get(field)):
                errors.append(f"Each {key} entry needs {field}.")
    return errors


def _check_series(checks):
    """Partial sums of a term, checked with SymPy. Empty if they hold."""
    try:
        import sympy as sp
    except ImportError:
        return ["SymPy is required to ground a math storyboard (pip install sympy)."]
    index = str(checks.get("index", "k"))
    if not re.fullmatch(r"[a-z]", index):
        return ["checks.index must be a single letter."]
    symbol = sp.symbols(index)
    try:
        term = sp.sympify(checks["term"], locals={index: symbol})
    except (TypeError, KeyError, sp.SympifyError) as error:
        return [f"checks.term must be a SymPy expression ({error})."]
    partials = checks.get("partial_sums")
    if not isinstance(partials, list) or len(partials) < 2:
        return ["A series check needs at least two partial_sums."]
    errors = []
    for n, claimed in enumerate(partials, start=1):
        try:
            expect = sp.sympify(claimed)
        except sp.SympifyError as error:
            errors.append(f"partial_sums entry {n} is not valid SymPy ({error}).")
            continue
        got = sp.simplify(sp.summation(term, (symbol, 1, n)))
        if sp.simplify(got - expect) != 0:
            errors.append(f"The sum of ({term}) from 1 to {n} is {got}, not {expect}.")
    return errors


def check_math_claims(plan):
    """SymPy checks for a derivative or a series. Empty if they hold."""
    checks = plan.get("checks")
    if not isinstance(checks, dict):
        return ["A math storyboard needs checks.expression and checks.derivative."]
    kind = checks.get("kind", "derivative")
    if kind == "series":
        return _check_series(checks)
    if kind != "derivative":
        return [f"Unknown checks.kind {kind}."]
    try:
        import sympy as sp
    except ImportError:
        return ["SymPy is required to ground a math storyboard (pip install sympy)."]
    symbol = str(checks.get("symbol", "x"))
    if not re.fullmatch(r"[a-z]", symbol):
        return ["checks.symbol must be a single letter."]
    errors = []
    x = sp.symbols(symbol)
    h = sp.symbols("h")
    try:
        expr = sp.sympify(checks["expression"])
        derivative = sp.sympify(checks["derivative"])
    except (TypeError, KeyError, sp.SympifyError) as error:
        return [f"checks.expression and checks.derivative must be SymPy expressions ({error})."]
    got = sp.simplify(sp.diff(expr, x))
    if sp.simplify(got - derivative) != 0:
        errors.append(f"d/d{symbol} ({expr}) is {got}, not {derivative}.")
    quotient = (expr.subs(x, x + h) - expr) / h
    simplified = sp.simplify(quotient)
    if "quotient" in checks:
        try:
            claimed = sp.sympify(checks["quotient"])
        except sp.SympifyError as error:
            errors.append(f"checks.quotient is not valid SymPy ({error}).")
        else:
            if sp.simplify(simplified - claimed) != 0:
                errors.append(f"The difference quotient simplifies to {simplified}, not {claimed}.")
    limit = sp.simplify(sp.limit(simplified, h, 0))
    if sp.simplify(limit - derivative) != 0:
        errors.append(f"The quotient's limit is {limit}, not {derivative}.")
    for sample in checks.get("samples", [0, 1, 2]):
        for step in (sp.Rational(1, 10), sp.Rational(1, 100)):
            value = sp.simplify(quotient.subs({x: sample, h: step}))
            if "quotient" in checks:
                expect = sp.sympify(checks["quotient"]).subs({x: sample, h: step})
                if sp.simplify(value - expect) != 0:
                    errors.append(f"Quotient at {symbol}={sample}, h={step} is {value}, not {expect}.")
                    break
    concrete = checks.get("concrete")
    if isinstance(concrete, dict) and "x" in concrete and "limit" in concrete:
        got_limit = sp.simplify(sp.limit(quotient.subs(x, concrete["x"]), h, 0))
        if sp.simplify(got_limit - sp.sympify(concrete["limit"])) != 0:
            errors.append(f"At {symbol}={concrete['x']} the limit is {got_limit}, not {concrete['limit']}.")
    return errors


def _latex_errors(plan):
    errors = []
    checks = plan.get("checks") if isinstance(plan.get("checks"), dict) else {}
    for index, beat in enumerate(plan["beats"], start=1):
        steps = beat.get("latex_steps")
        if steps is None:
            if "latex" in beat and not _text(beat.get("latex")):
                errors.append(f"Beat {index} has an empty latex field.")
            continue
        if not isinstance(steps, list) or not steps or any(not _text(step) for step in steps):
            errors.append(f"Beat {index} latex_steps must be non-empty strings.")
            continue
        last = steps[-1].replace(" ", "")
        if beat.get("role") == "concrete" and isinstance(checks.get("concrete"), dict):
            if last != str(checks["concrete"]["limit"]).replace(" ", ""):
                errors.append(f"Beat {index} should end on the concrete limit {checks['concrete']['limit']}.")
        if beat.get("role") == "derivative" and _text(checks.get("derivative")):
            claimed = checks["derivative"].replace(" ", "").replace("*", "")
            if last.replace("*", "") != claimed:
                errors.append(f"Beat {index} should end on the derivative {checks['derivative']}.")
        cues = beat.get("cues")
        if cues is not None:
            if not isinstance(cues, list) or any(not isinstance(cue, dict) or not _text(cue.get("id")) for cue in cues):
                errors.append(f"Beat {index} cues need an id.")
    return errors


def _shared_domain(plan, reg):
    errors = []
    if "palette" in plan and plan["palette"] not in reg["palettes"]:
        errors.append(f"Unknown palette {plan.get('palette')}.")
    if not isinstance(plan.get("seed"), int):
        errors.append("Set an integer seed so random-looking motion is determined.")
    concept = plan.get("concept")
    if not isinstance(concept, dict) or not _text(concept.get("claim")):
        errors.append("Add concept.claim.")
    return errors


def check_math(plan, reg):
    errors = _shared_domain(plan, reg)
    errors += _color_errors(plan)
    errors += _record_errors(plan, "prereqs", ("id", "text", "treatment"))
    for item in plan.get("prereqs") or []:
        if isinstance(item, dict) and item.get("treatment") not in ("taught", "assumed"):
            errors.append(f"Prereq {item.get('id')} must be taught or assumed.")
    errors += _record_errors(plan, "misconceptions", ("id", "counter"))
    errors += _beat_components(plan, component_ids(reg, "math"))
    errors += check_math_claims(plan)
    errors += _latex_errors(plan)
    return errors


def check_biology(plan, reg):
    errors = _shared_domain(plan, reg)
    if plan.get("style", "schematic") != "schematic":
        errors.append("This build draws biology in the schematic style.")
    license_note = plan.get("license")
    if not isinstance(license_note, dict) or not _text(license_note.get("message")):
        errors.append("Add license.message for artistic license and scale.")
    errors += _record_errors(plan, "sources", ("id", "claim"))
    errors += _record_errors(plan, "misconceptions", ("id", "counter"))
    source_ids = {item.get("id") for item in plan.get("sources") or [] if isinstance(item, dict)}
    principles = plan.get("principles")
    if not isinstance(principles, list) or not principles or any(not _text(item) for item in principles):
        errors.append("List the mechanism principles this video is responsible for.")
    objectives = plan.get("objectives")
    if not isinstance(objectives, list) or not 2 <= len(objectives) <= 4 or any(not _text(item) for item in objectives):
        errors.append("Give this video 2 to 4 objectives.")
    stoich = plan.get("stoichiometry")
    if stoich is not None and (
        not isinstance(stoich, dict) or any(not isinstance(stoich.get(key), int) or stoich.get(key) < 1
                                            for key in ("na_out", "k_in", "atp"))
    ):
        errors.append("stoichiometry needs positive integers na_out, k_in, and atp.")
    scale = plan.get("scale")
    if not isinstance(scale, dict) or not _positive(scale.get("cellMicrometers")) or not _positive(scale.get("cellWorldUnits")):
        errors.append("scale needs positive cellMicrometers and cellWorldUnits.")
    time_scale = plan.get("time_scale")
    if not isinstance(time_scale, dict) or time_scale.get("mode") not in ("slowed", "real-time"):
        errors.append("time_scale.mode must be slowed or real-time.")
    errors += _beat_components(plan, component_ids(reg, "biology"))
    for index, beat in enumerate(plan.get("beats") or [], start=1):
        if not isinstance(beat, dict):
            continue
        ids = beat.get("source_ids")
        if not isinstance(ids, list) or not ids:
            errors.append(f"Beat {index} needs source_ids.")
        elif any(source not in source_ids for source in ids):
            errors.append(f"Beat {index} cites a source that is not in sources.")
    return errors


def _positive(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def check_storyboard(plan):
    """Errors for one storyboard. A missing domain is the software pipeline."""
    if not isinstance(plan, dict):
        return ["The storyboard must be a JSON object."]
    reg = registry()
    errors = _narration_errors(plan)
    domain = plan.get("domain", "software")
    if domain not in reg["domains"]:
        return errors + [f"Unknown domain {domain}. Known domains: {', '.join(reg['domains'])}."]
    if errors:
        return errors
    if domain == "math":
        return errors + check_math(plan, reg)
    if domain == "biology":
        return errors + check_biology(plan, reg)
    if domain == "product":
        return errors + check_product(plan, reg)
    return errors + check_software(plan, reg)


def _check_optional_components(plan, reg, domain):
    errors = []
    if "palette" in plan and plan["palette"] not in reg["palettes"]:
        errors.append(f"Unknown palette {plan['palette']}.")
    known = component_ids(reg, domain)
    for index, beat in enumerate(plan["beats"], start=1):
        components = beat.get("components")
        if components is None or (beat.get("approach") == "anatomy" and components == []):
            continue
        if not isinstance(components, list) or not components or any(not _text(name) for name in components):
            errors.append(f"Beat {index} components must be library ids.")
            continue
        unknown = [name for name in components if name not in known]
        if unknown:
            errors.append(f"Beat {index} uses unknown components: {', '.join(unknown)}.")
    return errors


def check_software(plan, reg):
    """Software beats may name library components. A narration-only plan still passes."""
    return _check_optional_components(plan, reg, "software")


def check_product(plan, reg):
    """Product beats may name shared, software, or product components. A narration-only plan still passes."""
    errors = _check_optional_components(plan, reg, "product")
    if "color_bind" in plan:
        errors += _color_errors(plan)
    return errors


def main(argv):
    if len(argv) < 2:
        raise SystemExit("usage: python3 -m explain.video_domains storyboard.json [more.json ...]")
    failed = False
    for raw in argv[1:]:
        path = Path(raw)
        plan = json.loads(path.read_text(encoding="utf-8"))
        errors = check_storyboard(plan)
        if errors:
            failed = True
            print(f"{path}:")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"{path}: ok")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
