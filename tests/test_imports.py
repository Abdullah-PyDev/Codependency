import pytest

from imports import extract_imports, resolve_relative_module


def test_extract_standard_and_aliased_imports():
    code = """
import os
import numpy as np
from services.user import get_user
from services.auth import verify_token as verify
"""
    result = extract_imports(code, "app/main.py", internal_modules={"services"})

    assert len(result) == 4
    assert result[0]["kind"] == "import"
    assert result[0]["module"] == "os"
    assert result[0]["alias"] is None
    assert result[0]["dependency_type"] == "external"

    assert result[1]["module"] == "numpy"
    assert result[1]["alias"] == "np"
    assert result[1]["dependency_type"] == "external"

    assert result[2]["kind"] == "from_import"
    assert result[2]["module"] == "services.user"
    assert result[2]["name"] == "get_user"
    assert result[2]["dependency_type"] == "internal"

    assert result[3]["name"] == "verify_token"
    assert result[3]["alias"] == "verify"
    assert result[3]["dependency_type"] == "internal"


def test_extract_relative_imports():
    code = """
from . import helpers
from ..core.db import connect
"""
    result = extract_imports(code, "pkg/sub/worker.py")

    assert result[0]["is_relative"] is True
    assert result[0]["level"] == 1
    assert result[0]["module"] == ""
    assert result[0]["name"] == "helpers"
    assert result[0]["dependency_type"] == "internal"

    assert result[1]["is_relative"] is True
    assert result[1]["level"] == 2
    assert result[1]["module"] == "core.db"
    assert result[1]["name"] == "connect"


def test_resolve_relative_module():
    assert resolve_relative_module("pkg/sub/worker.py", "helpers", 1) == "pkg.sub.helpers"
    assert resolve_relative_module("pkg/sub/worker.py", "core.db", 2) == "pkg.core.db"
    assert resolve_relative_module("pkg/worker.py", "other", 3) is None


def test_extract_imports_syntax_error():
    with pytest.raises(SyntaxError):
        extract_imports("from broken import (", "broken.py")
