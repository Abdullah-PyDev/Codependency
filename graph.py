import networkx as nx


def node_id(definition):
    return (definition["file"], definition["name"], definition["line"])


def build_call_graph(definitions):
    graph = nx.DiGraph()
    by_file_and_name = {}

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
                graph.add_edge(src, targets[0])

    return graph
