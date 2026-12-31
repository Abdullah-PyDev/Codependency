# Development Guide

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt -r requirements-dev.txt
```

## Workflow

1. Create a dedicated branch from `master` (`feat/...`, `fix/...`, `docs/...`).
2. Write unit tests before or alongside implementation.
3. Run `py -m pytest -q` (or `pytest -q`).
4. Document changes in `docs/contributions/<branch-name>.md`.
5. Open a Pull Request targeting `master`.
