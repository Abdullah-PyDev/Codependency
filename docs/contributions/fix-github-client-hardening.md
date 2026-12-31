# Fix: Harden GitHub Client Resource Limits and Timeouts

## Problem Statement

`get_source_files()` in `github_client.py` downloaded repository ZIPs without size limits, file-count limits, or request timeouts, creating memory exhaustion and hang risks on large or untrusted repositories.

## Implementation Details

- Added `DEFAULT_TIMEOUT = 30.0`, `MAX_ZIP_BYTES = 50 * 1024 * 1024`, and `MAX_PYTHON_FILES = 5000` to `github_client.py`.
- Updated `get_source_files()` to enforce `max_zip_bytes` and `max_python_files` and pass `timeout=DEFAULT_TIMEOUT`.
- Added unit test `test_get_source_files_rejects_oversized_zip` in `tests/test_github_client.py`.

## Commands Executed & Actual Results

```text
py -m pytest -q
32 passed, 1 warning
```
