# Testing Guide

## Running Tests

```bash
py -m pytest -q
```

## Test Coverage

- `tests/test_github_client.py`: URL parsing, header auth, Python file filtering, ZIP size limits.
- `tests/test_parser.py`: Functions, async functions, classes, nested scopes, syntax errors.
- `tests/test_imports.py`: Standard, aliased, relative, and internal/external imports.
- `tests/test_resolver.py`: Cross-file, aliased, module-qualified, relative, and ambiguous calls.
- `tests/test_graph.py`: Call graphs, module nodes, import edges, inheritance edges.
- `tests/test_analyzer.py`: Recursion, cycles, reverse dependencies, entry points, unused functions, impact analysis.
- `tests/test_api.py`: End-to-end `analyze_source_files()`, callers, dependencies, and change impact.
