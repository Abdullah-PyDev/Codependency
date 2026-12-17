import ast
from github_client import get_repo_info, get_source_files
def get_calls(node):
    calls = set()

    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            calls.add(ast.unparse(child.func))

    return sorted(calls)
def extract_definitions(code, path):
    definitions = []

    for node in ast.walk(ast.parse(code)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            kind = "function"
        elif isinstance(node, ast.ClassDef):
            kind = "class"
        else:
            continue

        definitions.append({
            "name": node.name,
            "type": kind,
            "file": path,
            "line": node.lineno,
            "calls": get_calls(node),
        })

    return definitions


def main():
    repo = get_repo_info("https://github.com/Textualize/rich")
    total = 0

    for file in get_source_files(repo):
        try:
            definitions = extract_definitions(file["content"], file["path"])
        except SyntaxError:
            print("Skipped (syntax error):", file["path"])
            continue

        for d in definitions:
            print(f"{d['file']}:{d['line']} {d['type']} {d['name']}")
            print("    calls:", d["calls"])

        total += len(definitions)

    print("Total definitions:", total)


if __name__ == "__main__":
    main()
    