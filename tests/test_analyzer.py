from analyzer import (
    analyze_impact,
    find_circular_dependencies,
    find_recursive_calls,
    find_unused_functions,
    get_entry_points,
    get_reverse_dependencies,
)
from graph import build_call_graph


def test_recursive_and_circular_detection():
    defs = [
        {"name": "fact", "type": "function", "file": "m.py", "line": 1, "calls": ["fact"]},
        {"name": "a", "type": "function", "file": "m.py", "line": 5, "calls": ["b"]},
        {"name": "b", "type": "function", "file": "m.py", "line": 8, "calls": ["a"]},
    ]
    g = build_call_graph(defs)

    assert find_recursive_calls(g) == [("m.py", "fact", 1)]
    cycles = find_circular_dependencies(g)
    assert len(cycles) >= 2


def test_reverse_dependencies_entry_points_unused_and_impact():
    defs = [
        {"name": "main", "type": "function", "file": "app.py", "line": 1, "calls": ["service"]},
        {"name": "service", "type": "function", "file": "app.py", "line": 4, "calls": ["db"]},
        {"name": "db", "type": "function", "file": "app.py", "line": 7, "calls": []},
        {"name": "dead", "type": "function", "file": "app.py", "line": 10, "calls": []},
    ]
    g = build_call_graph(defs)
    db_node = ("app.py", "db", 7)
    service_node = ("app.py", "service", 4)
    main_node = ("app.py", "main", 1)
    dead_node = ("app.py", "dead", 10)

    rev = get_reverse_dependencies(g, db_node)
    assert rev["direct"] == [service_node]
    assert set(rev["transitive"]) == {main_node, service_node}

    assert set(get_entry_points(g)) == {main_node, dead_node}
    assert find_unused_functions(g) == [dead_node]

    impact = analyze_impact(g, db_node)
    assert impact["impact_count"] == 2
