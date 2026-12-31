# Feature: Enriched Dependency Graph Engine

## Problem Statement

`graph.py` previously only built basic same-file call graphs without module nodes, import edges, inheritance edges, or relationship/confidence metadata.

## Implementation Details

- Added `module_node_id(file_path)` and `build_dependency_graph(definitions, imports=None, inheritances=None)` to `graph.py`.
- Preserved `build_call_graph(definitions)` and `node_id(definition)` for full backward compatibility.
- Added `relationship`, `status`, and `confidence` metadata to graph edges.

## Files Changed

- `graph.py`: Enriched dependency graph builder.
- `tests/test_graph.py`: Added tests for module nodes, import edges, and inheritance edges.
- `docs/contributions/feat-dependency-graph-engine.md`: Contribution documentation.

## Commands Executed & Actual Results

```text
py -m pytest -q
16 passed, 1 warning
```
