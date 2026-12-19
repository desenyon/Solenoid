"""Polynomial integration and discrete antidifferences over the rationals."""

from fractions import Fraction as Q
from math import comb

from .algebra import dense, derivative, value
from .data import exact, fields, rational, require, vector


def parse(t):
    if t["kind"] == "integral":
        fields(t, "kind", "polynomial", "lower", "upper")
        rational(t["lower"])
        rational(t["upper"])
    else:
        fields(t, "kind", "polynomial")
    return dense(t["polynomial"])


def bounded(coefficients):
    require(len(coefficients) <= 82, "calculus degree limit")
    require(
        all(
            max(v.numerator.bit_length(), v.denominator.bit_length()) <= 2048
            for v in coefficients
        ),
        "calculus arithmetic limit",
    )
    return coefficients


def solve(t):
    p = parse(t)
    if t["kind"] == "derivative":
        f = derivative(p)
    elif t["kind"] == "integral":
        f = [Q(0)] + [v / i for i, v in enumerate(p, 1)]
    else:
        # Invert f(x)-f(x-1)=p(x), triangular in the power basis.
        f = [Q(0)] * (len(p) + 1)
        for i in reversed(range(1, len(f))):
            f[i] = p[i - 1] / i
            for j in range(i):
                p[j] += f[i] * comb(i, j) * (-1) ** (i - j)
                bounded(p)
    bounded(f)
    return {"ascending": list(map(str, f))}


def check(t, proof):
    p = parse(t)
    fields(proof, "ascending")
    if t["kind"] == "derivative":
        expected = derivative(p)
        f = vector(proof["ascending"], len(expected))
        require(list(f) == expected, "derivative coefficients differ")
        return exact(list(map(str, f)), basis="ascending powers of x")
    f = vector(proof["ascending"], len(p) + 1)
    if t["kind"] == "integral":
        require(derivative(f) == p)
        return exact(
            str(value(f, rational(t["upper"])) - value(f, rational(t["lower"]))),
            primitive=list(map(str, f)),
        )
    require(f[0] == 0)
    # Two degree <= d polynomials agreeing at d+1 distinct points are equal.
    require(
        all(value(f, i) - value(f, i - 1) == value(p, i) for i in range(1, len(p) + 1))
    )
    return exact(
        list(map(str, f)), basis="ascending powers of n", range="1 through n inclusive"
    )
