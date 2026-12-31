from api import (
    analyze_change_impact,
    analyze_source_files,
    find_circular_dependencies,
    get_function_callers,
    get_function_dependencies,
)


def test_analyze_source_files_and_queries():
    files = [
        {
            "path": "app.py",
            "content": (
                "def main():\n"
                "    helper()\n\n"
                "def helper():\n"
                "    return 1\n"
            ),
        },
        {
            "path": "broken.py",
            "content": "def oops(:\n",
        },
    ]

    result = analyze_source_files(files)
    assert result["syntax_errors"] == ["broken.py"]
    graph = result["graph"]

    deps = get_function_dependencies(graph, "main")
    assert [d["name"] for d in deps] == ["helper"]

    callers = get_function_callers(graph, "helper")
    assert [c["name"] for c in callers] == ["main"]

    assert find_circular_dependencies(graph) == []

    impact = analyze_change_impact(graph, "app.py")
    assert impact["defined_symbols"] == 2
    assert impact["impact_count"] == 0


def test_analyze_source_files_resolves_cross_file_calls():
    files = [
        {
            "path": "main.py",
            "content": "from services.user import get_user\n\ndef run():\n    return get_user()\n",
        },
        {
            "path": "services/user.py",
            "content": "def get_user():\n    return 'Abdullah'\n",
        },
    ]

    result = analyze_source_files(files)
    graph = result["graph"]

    deps = get_function_dependencies(graph, "run")
    assert [d["name"] for d in deps] == ["get_user"]

    impact = analyze_change_impact(graph, "services/user.py")
    assert impact["impact_count"] >= 1
