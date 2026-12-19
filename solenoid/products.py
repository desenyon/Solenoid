"""Find polynomial bounds from nonnegative products of constraint slacks."""

from fractions import Fraction as Q
from itertools import combinations_with_replacement, islice

from . import algebra, linear
from .data import exact, fields, rational, require, vector


def parse(t):
    fields(t, "kind", "variables", "A", "b", "polynomial")
    vs = algebra.names(t["variables"])
    lp = {"kind": "lp", "A": t["A"], "b": t["b"], "c": [0] * len(vs)}
    A, b, _ = linear.parse(lp)
    zero = (0,) * len(vs)
    factors = []
    for row, rhs in zip(A, b):
        slack = {zero: rhs} if rhs else {}
        for i, a in enumerate(row):
            if a:
                slack[tuple(int(i == j) for j in range(len(vs)))] = -a
        factors.append(slack)
    return lp, algebra.parse(t["polynomial"], vs), factors


def monomial(indices, factors, n):
    p = {(0,) * n: Q(1)}
    require(type(indices) is list and len(indices) <= 6)
    for i in indices:
        require(type(i) is int and 0 <= i < len(factors))
        p = algebra.multiply(p, factors[i])
    return p


def evaluate(p, x):
    for v in x:
        p = algebra.substitute(p, 0, v)
    return p.get((), 0)


def check(t, proof):
    lp, target, factors = parse(t)
    if "empty" in proof:
        fields(proof, "empty")
        require(linear.check(lp, proof["empty"])["value"] == "infeasible")
        return exact(True, vacuous=True, warning="inconsistent assumptions")
    point = vector(proof["point"], len(t["variables"]))
    require(all(evaluate(p, point) >= 0 for p in factors), "point violates assumptions")
    if "products" not in proof:
        fields(proof, "point")
        require(evaluate(target, point) < 0)
        return exact(False, point=proof["point"])
    fields(proof, "point", "products")
    terms = proof["products"]
    require(type(terms) is list and len(terms) <= 64)
    for term in terms:
        fields(term, "weight", "factors")
        w = rational(term["weight"])
        require(w > 0)
        product = monomial(term["factors"], factors, len(point))
        target = algebra.combine(target, product, -w)
    require(not target, "product expansion does not equal target")
    return exact(True, method="nonnegative products of constraint slacks")


def search(t, extra=0):
    lp, target, factors = parse(t)
    feasible = linear.solve(lp)
    if feasible["case"] == "infeasible":
        return {"empty": feasible}
    point = feasible["x"]
    if evaluate(target, list(map(rational, point))) < 0:
        return {"point": point}
    degree = max(map(sum, target), default=0) + extra
    if degree > 6:
        return None
    # Match coefficients as exact linear equalities over nonnegative weights.
    basis = {}
    for d in range(degree + 1):
        for indices in islice(
            combinations_with_replacement(range(len(factors)), d), 128
        ):
            p = monomial(list(indices), factors, len(point))
            if p:
                basis.setdefault(tuple(sorted(p.items())), list(indices))
            if len(basis) > 32:
                return None
    cols = list(map(dict, basis))
    n = len(cols)
    powers = sorted(set(target).union(*cols))
    if len(powers) * 2 + n > 96:
        return None
    A, b = [], []
    for power in powers:
        for sign in (1, -1):
            A.append([str(sign * p.get(power, 0)) for p in cols])
            b.append(str(sign * target.get(power, 0)))
    for i in range(n):
        A.append([-int(i == j) for j in range(n)])
        b.append(0)
    solution = linear.solve({"kind": "lp", "A": A, "b": b, "c": [0] * n})
    if solution["case"] != "optimal":
        return None
    return {
        "point": point,
        "products": [
            {"weight": w, "factors": idx}
            for w, idx in zip(solution["x"], basis.values())
            if rational(w) > 0
        ],
    }
