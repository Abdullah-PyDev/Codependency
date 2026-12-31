# Codependency Architecture

```mermaid
flowchart LR
    A[GitHub Repository] --> B[github_client.py]
    B --> C[parser.py & imports.py]
    C --> D[resolver.py]
    D --> E[graph.py]
    E --> F[analyzer.py & api.py]
```

## Modules

- `github_client.py`: GitHub URL parsing, metadata fetching, and ZIP source retrieval.
- `parser.py`: AST-based extraction of functions, async functions, classes, and direct calls.
- `imports.py`: Extraction and classification of `import`, `from ... import ...`, aliases, and relative imports.
- `resolver.py`: Cross-file, aliased, module-qualified, and relative call resolution.
- `graph.py`: NetworkX directed graph construction for modules, symbols, calls, imports, and inheritance.
- `analyzer.py`: Cycle detection, recursion detection, entry points, unused functions, and impact analysis.
- `api.py`: Public Python interface for analyzing repositories and querying dependency graphs.
