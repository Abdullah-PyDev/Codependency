# Feature: Python Import Analysis

## Problem Statement

Codependency previously had no mechanism to extract or represent `import` and `from ... import ...` statements, aliases, relative imports, or internal vs. external dependencies.

## Implementation Details

Created `imports.py` with:
- `extract_imports(code, path, internal_modules=None)`: Parses Python AST `ast.Import` and `ast.ImportFrom` nodes into structured dictionaries containing `kind`, `module`, `name`, `alias`, `level`, `is_relative`, `file`, `line`, and `dependency_type`.
- `resolve_relative_module(current_file, module, level)`: Resolves relative import levels (`.` / `..`) against the current POSIX file path.

## Files Changed

- `imports.py`: Import extraction and relative module resolution.
- `tests/test_imports.py`: Unit tests for standard, aliased, relative, internal/external imports, and syntax errors.
- `docs/contributions/feat-import-analysis.md`: Contribution documentation.

## Commands Executed & Actual Results

```text
py -m pytest -q
19 passed, 1 warning
```
