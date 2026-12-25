"""Deterministic AST-based static Python code analyzer (never executes user code)."""

from __future__ import annotations
import ast

COMMON_BUILTINS = {"list", "dict", "set", "tuple", "str", "int", "float", "id", "type", "sum", "min", "max", "len", "input", "filter", "map", "object"}


def analyze_code(code: str) -> dict:
    """Safely parse and statically inspect a Python snippet for syntax issues and pitfalls."""
    if not code or not code.strip():
        return {"valid_syntax": False, "error": "Empty snippet", "findings": [], "summary": {}}

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return {
            "valid_syntax": False,
            "error": f"{exc.__class__.__name__}: {exc.msg} (line {exc.lineno}, col {exc.offset})",
            "findings": [{
                "severity": "error",
                "rule": "syntax-error",
                "line": exc.lineno,
                "message": f"Syntax error: {exc.msg}. Check colons, brackets, quotes, and indentation.",
                "related_id": "py529",
            }],
            "summary": {"functions": [], "classes": [], "imports": []},
            "note": "Static AST analysis only — user code is never executed inside the API process.",
        }

    findings: list[dict] = []
    functions: list[str] = []
    classes: list[str] = []
    imports: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(node.name)
            # Mutable default arguments
            all_defaults = list(node.args.defaults) + [d for d in node.args.kw_defaults if d is not None]
            for default in all_defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    findings.append({
                        "severity": "warning",
                        "rule": "mutable-default-arg",
                        "line": node.lineno,
                        "message": f"Function '{node.name}' uses a mutable default argument. Defaults are evaluated once and shared across calls—use None and initialize inside the body.",
                        "related_id": "py458",
                    })
        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append({
                "severity": "warning",
                "rule": "bare-except",
                "line": node.lineno,
                "message": "Bare `except:` catches KeyboardInterrupt and SystemExit. Catch specific exceptions (e.g., `except ValueError:`).",
                "related_id": "py054",
            })
        elif isinstance(node, ast.Compare):
            for op, comp in zip(node.ops, node.comparators):
                if isinstance(op, (ast.Eq, ast.NotEq)) and isinstance(comp, ast.Constant) and comp.value is None:
                    findings.append({
                        "severity": "info",
                        "rule": "eq-none",
                        "line": node.lineno,
                        "message": "Use `is None` or `is not None` instead of `== None` / `!= None` (PEP 8).",
                        "related_id": "py447",
                    })
        elif isinstance(node, ast.For):
            # range(len(x)) hint
            if (
                isinstance(node.iter, ast.Call)
                and isinstance(node.iter.func, ast.Name)
                and node.iter.func.id == "range"
                and len(node.iter.args) == 1
                and isinstance(node.iter.args[0], ast.Call)
                and isinstance(node.iter.args[0].func, ast.Name)
                and node.iter.args[0].func.id == "len"
            ):
                findings.append({
                    "severity": "info",
                    "rule": "range-len",
                    "line": node.lineno,
                    "message": "Prefer `for i, item in enumerate(items):` over `range(len(items))` for clearer, safer iteration.",
                    "related_id": "py512",
                })
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in COMMON_BUILTINS:
                    findings.append({
                        "severity": "warning",
                        "rule": "shadow-builtin",
                        "line": node.lineno,
                        "message": f"Assigning to '{target.id}' shadows Python's built-in `{target.id}`. Choose a more descriptive variable name.",
                        "related_id": "py002",
                    })
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            # [[0] * n] * m trap
            if isinstance(node.left, ast.List) and len(node.left.elts) == 1 and isinstance(node.left.elts[0], ast.BinOp):
                findings.append({
                    "severity": "warning",
                    "rule": "nested-list-mult",
                    "line": node.lineno,
                    "message": "Multiplying nested lists shares inner list references. Use a comprehension like `[[0] * cols for _ in range(rows)]`.",
                    "related_id": "py569",
                })
        elif isinstance(node, ast.While) and isinstance(node.test, ast.Constant) and node.test.value is True:
            has_exit = any(isinstance(sub, (ast.Break, ast.Return, ast.Raise)) for sub in ast.walk(node))
            if not has_exit:
                findings.append({
                    "severity": "warning",
                    "rule": "infinite-loop",
                    "line": node.lineno,
                    "message": "`while True:` has no `break`, `return`, or `raise` inside its body—this will loop indefinitely.",
                    "related_id": "py008",
                })

    return {
        "valid_syntax": True,
        "error": None,
        "findings": findings,
        "summary": {
            "functions": sorted(set(functions)),
            "classes": sorted(set(classes)),
            "imports": sorted(set(imports)),
            "line_count": len(code.splitlines()),
        },
        "note": "Static AST analysis only — user code is never executed inside the API process.",
    }
