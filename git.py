
import httpx
import os
from dotenv import load_dotenv
from urllib.parse import urlparse

load_dotenv()

def get_headers():
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers
def parse_github_url(repo_url):

    parsed = urlparse(repo_url)

    if parsed.hostname != "github.com":
        raise ValueError("Not a GitHub repository URL")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2:
        raise ValueError("Invalid GitHub repository URL")

    owner = parts[0]
    repo_name = parts[1].removesuffix(".git")

    return owner, repo_name


def get_repo_info(repo_url):

    owner, repo_name = parse_github_url(repo_url)

    url = f"https://api.github.com/repos/{owner}/{repo_name}"

    response = httpx.get(url, headers=get_headers())
    response.raise_for_status()

    return response.json()


def get_repo_files(repo):

    owner = repo["owner"]["login"]
    name = repo["name"]
    branch = repo["default_branch"]

    url = f"https://api.github.com/repos/{owner}/{name}/git/trees/{branch}?recursive=1"

    response = httpx.get(url, headers=get_headers())
    response.raise_for_status()

    data = response.json()

    files = []

    for item in data["tree"]:

        if item["type"] == "blob":
            files.append(item["path"])

    return files

def get_python_files(files):
    return [file for file in files if file.lower().endswith(".py")]

repo_url = "https://github.com/nawalali26/ThreatLens.git"

repo = get_repo_info(repo_url)

print("Repository:", repo["name"])
print("Owner:", repo["owner"]["login"])
print("Default Branch:", repo["default_branch"])

files = get_repo_files(repo)

print("Total Files:", len(files))
py_files = get_python_files(files)
for file in py_files:
    print(file)
