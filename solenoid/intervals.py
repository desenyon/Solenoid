"""Exact rational closed-interval arithmetic with conservative dependency semantics."""

import ast
import re
from fractions import Fraction as Q

from .data import exact, fields, require, vector


def parse(task):
    fields(task, "kind", "operation", "left", "right")
    require(task["operation"] in ("add", "subtract", "multiply", "divide"))
    left, right = vector(task["left"], 2), vector(task["right"], 2)
    require(left[0] <= left[1] and right[0] <= right[1], "unordered interval")
    if task["operation"] == "divide":
        require(right[0] > 0 or right[1] < 0, "divisor interval contains zero")
    return task["operation"], left, right


def evaluate(task):
    op, (a, b), (c, d) = parse(task)
    if op == "add":
        values = [a + c, b + d]
    elif op == "subtract":
        values = [a - d, b - c]
    else:
        products = [a * c, a * d, b * c, b * d]
        if op == "divide":
            products = [a / c, a / d, b / c, b / d]
        values = [min(products), max(products)]
    return values


def solve(task):
    return {"interval": list(map(str, evaluate(task)))}


def check(task, proof):
    fields(proof, "interval")
    actual = vector(proof["interval"], 2)
    require(tuple(actual) == tuple(evaluate(task)))
    return exact(list(map(str, actual)))


def parse_expression(task):
    fields(task, "kind", "expression", "intervals")
    require(
        type(task["expression"]) is str
        and 0 < len(task["expression"]) <= 750
        and re.fullmatch(r"[a-z0-9 +*/()\-]+", task["expression"]),
        "invalid interval expression",
    )
    require(type(task["intervals"]) is dict and len(task["intervals"]) <= 12)
    intervals = {}
    for name, value in task["intervals"].items():
        require(type(name) is str and re.fullmatch(r"[a-z]", name))
        interval = vector(value, 2)
        require(interval[0] <= interval[1])
        intervals[name] = interval
    try:
        tree = ast.parse(task["expression"], mode="eval")
    except SyntaxError:
        raise ValueError("invalid interval expression") from None
    require(sum(1 for _ in ast.walk(tree)) <= 240, "interval expression too large")
    return tree.body, intervals


def evaluate_expression(task):
    tree, intervals = parse_expression(task)

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            value = Q(node.value)
            return value, value
        if isinstance(node, ast.Name):
            require(node.id in intervals, "unknown interval variable")
            return intervals[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            a, b = visit(node.operand)
            return (-b, -a) if isinstance(node.op, ast.USub) else (a, b)
        require(isinstance(node, ast.BinOp), "unsupported interval expression")
        left, right = visit(node.left), visit(node.right)
        if isinstance(node.op, ast.Pow):
            require(
                right[0] == right[1]
                and right[0].denominator == 1
                and 0 <= right[0] <= 12,
                "interval exponent must be a constant integer from 0 through 12",
            )
            result = (Q(1), Q(1))
            for _ in range(int(right[0])):
                result = evaluate(
                    {
                        "kind": "interval",
                        "operation": "multiply",
                        "left": list(map(str, result)),
                        "right": list(map(str, left)),
                    }
                )
            return result
        operations = {
            ast.Add: "add",
            ast.Sub: "subtract",
            ast.Mult: "multiply",
            ast.Div: "divide",
        }
        require(type(node.op) in operations, "unsupported interval operator")
        return evaluate(
            {
                "kind": "interval",
                "operation": operations[type(node.op)],
                "left": list(map(str, left)),
                "right": list(map(str, right)),
            }
        )

    return visit(tree)


def solve_expression(task):
    return {"interval": list(map(str, evaluate_expression(task)))}


def check_expression(task, proof):
    fields(proof, "interval")
    actual = vector(proof["interval"], 2)
    require(tuple(actual) == tuple(evaluate_expression(task)))
    return exact(list(map(str, actual)))
