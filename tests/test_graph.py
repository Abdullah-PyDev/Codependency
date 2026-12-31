from graph import build_call_graph, build_dependency_graph, module_node_id, node_id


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


def test_build_dependency_graph_with_modules_imports_and_inheritance():
    definitions = [
        {"name": "Base", "type": "class", "file": "app.py", "line": 1, "calls": []},
        {"name": "Child", "type": "class", "file": "app.py", "line": 4, "calls": []},
    ]
    imports = [
        {"file": "app.py", "module": "os", "dependency_type": "external", "line": 1}
    ]
    inheritances = [
        {"file": "app.py", "class_name": "Child", "line": 4, "base": "Base"}
    ]

    g = build_dependency_graph(definitions, imports=imports, inheritances=inheritances)
    mod_id = module_node_id("app.py")
    base_id = ("app.py", "Base", 1)
    child_id = ("app.py", "Child", 4)

    assert mod_id in g.nodes
    assert g.edges[child_id, base_id]["relationship"] == "inherits"
    assert g.edges[mod_id, ("<external>", "os", 0)]["relationship"] == "imports"

