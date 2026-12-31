"""Resolve function and method calls across files and modules."""

from pathlib import PurePosixPath


def module_path_from_file(file_path: str) -> str:
    """Convert a POSIX file path to a dotted Python module path.

    Examples:
        ``"services/user.py"`` -> ``"services.user"``
        ``"pkg/__init__.py"`` -> ``"pkg"``
    """
    path = PurePosixPath(file_path)
    parts = list(path.parts)
    if parts and parts[-1] == "__init__.py":
        parts = parts[:-1]
    elif parts:
        parts[-1] = path.stem
    return ".".join(parts)


def _resolve_import_module(caller_file: str, imp: dict) -> str:
    """Return the effective dotted module path for an import record."""
    level = imp.get("level", 0)
    module = imp.get("module", "")
    if level <= 0:
        return module

    parts = list(PurePosixPath(caller_file).parts[:-1])
    up = level - 1
    if up > len(parts):
        return ""
    base = parts[: len(parts) - up]
    if module:
        base.extend(module.split("."))
    return ".".join(base)


def resolve_call(
    call_name: str,
    caller_file: str,
    file_imports: list[dict],
    definitions_by_file_and_name: dict[tuple[str, str], list[dict]],
    file_by_module: dict[str, str],
) -> dict:
    """Resolve a call expression to its target definition if unambiguous.

    Supports:
    - Same-file definitions
    - Direct and aliased ``from module import symbol`` calls
    - Module-qualified calls (``module.func`` or ``alias.func``)
    - Relative imports

    Returns a dictionary with ``target`` (definition dict or ``None``),
    ``status`` (``"resolved"``, ``"ambiguous"``, or ``"unresolved"``),
    and ``confidence`` (``1.0`` for confirmed, ``0.0`` otherwise).
    """
    # 1. Same-file lookup
    same_file_matches = definitions_by_file_and_name.get((caller_file, call_name), [])
    if len(same_file_matches) == 1:
        return {"target": same_file_matches[0], "status": "resolved", "confidence": 1.0}
    if len(same_file_matches) > 1:
        return {"target": None, "status": "ambiguous", "confidence": 0.0}

    # 2. Direct / aliased `from ... import ...` lookup
    for imp in file_imports:
        if imp.get("kind") == "from_import":
            bound_name = imp.get("alias") or imp.get("name")
            if bound_name == call_name:
                mod = _resolve_import_module(caller_file, imp)
                target_file = file_by_module.get(mod)
                if target_file:
                    matches = definitions_by_file_and_name.get(
                        (target_file, imp["name"]), []
                    )
                    if len(matches) == 1:
                        return {"target": matches[0], "status": "resolved", "confidence": 1.0}
                    if len(matches) > 1:
                        return {"target": None, "status": "ambiguous", "confidence": 0.0}

    # 3. Module-qualified lookup (e.g. `user.get_user` or `u.get_user`)
    if "." in call_name:
        prefix, attr = call_name.split(".", 1)
        for imp in file_imports:
            if imp.get("kind") == "import":
                bound_name = imp.get("alias") or imp.get("module")
                if bound_name == prefix:
                    target_file = file_by_module.get(imp["module"])
                    if target_file:
                        matches = definitions_by_file_and_name.get(
                            (target_file, attr), []
                        )
                        if len(matches) == 1:
                            return {"target": matches[0], "status": "resolved", "confidence": 1.0}
                        if len(matches) > 1:
                            return {"target": None, "status": "ambiguous", "confidence": 0.0}

    return {"target": None, "status": "unresolved", "confidence": 0.0}
