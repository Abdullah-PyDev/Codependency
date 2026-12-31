# Feature: Integrate Full Cross-File Pipeline in Core API

## Problem Statement

`api.py` previously used `build_call_graph()` only, so cross-file imports and calls were not resolved when calling `analyze_source_files()` or `analyze_repository()`.

## Implementation Details

- Updated `analyze_source_files()` in `api.py` to extract imports (`extract_imports`), build the enriched graph (`build_dependency_graph`), and resolve cross-file calls (`resolve_call`).
- Added `test_analyze_source_files_resolves_cross_file_calls` in `tests/test_api.py`.

## Commands Executed & Actual Results

```text
py -m pytest -q
33 passed, 1 warning
```
