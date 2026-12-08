"""Restricted expression evaluator for reproducible dataset checks."""
import ast
import operator
from typing import Any

_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
_CMP = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
        ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
        ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b}
_BOOL = {ast.And: all, ast.Or: any}

def _eval(node: ast.AST, row: dict[str, Any]) -> Any:
    if isinstance(node, ast.Expression): return _eval(node.body, row)
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, int, float, bool, type(None))):
        return node.value
    if isinstance(node, ast.Name):
        if node.id not in row: raise ValueError(f"Unknown dataset field: {node.id}")
        return row[node.id]
    if isinstance(node, ast.List): return [_eval(x, row) for x in node.elts]
    if isinstance(node, ast.Tuple): return tuple(_eval(x, row) for x in node.elts)
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        left, right = _eval(node.left, row), _eval(node.right, row)
        if isinstance(node.op, ast.Mult) and isinstance(left, (str, list, tuple)) and isinstance(right, int) and abs(right) > 10000:
            raise ValueError("Repetition limit exceeded")
        return _BIN[type(node.op)](left, right)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
        left, right = _eval(node.left, row), _eval(node.right, row)
        if not isinstance(right, (int, float)) or abs(right) > 1000:
            raise ValueError("Exponent limit exceeded")
        return operator.pow(left, right)
    if isinstance(node, ast.UnaryOp):
        value = _eval(node.operand, row)
        if isinstance(node.op, ast.Not): return not value
        if isinstance(node.op, ast.USub): return -value
        if isinstance(node.op, ast.UAdd): return +value
    if isinstance(node, ast.BoolOp) and type(node.op) in _BOOL:
        return _BOOL[type(node.op)]([_eval(x, row) for x in node.values])
    if isinstance(node, ast.Compare):
        left = _eval(node.left, row)
        for op, comparator in zip(node.ops, node.comparators):
            right = _eval(comparator, row)
            if type(op) not in _CMP or not _CMP[type(op)](left, right): return False
            left = right
        return True
    raise ValueError(f"Unsupported expression syntax: {type(node).__name__}")

def evaluate_rows(expression: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    tree = ast.parse(expression, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 200: raise ValueError("Expression is too complex")
    if len(rows) > 100000: raise ValueError("Dataset exceeds 100,000 rows")
    results = [bool(_eval(tree, row)) for row in rows]
    passed = sum(results)
    return {"expression": expression, "rows_tested": len(rows), "matches": passed,
            "non_matches": len(rows) - passed, "match_rate": passed / len(rows) if rows else None,
            "row_results": results,
            "interpretation": "Finite-sample check only; this does not establish a universal claim."}
