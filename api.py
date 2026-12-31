"""Public Core Analysis API for Codependency."""

import networkx as nx

from github_client import get_repo_info, get_source_files
from graph import build_call_graph
from parser import extract_definitions


def analyze_source_files(source_files: list[dict]) -> dict:
    """Parse in-memory Python source files and build a call graph.

    Args:
        source_files: List of ``{"path": str, "content": str}`` dictionaries.

    Returns:
        A dictionary containing ``definitions``, ``graph`` (``nx.DiGraph``),
        and ``syntax_errors`` (list of skipped file paths).
    """
    all_definitions: list[dict] = []
    syntax_errors: list[str] = []

    for file_info in source_files:
        path = file_info["path"]
        try:
            defs = extract_definitions(file_info["content"], path)
        except SyntaxError:
            syntax_errors.append(path)
            continue
        all_definitions.extend(defs)

    graph = build_call_graph(all_definitions)
    return {
        "definitions": all_definitions,
        "graph": graph,
        "syntax_errors": syntax_errors,
    }


def analyze_repository(repo_url: str) -> dict:
    """Fetch a GitHub repository and run ``analyze_source_files`` on it."""
    repo = get_repo_info(repo_url)
    source_files = get_source_files(repo)
    result = analyze_source_files(source_files)
    result["repository"] = repo.get("full_name", repo_url)
    return result


def _matching_nodes(graph: nx.DiGraph, function_name: str) -> list[tuple[str, str, int]]:
    return [
        n
        for n, data in graph.nodes(data=True)
        if data.get("name") == function_name and data.get("type") == "function"
    ]


def get_function_dependencies(graph: nx.DiGraph, function_name: str) -> list[dict]:
    """Return functions called by ``function_name``."""
    deps: list[dict] = []
    for node in _matching_nodes(graph, function_name):
        for target in graph.successors(node):
            deps.append(dict(graph.nodes[target]))
    return deps


def get_function_callers(graph: nx.DiGraph, function_name: str) -> list[dict]:
    """Return functions that call ``function_name``."""
    callers: list[dict] = []
    for node in _matching_nodes(graph, function_name):
        for src in graph.predecessors(node):
            callers.append(dict(graph.nodes[src]))
    return callers


def find_circular_dependencies(graph: nx.DiGraph) -> list[list[tuple[str, str, int]]]:
    """Return all simple cycles in ``graph``."""
    return list(nx.simple_cycles(graph))


def analyze_change_impact(graph: nx.DiGraph, file_path: str) -> dict:
    """Analyze which nodes depend on definitions in ``file_path``."""
    file_nodes = [n for n in graph.nodes if n[0] == file_path]
    impacted: set[tuple[str, str, int]] = set()
    for node in file_nodes:
        impacted.update(nx.ancestors(graph, node))
    impacted.difference_update(file_nodes)
    return {
        "file": file_path,
        "defined_symbols": len(file_nodes),
        "impacted_nodes": sorted(impacted),
        "impact_count": len(impacted),
    }
