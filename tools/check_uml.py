"""Compare design/04_class_diagram.puml with src/domain/ (UML-to-code fidelity).

Run from the repo root:  python tools/check_uml.py
It lists classes and public methods that are in the UML but not in the code, and the other way round.
Private helpers (names starting with "_") that are not in the UML are only listed as notes.
Exit code 0 = no difference in classes or public methods, 1 = there is a difference.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def uml_classes() -> dict[str, set[str]]:
    classes: dict[str, set[str]] = {}
    current = None
    for line in (ROOT / "design" / "04_class_diagram.puml").read_text(encoding="utf-8").splitlines():
        header = re.match(r"\s*(?:abstract\s+)?(?:class|enum)\s+(\w+)", line)
        if header:
            current = header.group(1)
            classes[current] = set()
        method = re.match(r"\s*[+-](?:\{static\}\s*)?(\w+)\(", line)
        if current and method:
            classes[current].add(method.group(1))
    return classes


def code_classes() -> dict[str, set[str]]:
    classes: dict[str, set[str]] = {}
    for path in (ROOT / "src" / "domain").glob("*.py"):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.ClassDef):
                classes[node.name] = {n.name for n in node.body if isinstance(n, ast.FunctionDef)}
    return classes


def main() -> int:
    uml, code = uml_classes(), code_classes()
    problems = 0
    for name in sorted(set(uml) - set(code)):
        print(f"MISSING class in code: {name}")
        problems += 1
    for name in sorted(set(code) - set(uml)):
        print(f"EXTRA class in code (not in UML): {name}")
        problems += 1
    for name in sorted(set(uml) & set(code)):
        for method in sorted(uml[name] - code[name]):
            print(f"MISSING method in code: {name}.{method}")
            problems += 1
        for method in sorted(code[name] - uml[name]):
            if method.startswith("__"):
                continue
            if method.startswith("_"):
                print(f"note: private helper not in UML: {name}.{method}")
            else:
                print(f"EXTRA public method (not in UML): {name}.{method}")
                problems += 1
    print("OK: classes and public methods match the UML" if not problems else f"{problems} difference(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
