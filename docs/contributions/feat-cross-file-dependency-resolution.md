# Feature: Cross-File Dependency Resolution

## Problem Statement

Calls in `parser.py` and `graph.py` were previously only resolved within the same file. Imported functions, aliased imports, module-qualified calls, and relative imports could not be linked across files.

## Implementation Details

Created `resolver.py` with:
- `module_path_from_file(file_path)`: Maps POSIX file paths to dotted Python module names.
- `resolve_call(...)`: Resolves calls across same-file definitions, `from ... import ...` (with or without aliases), module-qualified calls (`alias.func`), and relative imports, while returning `ambiguous` or `unresolved` instead of guessing when multiple targets match.

## Files Changed

- `resolver.py`: Cross-file call resolution engine.
- `tests/test_resolver.py`: Unit tests for cross-file, aliased, module-qualified, relative, and ambiguous calls.
- `docs/contributions/feat-cross-file-dependency-resolution.md`: Contribution documentation.

## Commands Executed & Actual Results

```text
py -m pytest -q
20 passed, 1 warning
```
