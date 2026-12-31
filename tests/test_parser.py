import pytest

from parser import extract_definitions


def test_extract_definitions_functions_classes_and_calls():
    code = """
class Greeter:
    def greet(self, name):
        return format_msg(name)


async def fetch():
    return await get_data()


def helper():
    print("hi")
"""
    defs = extract_definitions(code, "sample.py")
    by_name = {d["name"]: d for d in defs}

    assert set(by_name.keys()) == {"Greeter", "greet", "fetch", "helper"}
    assert by_name["Greeter"]["type"] == "class"
    assert by_name["Greeter"]["file"] == "sample.py"
    assert by_name["greet"]["type"] == "function"
    assert "format_msg" in by_name["greet"]["calls"]
    assert by_name["fetch"]["type"] == "function"
    assert "get_data" in by_name["fetch"]["calls"]
    assert by_name["helper"]["calls"] == ["print"]


def test_extract_definitions_empty_code():
    assert extract_definitions("", "empty.py") == []


def test_extract_definitions_raises_on_syntax_error():
    with pytest.raises(SyntaxError):
        extract_definitions("def broken(:", "broken.py")


def test_nested_function_calls_do_not_leak_to_parent():
    code = """
def main():
    helper()

    def inner():
        database_query()
"""
    defs = extract_definitions(code, "nested.py")
    by_name = {d["name"]: d for d in defs}

    assert by_name["main"]["calls"] == ["helper"]
    assert by_name["inner"]["calls"] == ["database_query"]


def test_nested_async_function_calls_do_not_leak_to_parent():
    code = """
async def outer():
    await fetch_user()

    async def inner_async():
        await save_log()
"""
    defs = extract_definitions(code, "nested_async.py")
    by_name = {d["name"]: d for d in defs}

    assert by_name["outer"]["calls"] == ["fetch_user"]
    assert by_name["inner_async"]["calls"] == ["save_log"]


def test_class_does_not_inherit_method_calls():
    code = """
class Service:
    def run(self):
        execute()

        def step():
            cleanup()
"""
    defs = extract_definitions(code, "service.py")
    by_name = {d["name"]: d for d in defs}

    assert by_name["Service"]["calls"] == []
    assert by_name["run"]["calls"] == ["execute"]
    assert by_name["step"]["calls"] == ["cleanup"]

