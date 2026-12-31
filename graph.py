"""Build NetworkX dependency graphs for functions, classes, methods, and modules."""

import networkx as nx


def node_id(definition: dict) -> tuple[str, str, int]:
    """Return a unique node identifier ``(file, name, line)`` for a definition."""
    return (definition["file"], definition["name"], definition["line"])


def module_node_id(file_path: str) -> tuple[str, str, int]:
    """Return a unique node identifier for a module file."""
    return (file_path, "<module>", 0)


def build_call_graph(definitions: list[dict]) -> nx.DiGraph:
    """Build a directed call graph from parsed symbol definitions."""
    graph = nx.DiGraph()
    by_file_and_name: dict[tuple[str, str], list[tuple[str, str, int]]] = {}

    for definition in definitions:
        nid = node_id(definition)
        graph.add_node(nid, **definition)
        key = (definition["file"], definition["name"])
        by_file_and_name.setdefault(key, []).append(nid)

    for definition in definitions:
        src = node_id(definition)
        for call_name in definition.get("calls", []):
            targets = by_file_and_name.get((definition["file"], call_name), [])
            if len(targets) == 1:
                graph.add_edge(
                    src,
                    targets[0],
                    relationship="calls",
                    status="resolved",
                    confidence=1.0,
                )

    return graph


def build_dependency_graph(
    definitions: list[dict],
    imports: list[dict] | None = None,
    inheritances: list[dict] | None = None,
) -> nx.DiGraph:
    """Build an enriched dependency graph with module, call, import, and inheritance edges.

    Args:
        definitions: Parsed function, method, and class definitions.
        imports: Optional list of import records from ``extract_imports``.
        inheritances: Optional list of ``{"file", "class_name", "line", "base"}`` records.

    Returns:
        A ``networkx.DiGraph`` preserving symbol metadata and edge relationships.
    """
    graph = build_call_graph(definitions)
    by_file_and_name: dict[tuple[str, str], list[tuple[str, str, int]]] = {}

    for definition in definitions:
        nid = node_id(definition)
        mod_id = module_node_id(definition["file"])
        if mod_id not in graph:
            graph.add_node(mod_id, name=definition["file"], type="module", file=definition["file"], line=0)
        graph.add_edge(mod_id, nid, relationship="defines", status="resolved", confidence=1.0)
        by_file_and_name.setdefault((definition["file"], definition["name"]), []).append(nid)

    for imp in imports or []:
        src_mod = module_node_id(imp["file"])
        if src_mod not in graph:
            graph.add_node(src_mod, name=imp["file"], type="module", file=imp["file"], line=0)
        target_mod = ("<external>", imp["module"], 0)
        if target_mod not in graph:
            graph.add_node(
                target_mod,
                name=imp["module"],
                type="module",
                file=imp["module"],
                line=0,
            )
        graph.add_edge(
            src_mod,
            target_mod,
            relationship="imports",
            dependency_type=imp.get("dependency_type", "unknown"),
            line=imp.get("line", 0),
            status="resolved",
            confidence=1.0,
        )

    for inh in inheritances or []:
        cls_nodes = by_file_and_name.get((inh["file"], inh["class_name"]), [])
        base_nodes = by_file_and_name.get((inh["file"], inh["base"]), [])
        if len(cls_nodes) == 1 and len(base_nodes) == 1:
            graph.add_edge(
                cls_nodes[0],
                base_nodes[0],
                relationship="inherits",
                status="resolved",
                confidence=1.0,
            )

    return graph

