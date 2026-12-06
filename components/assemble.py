"""Inline component modules into a self-contained HTML scene.

The video exporter still receives one HTML file. A scene names the modules it
needs with a single marker:

    <!--EXPLAIN_COMPONENTS shared math-->

This replaces that marker with a classic script. Node tests import the same
files as ES modules. Each module keeps its own scope, so domain names do not
collide, and its imports are wired to the module it actually depends on.

Adding a domain is a registry entry plus a module. List the new module in the
marker (its shared imports are pulled in automatically).
"""

import json
import re
import sys
from pathlib import Path

MARKER = re.compile(r"<!--EXPLAIN_COMPONENTS\s+([a-zA-Z0-9_,\s-]+)-->")
IMPORT_RE = re.compile(
    r"""^import\s*\{([^}]+)\}\s*from\s*['"]([^'"]+)['"]\s*;?\s*$""",
    re.M,
)
EXPORT_DECL = re.compile(
    r"^export\s+(?:async\s+)?(?:function|const|class|let|var)\s+(\w+)",
)
EXPORT_LIST = re.compile(r"^export\s*\{([^}]*)\}\s*;?\s*$")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def load_registry(repo):
    return json.loads((Path(repo) / "components" / "registry.json").read_text(encoding="utf-8"))


def resolve_module(module_path, spec, registry, repo):
    resolved = (Path(repo) / module_path).parent.joinpath(spec).resolve()
    for name, meta in registry["modules"].items():
        if (Path(repo) / meta["path"]).resolve() == resolved:
            return name
    raise ValueError(f"{module_path} imports unregistered module {spec}")


def module_source(name, registry, repo):
    meta = registry["modules"][name]
    return meta, (Path(repo) / meta["path"]).read_text(encoding="utf-8")


def imported_names(source, module_path, registry, repo):
    deps = []
    for match in IMPORT_RE.finditer(source):
        deps.append(resolve_module(module_path, match.group(2), registry, repo))
    return deps


def order_modules(requested, registry, repo):
    ordered = []
    visiting = set()
    visited = set()

    def visit(name):
        if name in visited:
            return
        if name in visiting:
            raise ValueError(f"Cycle in component imports at {name}")
        if name not in registry["modules"]:
            raise ValueError(f"Unknown component module: {name}")
        if not IDENT.fullmatch(name):
            raise ValueError(f"Module name is not an identifier: {name}")
        visiting.add(name)
        meta, source = module_source(name, registry, repo)
        for dep in imported_names(source, meta["path"], registry, repo):
            visit(dep)
        visiting.remove(name)
        visited.add(name)
        ordered.append(name)

    for name in requested:
        visit(name)
    return ordered


def split_exports(source):
    names = []
    kept = []
    for line in source.splitlines(keepends=True):
        stripped = line.strip()
        listed = EXPORT_LIST.match(stripped)
        if listed:
            for part in listed.group(1).split(","):
                part = part.strip()
                if not part:
                    continue
                names.append(part.split(" as ")[-1].strip())
            continue
        declared = EXPORT_DECL.match(stripped)
        if declared:
            names.append(declared.group(1))
            line = re.sub(r"^(\s*)export\s+", r"\1", line, count=1)
        kept.append(line)
    ordered = []
    seen = set()
    for name in names:
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return "".join(kept), ordered


def rewrite_imports(source, module_path, registry, repo):
    bindings = []

    def replace(match):
        parts = []
        for bit in match.group(1).split(","):
            bit = bit.strip()
            if not bit:
                continue
            if " as " in bit:
                original, local = [piece.strip() for piece in bit.split(" as ")]
                parts.append(f"{original}: {local}")
            else:
                parts.append(bit)
        target = resolve_module(module_path, match.group(2), registry, repo)
        bindings.append(f"const {{ {', '.join(parts)} }} = __mod_{target};")
        return ""

    return IMPORT_RE.sub(replace, source), bindings


def wrap_module(name, registry, repo):
    meta, source = module_source(name, registry, repo)
    source, bindings = rewrite_imports(source, meta["path"], registry, repo)
    body, exports = split_exports(source)
    if not exports:
        raise ValueError(f"{meta['path']} has no exports")
    if not IDENT.fullmatch(meta["global"]):
        raise ValueError(f"Global name is not an identifier: {meta['global']}")
    joined = ", ".join(exports)
    imported = "\n".join(bindings)
    return (
        f"const __mod_{name} = (() => {{\n"
        f'"use strict";\n'
        f"{imported}\n"
        f"{body}\n"
        f"return {{ {joined} }};\n"
        f"}})();\n"
    )


def inline_components(html, repo):
    """Replace the components marker. HTML without one is returned unchanged."""
    repo = Path(repo)
    matches = list(MARKER.finditer(html))
    if not matches:
        return html
    if len(matches) != 1:
        raise ValueError("A scene must contain exactly one <!--EXPLAIN_COMPONENTS ...--> marker.")
    requested = [part for part in re.split(r"[\s,]+", matches[0].group(1).strip()) if part]
    if not requested:
        raise ValueError("EXPLAIN_COMPONENTS needs at least one module name.")
    registry = load_registry(repo)
    names = order_modules(requested, registry, repo)
    chunks = [wrap_module(name, registry, repo) for name in names]
    bindings = "\n".join(
        f"const {registry['modules'][name]['global']} = __mod_{name};" for name in names
    )
    script = "<script>\n" + "\n".join(chunks) + "\n" + bindings + "\n</script>"
    start, end = matches[0].span()
    return html[:start] + script + html[end:]


def main(argv):
    if len(argv) not in (2, 4) or (len(argv) == 4 and argv[2] != "-o"):
        raise SystemExit("usage: python3 components/assemble.py scene.html [-o out.html]")
    repo = Path(__file__).resolve().parents[1]
    html = inline_components(Path(argv[1]).read_text(encoding="utf-8"), repo)
    if len(argv) == 4:
        Path(argv[3]).write_text(html, encoding="utf-8")
    else:
        sys.stdout.write(html)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
