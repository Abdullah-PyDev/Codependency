"""Fetch repository details and Python source files from GitHub."""
import io
import zipfile
import os
from urllib.parse import quote, urlparse

import httpx
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.github.com/repos"
DEFAULT_TIMEOUT = 30.0
MAX_ZIP_BYTES = 50 * 1024 * 1024  # 50 MB
MAX_PYTHON_FILES = 5000


def get_headers(accept="application/vnd.github+json"):
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("GitHub token not found in .env")
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": accept
    }
    return headers


def parse_github_url(repo_url):
    parsed = urlparse(repo_url)
    if parsed.hostname != "github.com":
        raise ValueError("Not a GitHub repository URL")

    parts = parsed.path.strip("/").split("/")
    if len(parts) != 2:
        raise ValueError("Invalid GitHub repository URL")

    owner, repo_name = parts
    return owner, repo_name.removesuffix(".git")


def get_repo_info(repo_url):
    owner, repo_name = parse_github_url(repo_url)
    response = httpx.get(f"{API_URL}/{owner}/{repo_name}", headers=get_headers())
    response.raise_for_status()
    return response.json()


def get_repo_files(repo):
    url = f"{API_URL}/{repo['full_name']}/git/trees/{quote(repo['default_branch'], safe='')}"
    response = httpx.get(url, headers=get_headers(), params={"recursive": 1})
    response.raise_for_status()

    data = response.json()
    if data["truncated"]:
        raise ValueError("Repository too large: file list is incomplete")

    return [item["path"] for item in data["tree"] if item["type"] == "blob"]


def get_python_files(files):
    return [file for file in files if file.lower().endswith(".py")]


def get_file_content(repo, path):
    url = f"{API_URL}/{repo['full_name']}/contents/{quote(path)}"
    response = httpx.get(
        url,
        headers=get_headers("application/vnd.github.raw+json"),
        params={"ref": repo["default_branch"]},
    )
    response.raise_for_status()
    return response.text

def get_source_files(
    repo,
    max_zip_bytes=MAX_ZIP_BYTES,
    max_python_files=MAX_PYTHON_FILES,
):
    url = f"{API_URL}/{repo['full_name']}/zipball/{quote(repo['default_branch'], safe='')}"

    response = httpx.get(
        url,
        headers=get_headers(),
        follow_redirects=True,
        timeout=DEFAULT_TIMEOUT,
    )
    response.raise_for_status()

    if len(response.content) > max_zip_bytes:
        raise ValueError(f"Repository ZIP exceeds {max_zip_bytes} bytes limit")

    source_files = []
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        for name in archive.namelist():
            if name.lower().endswith(".py"):
                if len(source_files) >= max_python_files:
                    raise ValueError(f"Repository exceeds {max_python_files} Python files limit")
                code = archive.read(name).decode("utf-8-sig", errors="replace")
                if code.strip():
                    path = name.split("/", 1)[1]
                    source_files.append({"path": path, "content": code})

    return source_files

def main():
    repo = get_repo_info("https://github.com/Textualize/rich")
    source_files = get_source_files(repo)

    print("Python files with code:", len(source_files))
    for file in source_files:
        print(file["path"], len(file["content"]), "characters")

if __name__ == "__main__":
    main()