"""Structural task signatures for routing. Never used as evidence-cache keys."""

from . import algebra
from .data import dump


def bucket(value, cuts):
    for name, limit in cuts:
        if value <= limit:
            return name
    return "large"


def expression_signature(task):
    texts = [
        str(task[key])
        for key in ("polynomial", "numerator", "denominator", "lhs", "rhs")
        if key in task
    ]
    kind = task["kind"]
    if kind == "identity":
        poly = algebra.difference(task)
        degree = max((sum(key) for key in poly), default=0)
    elif kind == "sos":
        poly = algebra.parse(task["polynomial"], task["variables"])
        degree = max((sum(key) for key in poly), default=0)
    else:
        numerator = algebra.dense(task.get("polynomial", task.get("numerator", "0")))
        degree = len(numerator) - 1
        if kind in ("roots", "nonnegative"):
            denominator = algebra.dense(task["denominator"])
            other = len(denominator) - 1
            degree = degree + other if kind == "nonnegative" else max(degree, other)
    variables = len(task.get("variables", ["x"]))
    size = bucket(sum(map(len, texts)), (("small", 80), ("medium", 240)))
    degree = bucket(degree, (("low", 2), ("medium", 6)))
    return f"v{variables}:{degree}-degree:{size}"


def signature(task):
    """Return a coarse, human-readable state key for the adaptive policy."""
    kind = task.get("kind", "unknown")
    if kind in (
        "identity",
        "sos",
        "roots",
        "nonnegative",
        "sum",
        "integral",
        "derivative",
        "squarefree",
        "rational_roots",
    ):
        shape = expression_signature(task)
    elif kind in ("lp", "bound"):
        rows = len(task.get("A", []))
        columns = len(task.get("c", []))
        size = bucket(rows * max(columns, 1), (("small", 16), ("medium", 256)))
        negative = any(str(v).startswith("-") for v in task.get("b", []))
        shape = f"{size}:{rows}x{columns}:negative-rhs={negative}"
    elif kind in ("clique", "independent_set", "vertex_cover"):
        n = task.get("vertices", 0)
        possible = n * (n - 1) // 2
        density = len(task.get("edges", [])) / possible if possible else 0
        size = bucket(n, (("small", 12), ("medium", 40)))
        density = bucket(round(100 * density), (("sparse", 33), ("medium", 66)))
        shape = f"{size}:{density}"
    elif kind == "system":
        shape = f"{len(task.get('equations', []))}x{len(task.get('variables', []))}"
    elif kind == "question":
        words = len(task.get("text", "").split())
        shape = bucket(words, (("short", 16), ("medium", 48)))
    elif kind == "prove":
        shape = f"assumptions={bucket(len(task.get('assume', [])), (('none', 0), ('few', 4)))}"
    elif kind in ("all", "any"):
        shape = (
            f"claims={bucket(len(task.get('claims', [])), (('few', 2), ('many', 8)))}"
        )
    else:
        shape = bucket(len(dump(task)), (("small", 160), ("medium", 640)))
    return f"{kind}:{shape}"
