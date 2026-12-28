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
