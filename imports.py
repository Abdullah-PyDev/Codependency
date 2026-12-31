"""Extract and classify Python import statements from source code."""

import ast
from pathlib import PurePosixPath


def resolve_relative_module(current_file: str, module: str, level: int) -> str | None:
    """Resolve a relative import to a dotted module path.

    Args:
        current_file: POSIX-style path of the file containing the import.
        module: Module name from ``ast.ImportFrom.module`` (may be empty).
        level: Number of leading dots (1 for ``.``, 2 for ``..``, etc.).

    Returns:
        The resolved dotted module path, or ``None`` if ``level`` escapes
        the repository root or ``level <= 0``.
    """
    if level <= 0:
        return module or None

    parts = PurePosixPath(current_file).parts
    # Drop filename to get package parts
    package_parts = list(parts[:-1])
    up = level - 1
    if up > len(package_parts):
        return None

    base_parts = package_parts[: len(package_parts) - up]
    if module:
        base_parts.extend(module.split("."))

    return ".".join(base_parts) if base_parts else None


def _classify_dependency(
    module: str,
    level: int,
    internal_modules: set[str] | None,
) -> str:
    """Classify an import as internal, external, or unknown."""
    if level > 0:
        return "internal"
    if internal_modules is None:
        return "unknown"
    top_level = module.split(".")[0] if module else ""
    if module in internal_modules or top_level in internal_modules:
        return "internal"
    return "external"


def extract_imports(
    code: str,
    path: str,
    internal_modules: set[str] | None = None,
) -> list[dict]:
    """Extract all import and from-import statements from Python source code.

    Args:
        code: Python source code to parse.
        path: File path associated with ``code``.
        internal_modules: Optional set of known internal module/package names
            used to classify imports as ``"internal"`` or ``"external"``.

    Returns:
        A list of dictionaries describing each imported name or module,
        including ``kind``, ``module``, ``name``, ``alias``, ``level``,
        ``is_relative``, ``file``, ``line``, and ``dependency_type``.
    """
    tree = ast.parse(code)
    imports: list[dict] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({
                    "kind": "import",
                    "module": alias.name,
                    "name": None,
                    "alias": alias.asname,
                    "level": 0,
                    "is_relative": False,
                    "file": path,
                    "line": node.lineno,
                    "dependency_type": _classify_dependency(
                        alias.name, 0, internal_modules
                    ),
                })
        elif isinstance(node, ast.ImportFrom):
            module_name = node.module or ""
            dep_type = _classify_dependency(
                module_name, node.level, internal_modules
            )
            for alias in node.names:
                imports.append({
                    "kind": "from_import",
                    "module": module_name,
                    "name": alias.name,
                    "alias": alias.asname,
                    "level": node.level,
                    "is_relative": node.level > 0,
                    "file": path,
                    "line": node.lineno,
                    "dependency_type": dep_type,
                })

    return imports
