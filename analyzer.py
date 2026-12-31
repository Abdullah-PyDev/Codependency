"""Graph-based code intelligence: cycles, recursion, entry points, and impact analysis."""

import networkx as nx


def find_recursive_calls(graph: nx.DiGraph) -> list[tuple[str, str, int]]:
    """Return nodes that directly call themselves (self-loops)."""
    return [u for u, v in graph.edges() if u == v]


def find_circular_dependencies(graph: nx.DiGraph) -> list[list[tuple[str, str, int]]]:
    """Return all simple cycles in the dependency graph."""
    return list(nx.simple_cycles(graph))


def get_reverse_dependencies(
    graph: nx.DiGraph,
    node: tuple[str, str, int],
) -> dict[str, list[tuple[str, str, int]]]:
    """Return direct and transitive callers/dependents of ``node``."""
    if node not in graph:
        return {"direct": [], "transitive": []}
    direct = sorted(graph.predecessors(node))
    transitive = sorted(nx.ancestors(graph, node))
    return {"direct": direct, "transitive": transitive}


def get_entry_points(graph: nx.DiGraph) -> list[tuple[str, str, int]]:
    """Return function nodes with no incoming call edges."""
    return [
        n
        for n, data in graph.nodes(data=True)
        if data.get("type") == "function" and graph.in_degree(n) == 0
    ]


def find_unused_functions(graph: nx.DiGraph) -> list[tuple[str, str, int]]:
    """Return isolated function nodes (no callers and no outgoing calls).

    Excludes common entry-point names such as ``main`` and dunder methods.
    """
    unused = []
    for n, data in graph.nodes(data=True):
        if data.get("type") != "function":
            continue
        name = data.get("name", "")
        if name == "main" or (name.startswith("__") and name.endswith("__")):
            continue
        if graph.in_degree(n) == 0 and graph.out_degree(n) == 0:
            unused.append(n)
    return unused


def analyze_impact(
    graph: nx.DiGraph,
    node: tuple[str, str, int],
) -> dict[str, object]:
    """Analyze the impact of modifying ``node``."""
    rev = get_reverse_dependencies(graph, node)
    return {
        "target": node,
        "direct_dependents": rev["direct"],
        "transitive_dependents": rev["transitive"],
        "impact_count": len(rev["transitive"]),
    }
