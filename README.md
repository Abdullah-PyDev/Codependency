# Codependency

A Python codebase intelligence and dependency analysis engine. Codependency fetches Python repositories, parses AST definitions and imports, resolves cross-file calls, builds a NetworkX dependency graph, and answers structural questions about your code.

## What It Does

- **GitHub Source Retrieval (`github_client.py`):** Parses GitHub URLs, fetches repository metadata, and downloads Python files from a single in-memory ZIP with size, file-count, and timeout limits.
- **AST Symbol & Call Extraction (`parser.py`):** Extracts functions, async functions, and classes with line numbers and scoped direct calls (without leaking nested function/class calls).
- **Import Analysis (`imports.py`):** Extracts `import`, `from ... import ...`, aliases, relative imports, and internal vs. external classification.
- **Cross-File Resolution (`resolver.py`):** Resolves same-file, cross-file, aliased, module-qualified, and relative calls without guessing on ambiguous targets.
- **Dependency Graph (`graph.py`):** Builds a `networkx.DiGraph` with module, function, and class nodes plus `calls`, `imports`, `defines`, and `inherits` edges.
- **Code Intelligence (`analyzer.py`):** Detects recursive calls, circular dependencies, reverse dependencies, entry points, unused functions, and change impact.
- **Core API (`api.py`):** Provides `analyze_repository()`, `analyze_source_files()`, `get_function_dependencies()`, `get_function_callers()`, `find_circular_dependencies()`, and `analyze_change_impact()`.

## Quick Start

```bash
git clone https://github.com/Abdullah-PyDev/Codependency.git
cd Codependency
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
```

Set `GITHUB_TOKEN` in `.env` for GitHub API access:

```env
GITHUB_TOKEN=your_token_here
```

## Example Usage

```python
from api import analyze_source_files, get_function_dependencies, analyze_change_impact

files = [
    {"path": "main.py", "content": "from services.user import get_user\n\ndef run():\n    return get_user()\n"},
    {"path": "services/user.py", "content": "def get_user():\n    return 'Abdullah'\n"},
]

result = analyze_source_files(files)
graph = result["graph"]
print(get_function_dependencies(graph, "run"))
print(analyze_change_impact(graph, "services/user.py"))
```

## Running Tests

```bash
py -m pytest -q
```

## Real-World Benchmark (`Textualize/rich`)

Running Codependency's core engine against `https://github.com/Textualize/rich`:

```text
Repository: Textualize/rich
Definitions: 2096
Imports: 1735
Syntax errors: 0
Graph nodes: 2508
Graph edges: 4998
Recursive calls: 7
Unused functions: 0
Circular dependencies: 8
Impact of rich/console.py: 132 symbols, 472 impacted nodes
```

## Documentation

- [Architecture](docs/architecture.md)
- [Development Guide](docs/development.md)
- [Testing Guide](docs/testing.md)
- [Roadmap](docs/roadmap.md)
- [Project Progress](PROJECT_PROGRESS.md)
