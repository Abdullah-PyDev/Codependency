# Feature: Core Analysis API & Project Documentation

## Problem Statement

Codependency needed a clean public Python API (`api.py`) and core architecture/progress documentation (`docs/architecture.md`, `PROJECT_PROGRESS.md`) so external callers can analyze repositories and query dependency graphs.

## Implementation Details

- Created `api.py` with `analyze_source_files`, `analyze_repository`, `get_function_dependencies`, `get_function_callers`, `find_circular_dependencies`, and `analyze_change_impact`.
- Created `docs/architecture.md` with a Mermaid pipeline diagram and module overview.
- Created `PROJECT_PROGRESS.md` tracking all open PRs.

## Files Changed

- `api.py`: Public Core Analysis API.
- `tests/test_api.py`: Unit tests for `api.py`.
- `docs/architecture.md`: Architecture overview.
- `PROJECT_PROGRESS.md`: Project progress tracker.
- `docs/contributions/feat-core-analysis-api.md`: Contribution documentation.

## Commands Executed & Actual Results

```text
py -m pytest -q
16 passed, 1 warning
```
