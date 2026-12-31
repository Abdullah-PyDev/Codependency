# Fix Nested Function Call Extraction

## Problem Statement

When a Python function, async function, or class contains nested definitions (such as inner functions, inner async functions, or class methods), `parser.get_calls()` attributed calls made inside those nested scopes to the enclosing parent definition.

## Previous Behavior

```python
def main():
    helper()

    def inner():
        database_query()
```

`extract_definitions()` reported:
- `main["calls"] == ["database_query", "helper"]`
- `inner["calls"] == ["database_query"]`

Similarly, a `ClassDef` inherited all calls made inside its methods.

## Expected Behavior

- `main["calls"] == ["helper"]`
- `inner["calls"] == ["database_query"]`
- `ClassDef["calls"] == []` (unless calls occur directly in the class body, e.g., metaclass/base/class-level expressions)

## Root Cause

`get_calls(node)` used `ast.walk(node)`, which recursively yields every descendant AST node without respecting scope boundaries. Any `ast.Call` inside a nested `FunctionDef`, `AsyncFunctionDef`, or `ClassDef` was therefore collected for the outer node.

## Implementation Details

- Replaced `ast.walk(node)` in `parser.get_calls(node)` with an explicit depth-first stack initialized from `ast.iter_child_nodes(node)`.
- Defined `_SCOPE_BOUNDARY_NODES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)`.
- When traversal encounters a node in `_SCOPE_BOUNDARY_NODES`, it skips descending into that node's children so nested scopes are not traversed.
- Added module, `get_calls`, and `extract_definitions` docstrings and type annotations.

## Files Changed

- `parser.py`: Scoped AST traversal in `get_calls()` and added docstrings/type hints.
- `tests/test_parser.py`: Added tests for nested sync functions, nested async functions, and class methods.
- `docs/contributions/fix-nested-function-call-extraction.md`: Contribution documentation.

## Tests Added

- `test_nested_function_calls_do_not_leak_to_parent`
- `test_nested_async_function_calls_do_not_leak_to_parent`
- `test_class_does_not_inherit_method_calls`

## Commands Executed & Actual Results

```text
py -m pytest -q
18 passed, 1 warning in 1.01s
```

## Limitations

- Decorator expressions on nested functions are attached to the nested `FunctionDef.decorator_list`, so calls inside decorators on nested functions are not currently attributed to the enclosing scope.
- Nested functions with the same name as another function in the same file are still flat-listed by `extract_definitions()` without qualified names (to be addressed in a separate symbol-qualification task).
