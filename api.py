"""Public Core Analysis API for Codependency."""

import networkx as nx

from github_client import get_repo_info, get_source_files
from graph import build_dependency_graph, node_id
from imports import extract_imports
from parser import extract_definitions
from resolver import module_path_from_file, resolve_call


def analyze_source_files(source_files: list[dict]) -> dict:
    """Parse in-memory Python source files and build a cross-file dependency graph.

    Args:
        source_files: List of ``{"path": str, "content": str}`` dictionaries.

    Returns:
        A dictionary containing ``definitions``, ``imports``, ``graph``
        (``nx.DiGraph``), and ``syntax_errors`` (list of skipped file paths).
    """
    all_definitions: list[dict] = []
    all_imports: list[dict] = []
    imports_by_file: dict[str, list[dict]] = {}
    file_by_module: dict[str, str] = {}
    syntax_errors: list[str] = []

    internal_modules = {
        module_path_from_file(f["path"]).split(".")[0]
        for f in source_files
        if f.get("path")
    }

    for file_info in source_files:
        path = file_info["path"]
        try:
            defs = extract_definitions(file_info["content"], path)
            imps = extract_imports(file_info["content"], path, internal_modules)
        except SyntaxError:
            syntax_errors.append(path)
            continue
        all_definitions.extend(defs)
        all_imports.extend(imps)
        imports_by_file[path] = imps
        file_by_module[module_path_from_file(path)] = path

    graph = build_dependency_graph(all_definitions, imports=all_imports)

    defs_by_file_and_name: dict[tuple[str, str], list[dict]] = {}
    for d in all_definitions:
        defs_by_file_and_name.setdefault((d["file"], d["name"]), []).append(d)

    for d in all_definitions:
        src = node_id(d)
        file_imps = imports_by_file.get(d["file"], [])
        for call_name in d.get("calls", []):
            res = resolve_call(
                call_name, d["file"], file_imps, defs_by_file_and_name, file_by_module
            )
            if res["status"] == "resolved" and res["target"] is not None:
                target_nid = node_id(res["target"])
                if not graph.has_edge(src, target_nid):
                    graph.add_edge(
                        src,
                        target_nid,
                        relationship="calls",
                        status="resolved",
                        confidence=res["confidence"],
                    )

    return {
        "definitions": all_definitions,
        "imports": all_imports,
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
            if graph.edges[src, node].get("relationship") == "calls":
                callers.append(dict(graph.nodes[src]))
    return callers


def find_circular_dependencies(graph: nx.DiGraph) -> list[list[tuple[str, str, int]]]:
    """Return all simple cycles in ``graph``."""
    return list(nx.simple_cycles(graph))


def analyze_change_impact(graph: nx.DiGraph, file_path: str) -> dict:
    """Analyze which nodes depend on definitions in ``file_path``."""
    file_nodes = [
        n
        for n, data in graph.nodes(data=True)
        if n[0] == file_path and data.get("type") != "module"
    ]
    impacted: set[tuple[str, str, int]] = set()
    for node in file_nodes:
        impacted.update(nx.ancestors(graph, node))
    impacted = {n for n in impacted if n[0] != file_path}
    return {
        "file": file_path,
        "defined_symbols": len(file_nodes),
        "impacted_nodes": sorted(impacted),
        "impact_count": len(impacted),
    }
