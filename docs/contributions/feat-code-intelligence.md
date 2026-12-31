# Feature: Advanced Code Intelligence

## Problem Statement

Codependency needed graph analysis algorithms to answer core developer questions: recursive calls, circular dependencies, reverse dependencies, entry points, unused functions, and change impact.

## Implementation Details

Created `analyzer.py` with:
- `find_recursive_calls(graph)`
- `find_circular_dependencies(graph)`
- `get_reverse_dependencies(graph, node)`
- `get_entry_points(graph)`
- `find_unused_functions(graph)`
- `analyze_impact(graph, node)`

## Files Changed

- `analyzer.py`: Graph analysis algorithms.
- `tests/test_analyzer.py`: Unit tests for all analysis functions.
- `docs/contributions/feat-code-intelligence.md`: Contribution documentation.

## Commands Executed & Actual Results

```text
py -m pytest -q
17 passed, 1 warning
```
