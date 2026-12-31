from resolver import module_path_from_file, resolve_call


def test_module_path_from_file():
    assert module_path_from_file("services/user.py") == "services.user"
    assert module_path_from_file("pkg/__init__.py") == "pkg"


def test_resolve_cross_file_from_import_and_alias():
    defs = {
        ("services/user.py", "get_user"): [
            {"name": "get_user", "type": "function", "file": "services/user.py", "line": 1}
        ]
    }
    file_by_module = {"services.user": "services/user.py"}
    imports = [
        {
            "kind": "from_import",
            "module": "services.user",
            "name": "get_user",
            "alias": "fetch_user",
            "level": 0,
        }
    ]

    res = resolve_call("fetch_user", "main.py", imports, defs, file_by_module)
    assert res["status"] == "resolved"
    assert res["confidence"] == 1.0
    assert res["target"]["file"] == "services/user.py"


def test_resolve_module_qualified_call():
    defs = {
        ("services/user.py", "get_user"): [
            {"name": "get_user", "type": "function", "file": "services/user.py", "line": 1}
        ]
    }
    file_by_module = {"services.user": "services/user.py"}
    imports = [
        {"kind": "import", "module": "services.user", "alias": "u", "level": 0}
    ]

    res = resolve_call("u.get_user", "main.py", imports, defs, file_by_module)
    assert res["status"] == "resolved"
    assert res["target"]["name"] == "get_user"


def test_resolve_relative_import():
    defs = {
        ("pkg/helpers.py", "clean"): [
            {"name": "clean", "type": "function", "file": "pkg/helpers.py", "line": 3}
        ]
    }
    file_by_module = {"pkg.helpers": "pkg/helpers.py"}
    imports = [
        {"kind": "from_import", "module": "helpers", "name": "clean", "alias": None, "level": 1}
    ]

    res = resolve_call("clean", "pkg/main.py", imports, defs, file_by_module)
    assert res["status"] == "resolved"
    assert res["target"]["file"] == "pkg/helpers.py"


def test_ambiguous_definition_is_not_invented():
    defs = {
        ("services/user.py", "dup"): [
            {"name": "dup", "type": "function", "file": "services/user.py", "line": 1},
            {"name": "dup", "type": "function", "file": "services/user.py", "line": 5},
        ]
    }
    file_by_module = {"services.user": "services/user.py"}
    imports = [
        {"kind": "from_import", "module": "services.user", "name": "dup", "alias": None, "level": 0}
    ]

    res = resolve_call("dup", "main.py", imports, defs, file_by_module)
    assert res["status"] == "ambiguous"
    assert res["target"] is None
