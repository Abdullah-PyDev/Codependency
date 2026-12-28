import pytest

from github_client import get_headers, get_python_files, parse_github_url


def test_parse_github_url_standard():
    assert parse_github_url("https://github.com/Textualize/rich") == ("Textualize", "rich")


def test_parse_github_url_strips_git_suffix():
    assert parse_github_url("https://github.com/owner/repo.git") == ("owner", "repo")


@pytest.mark.parametrize(
    "bad_url",
    [
        "https://gitlab.com/owner/repo",
        "https://github.com/only-owner",
        "https://github.com/owner/repo/extra",
        "not-a-url",
    ],
)
def test_parse_github_url_rejects_invalid(bad_url):
    with pytest.raises(ValueError):
        parse_github_url(bad_url)


def test_get_python_files_filters_case_insensitively():
    files = ["src/app.py", "README.md", "scripts/RUN.PY", "data/info.json"]
    assert get_python_files(files) == ["src/app.py", "scripts/RUN.PY"]


def test_get_headers_raises_without_token(monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    with pytest.raises(ValueError, match="GitHub token not found"):
        get_headers()


def test_get_headers_uses_bearer_token(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "fake-token")
    headers = get_headers()
    assert headers["Authorization"] == "Bearer fake-token"
    assert headers["Accept"] == "application/vnd.github+json"
