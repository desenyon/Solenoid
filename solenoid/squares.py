"""Search for a sparse sum of weighted squares, or a refuting point."""

from fractions import Fraction as Q
from itertools import product

from .algebra import combine, multiply, names, parse, substitute
from .data import exact, fields, rational, require, vector


def polynomial(t):
    fields(t, "kind", "variables", "polynomial")
    return parse(t["polynomial"], names(t["variables"]))


def check(t, proof):
    p = polynomial(t)
    if "point" in proof:
        fields(proof, "point")
        for x in vector(proof["point"], len(t["variables"])):
            p = substitute(p, 0, x)
        require(p.get((), 0) < 0)
        return exact(False, point=proof["point"], residual=str(p[()]))
    fields(proof, "squares")
    terms = proof["squares"]
    require(type(terms) is list and len(terms) <= 128)
    for term in terms:
        fields(term, "weight", "base")
        weight = rational(term["weight"])
        require(weight > 0)
        base = parse(term["base"], t["variables"])
        p = combine(p, multiply(base, base), -weight)
    require(not p, "SOS residual not zero")
    return exact(True, method="positive weighted squares")


def render(poly, vs):
    return " + ".join(
        "(" + str(v) + ")" + "".join(f"*{s}**{e}" for s, e in zip(vs, key) if e)
        for key, v in poly.items()
    )


def complete(t, reverse=False):
    vs = t["variables"]
    p = polynomial(t)
    squares = []

    def order(key):
        return (sum(key), key[::-1] if reverse else key)

    while p:
        lead = max(p, key=order)
        a = p[lead]
        if a <= 0 or any(i % 2 for i in lead) or len(squares) >= 128:
            return None
        m = tuple(i // 2 for i in lead)
        base = {m: Q(1)}
        # Remove every cross term divisible by the leading monomial.
        for key, v in p.items():
            if key != lead and all(i >= j for i, j in zip(key, m)):
                base[tuple(i - j for i, j in zip(key, m))] = v / (2 * a)
        p = combine(p, multiply(base, base), -a)
        squares.append({"base": render(base, vs), "weight": str(a)})
    return {"squares": squares}


def counterexample(t):
    p = polynomial(t)
    n = len(t["variables"])
    for i, xs in enumerate(product([0, 1, -1, 2, -2, 3, -3], repeat=n)):
        if i >= 2048:
            break
        r = p
        for x in xs:
            r = substitute(r, 0, x)
        if r.get((), 0) < 0:
            return {"point": list(xs)}


def extract(t):
    """Reconstruct an exact leading square via successive residual cancellation."""
    p = polynomial(t)
    if not p:
        return {"squares": []}
    lead = max(p)
    a = p[lead]
    if a <= 0 or any(i % 2 for i in lead):
        return None
    m = tuple(i // 2 for i in lead)
    base = {m: Q(1)}
    for _ in range(48):
        residual = combine(p, multiply(base, base), -a)
        if not residual:
            return {
                "squares": [{"base": render(base, t["variables"]), "weight": str(a)}]
            }
        key = max(residual)
        next_key = tuple(i - j for i, j in zip(key, m))
        if min(next_key) < 0 or next_key >= min(base):
            return None
        base[next_key] = residual[key] / (2 * a)
