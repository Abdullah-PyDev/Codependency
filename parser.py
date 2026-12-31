"""Parse Python source files into function, class, and call definitions."""

import ast
from github_client import get_repo_info, get_source_files

_SCOPE_BOUNDARY_NODES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def get_calls(node: ast.AST) -> list[str]:
    """Return sorted call names made directly within ``node``'s scope.

    Traverses the AST of ``node`` without descending into nested function,
    async function, or class definitions so that calls inside nested scopes
    do not leak into the enclosing definition.
    """
    calls = set()
    stack = list(ast.iter_child_nodes(node))

    while stack:
        current = stack.pop()
        if isinstance(current, _SCOPE_BOUNDARY_NODES):
            continue
        if isinstance(current, ast.Call):
            calls.add(ast.unparse(current.func))
        stack.extend(ast.iter_child_nodes(current))

    return sorted(calls)


def extract_definitions(code: str, path: str) -> list[dict]:
    """Extract function and class definitions with their direct calls.

    Args:
        code: Python source code to parse.
        path: File path associated with ``code`` for metadata tracking.

    Returns:
        A list of definition dictionaries containing ``name``, ``type``,
        ``file``, ``line``, and ``calls``.
    """
    definitions = []

    for node in ast.walk(ast.parse(code)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            kind = "function"
        elif isinstance(node, ast.ClassDef):
            kind = "class"
        else:
            continue

        definitions.append({
            "name": node.name,
            "type": kind,
            "file": path,
            "line": node.lineno,
            "calls": get_calls(node),
        })

    return definitions


def main():
    repo = get_repo_info("https://github.com/Textualize/rich")
    total = 0

    for file in get_source_files(repo):
        try:
            definitions = extract_definitions(file["content"], file["path"])
        except SyntaxError:
            print("Skipped (syntax error):", file["path"])
            continue

        for d in definitions:
            print(f"{d['file']}:{d['line']} {d['type']} {d['name']}")
            print("    calls:", d["calls"])

        total += len(definitions)

    print("Total definitions:", total)


if __name__ == "__main__":
    main()
    