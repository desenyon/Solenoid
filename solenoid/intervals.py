"""Exact rational closed-interval arithmetic with conservative dependency semantics."""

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
