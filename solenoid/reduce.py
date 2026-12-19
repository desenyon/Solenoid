"""Lower real polynomial claims into checked subproblems without changing domains."""

from . import algebra, linear
from .data import exact, fields, rational, require


def relation(r, vs):
    require(
        type(r) is list and len(r) == 3 and r[1] in ("=", "<=", ">=", "<", ">"),
        "bad real relation",
    )
    left, op, right = r
    if op in (">", ">="):
        left, right = right, left
        op = "<" if op == ">" else "<="
    p = algebra.combine(algebra.parse(left, vs), algebra.parse(right, vs), -1)
    return left, op, right, p


def coefficients(poly, n):
    require(all(sum(k) <= 1 for k in poly), "expected affine relation")
    row = [str(poly.get(tuple(int(i == j) for i in range(n)), 0)) for j in range(n)]
    return row, str(-poly.get((0,) * n, 0))


def lower(t):
    fields(t, "kind", "variables", "assume", "show")
    vs = algebra.names(t["variables"])
    conditions = t["assume"]
    require(type(conditions) is list and len(conditions) <= 40)
    left, op, right, p = relation(t["show"], vs)
    if not conditions and op == "=":
        return {"kind": "identity", "variables": vs, "lhs": left, "rhs": right}
    if not conditions and op == "<=":
        expression = f"({right})-({left})"
        if vs == ["x"]:
            return {"kind": "nonnegative", "numerator": expression, "denominator": "1"}
        return {"kind": "sos", "variables": vs, "polynomial": expression}

    rows = []
    for condition in conditions:
        _, cmp, _, poly = relation(condition, vs)
        require(cmp != "<", "strict assumptions require a different reduction")
        rows.append(coefficients(poly, len(vs)))
        if cmp == "=":
            rows.append(coefficients({k: -v for k, v in poly.items()}, len(vs)))
    if not rows:
        rows.append((["0"] * len(vs), "0"))

    if op == "<=" and any(sum(k) > 1 for k in p):
        return {
            "kind": "products",
            "variables": vs,
            "A": [row for row, _ in rows],
            "b": [b for _, b in rows],
            "polynomial": f"({right})-({left})",
        }

    def bound(poly):
        c, rhs = coefficients(poly, len(vs))
        return {
            "kind": "bound",
            "A": [row for row, _ in rows],
            "b": [b for _, b in rows],
            "c": c,
            "rhs": rhs,
            "strict": op == "<",
        }

    if op == "=":
        return {
            "kind": "all",
            "claims": [bound(p), bound({k: -v for k, v in p.items()})],
        }
    return bound(p)


def validate_bound(t):
    fields(t, "kind", "A", "b", "c", "rhs", "strict")
    require(type(t["strict"]) is bool)
    rational(t["rhs"])
    return {"kind": "lp", "A": t["A"], "b": t["b"], "c": t["c"]}


def check_bound(t, proof):
    lp = validate_bound(t)
    result = linear.check(lp, proof)
    rhs = rational(t["rhs"])
    if result["value"] == "infeasible":
        return exact(True, vacuous=True, warning="inconsistent assumptions")
    if result["value"] == "unbounded":
        _, _, c = linear.parse(lp)
        x = list(map(rational, proof["x"]))
        d = list(map(rational, proof["ray"]))
        step = max(0, (rhs - linear.dot(c, x)) / linear.dot(c, d)) + 1
        return exact(False, point=[str(a + step * b) for a, b in zip(x, d)])
    optimum = rational(result["value"])
    holds = optimum < rhs if t["strict"] else optimum <= rhs
    return exact(holds, maximum=str(optimum), point=proof["x"])


def derive(child, proof, result):
    return {"reduction": child, "certificate": proof}, {
        **result,
        "reduced_to": child["kind"],
    }
