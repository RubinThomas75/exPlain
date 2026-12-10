"""Component catalog discovered from the registry and metadata files.

Agent prompts do not list components. list_components reads:

- components/registry.json (ids, modules, function names, domains)
- components/**/catalog.json (a module's metadata list)
- components/**/*.meta.json (one component)

Dropping a meta file next to a module, or adding an id to the registry,
is enough for the next list_components call to return it.
"""

import json
from pathlib import Path


def load_registry(repo):
    path = Path(repo) / "components" / "registry.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _domain_for_module(registry, module):
    domains = []
    for name, meta in registry.get("domains", {}).items():
        if module in meta.get("modules", []):
            domains.append(name)
    if module in domains:
        return module
    if module == "shared":
        return "shared"
    return domains[0] if domains else module


def _blank(entry, registry):
    """A registry component that has no metadata file yet."""
    function = entry["function"]
    return {
        "id": entry["id"],
        "name": entry["id"],
        "module": entry["module"],
        "domain": entry["domain"],
        "domains": entry["domains"],
        "global": entry["global"],
        "function": function,
        "description": (
            f"Declared in registry.json as {function}. "
            f"Add components/{entry['module']}/{entry['id']}.meta.json "
            "or an entry in catalog.json to describe it."
        ),
        "params": [],
        "example": f"{entry['global']}.{function}(...)",
        "registered": True,
        "metadata": False,
    }


def _normalize(raw, registry, source):
    if not isinstance(raw, dict) or not isinstance(raw.get("id"), str) or not raw["id"].strip():
        raise ValueError(f"{source} is missing a component id")
    module = raw.get("module")
    if not module:
        raise ValueError(f"{source} component {raw['id']} needs a module")
    if module in registry.get("modules", {}):
        global_name = registry["modules"][module]["global"]
        function = registry["modules"][module]["components"].get(raw["id"], raw.get("function", raw["id"]))
        registered = raw["id"] in registry["modules"][module]["components"]
        domains = [
            name for name, meta in registry.get("domains", {}).items()
            if module in meta.get("modules", [])
        ]
        domain = raw.get("domain") or _domain_for_module(registry, module)
    else:
        global_name = raw.get("global", module)
        function = raw.get("function", raw["id"])
        registered = False
        domains = list(raw.get("domains") or [])
        domain = raw.get("domain") or (domains[0] if domains else module)
    params = raw.get("params") or []
    if not isinstance(params, list):
        raise ValueError(f"{source} component {raw['id']} params must be a list")
    return {
        "id": raw["id"],
        "name": raw.get("name") or raw["id"],
        "module": module,
        "domain": domain,
        "domains": domains,
        "global": global_name,
        "function": function,
        "description": raw.get("description") or "",
        "params": params,
        "example": raw.get("example") or f"{global_name}.{function}(...)",
        "registered": registered,
        "metadata": True,
    }


def discover(repo):
    """Return catalog entries. Metadata overlays the registry; nothing is hardcoded."""
    repo = Path(repo)
    registry = load_registry(repo)
    by_key = {}
    for module, meta in registry.get("modules", {}).items():
        domain = _domain_for_module(registry, module)
        domains = [
            name for name, item in registry.get("domains", {}).items()
            if module in item.get("modules", [])
        ]
        for component_id, function in meta.get("components", {}).items():
            by_key[(module, component_id)] = _blank({
                "id": component_id,
                "module": module,
                "function": function,
                "domain": domain,
                "domains": domains,
                "global": meta["global"],
            }, registry)

    root = repo / "components"
    catalogs = sorted(root.glob("**/catalog.json")) if root.is_dir() else []
    metas = sorted(path for path in root.glob("**/*.meta.json")) if root.is_dir() else []
    for path in catalogs + metas:
        payload = _read_json(path)
        if path.name == "catalog.json":
            module = payload.get("module")
            items = payload.get("components", [])
            for item in items:
                if module and "module" not in item:
                    item = {**item, "module": module}
                entry = _normalize(item, registry, str(path.relative_to(repo)))
                by_key[(entry["module"], entry["id"])] = entry
        else:
            entry = _normalize(payload, registry, str(path.relative_to(repo)))
            by_key[(entry["module"], entry["id"])] = entry
    return sorted(by_key.values(), key=lambda item: (item["domain"], item["module"], item["id"]))


def list_components(repo, domain=None, query=None):
    """Filter the catalog. A domain includes that domain's modules and shared."""
    items = discover(repo)
    if domain:
        items = [
            item for item in items
            if item["domain"] == domain or domain in item["domains"] or (domain != "shared" and item["domain"] == "shared")
        ]
    if query:
        needle = query.lower()
        items = [
            item for item in items
            if needle in item["id"].lower()
            or needle in item["name"].lower()
            or needle in item["description"].lower()
            or needle in item["function"].lower()
        ]
    return items
