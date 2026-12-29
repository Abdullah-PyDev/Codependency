# Codependency: Graph RAG for Codebases

A tool that will answer plain-English questions about a codebase, using a graph of how its code is connected. Because your files are a bit too attached to each other.

> **Project status:** early development. It can fetch a GitHub repository's details and read its Python files and extract their functions, classes and calls. See [Roadmap](#roadmap) for what is left.

---

## Table of contents

- [Problem and solution](#problem-and-solution)
- [What it does](#what-it-does)
- [How it will work](#how-it-will-work)
- [Project structure](#project-structure)
- [Running the project](#running-the-project)
- [Design decisions](#design-decisions)
- [Known limitations](#known-limitations)
- [Roadmap](#roadmap)

---

## Problem and solution

**The problem.** Understanding an unfamiliar codebase is slow. Logic is spread across many files, and before changing a function, developers have to find everything that depends on it. Text search finds names, but doesn't show how the pieces connect.

**The solution.** Codependency will turn a repository into an interactive visual graph that shows developers how their code is connected. With it, you will be able to:

- **See the structure:** files, classes and functions, and the links between them.
- **Trace dependencies:** click a function to see what calls it and what it calls.
- **Check the impact:** highlight code that may be affected before you change something.
- **Ask questions:** get plain-English answers that cite files and line numbers.

---

## What it does

- **Reads a GitHub link,** with or without `.git` at the end.
- **Rejects links** that are not GitHub repository links.
- **Fetches repository details:** name, owner and default branch.
- **Lists the Python files** without cloning the repository.
- **Reads all Python files** from a single ZIP download, held in memory.
- **Extracts functions and classes,** with their file, line number and calls.

---

## How it will work

```mermaid
flowchart LR
    A[GitHub link] --> B[Fetch files]
    B --> C[Parse functions and classes]
    C --> D[(Code graph)]
    Q([Question]) --> E[Retrieve related code]
    D --> E
    E --> F[LLM answer with file and line]
```

Fetching and parsing are built so far.

---

## Project structure

```
Codependency/
├── github_client.py   GitHub link parsing, API calls, source file download
├── parser.py          extracts functions, classes and calls
├── README.md          this file
└── .gitignore         keeps .env, caches and the virtual environment out of Git
```

---

## Running the project

**Requirements:** Python 3.9 or newer.

```bash
git clone https://github.com/Abdullah-PyDev/Codependency.git
cd Codependency
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install httpx python-dotenv networkx
python parser.py
```

To try another repository, change the link in `main()` in `parser.py`.

**GitHub token (required):** used to authenticate API requests and allow a higher rate limit. Put it in a `.env` file and never commit it:

```
GITHUB_TOKEN=your_token_here
```

---

## Design decisions

| Topic | Decision |
|---|---|
| First language | Python only; others later |
| Getting files | ZIP download read in memory, because one request per file was too slow |
| Token | Read from `.env`, required |

---

## Known limitations

- **Very large repositories** may use a lot of memory, as the whole ZIP is loaded at once.
- **Calls are recorded by name only** and are not yet linked to their definitions.
- **The repository link is hard-coded.** It will be updated soon!

---

## Roadmap

- [x] Parse GitHub links
- [x] Fetch repository details
- [x] List Python files
- [x] Read file contents
- [x] Extract functions and classes
- [ ] Build the code graph
- [ ] Retrieval and LLM answers
- [ ] Interactive visual graph
- [ ] Web interface