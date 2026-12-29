from graph import build_call_graph, node_id


def test_linked_call_in_same_file():
    definitions = [
        {
            "name": "helper",
            "type": "function",
            "file": "app.py",
            "line": 1,
            "calls": [],
        },
        {
            "name": "main",
            "type": "function",
            "file": "app.py",
            "line": 5,
            "calls": ["helper"],
        },
    ]

    g = build_call_graph(definitions)

    helper_id = ("app.py", "helper", 1)
    main_id = ("app.py", "main", 5)

    assert set(g.nodes) == {helper_id, main_id}
    assert g.nodes[main_id]["type"] == "function"
    assert g.nodes[main_id]["calls"] == ["helper"]
    assert list(g.edges) == [(main_id, helper_id)]


def test_unknown_call_left_unlinked():
    definitions = [
        {
            "name": "main",
            "type": "function",
            "file": "app.py",
            "line": 1,
            "calls": ["print", "missing_func"],
        },
    ]

    g = build_call_graph(definitions)

    assert set(g.nodes) == {("app.py", "main", 1)}
    assert list(g.edges) == []


def test_duplicate_name_left_unlinked():
    definitions = [
        {
            "name": "dup",
            "type": "function",
            "file": "app.py",
            "line": 1,
            "calls": [],
        },
        {
            "name": "dup",
            "type": "function",
            "file": "app.py",
            "line": 5,
            "calls": [],
        },
        {
            "name": "caller",
            "type": "function",
            "file": "app.py",
            "line": 10,
            "calls": ["dup"],
        },
    ]

    g = build_call_graph(definitions)

    assert len(g.nodes) == 3
    assert node_id(definitions[0]) in g.nodes
    assert node_id(definitions[1]) in g.nodes
    assert list(g.edges) == []
