# /// script
# requires-python = ">=3.11"
# dependencies = ["scipy==1.16.3","sympy==1.14.0"]
# ///
"""Independent development checks. Run from repo root via uv run experiments/differential.py."""

import sys
from fractions import Fraction as Q
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sympy as sp
from scipy.optimize import linprog

from solenoid import algebra, linear

rng = Random(20261219)
counts = {}
for _ in range(500):
    n = rng.randint(1, 6)
    m = rng.randint(1, 14)
    A = [[rng.randint(-4, 4) for _ in range(n)] for _ in range(m)]
    b = [rng.randint(-8, 8) for _ in range(m)]
    c = [rng.randint(-4, 4) for _ in range(n)]
    t = {"kind": "lp", "A": A, "b": b, "c": c}
    proof = linear.solve(t)
    actual = linear.check(t, proof)["value"]
    ref = linprog(
        [-v for v in c],
        A_ub=A,
        b_ub=b,
        bounds=(None, None),
        method="highs",
        options={"presolve": False},
    )
    if ref.status not in (0, 2, 3):
        ref = linprog(
            [-v for v in c], A_ub=A, b_ub=b, bounds=(None, None), method="highs"
        )
    assert (
        (
            ref.status == 0
            and actual not in ("unbounded", "infeasible")
            and abs(float(Q(actual)) + ref.fun) < 1e-6
        )
        or (ref.status == 2 and actual == "infeasible")
        or (ref.status == 3 and actual == "unbounded")
    ), (t, proof, ref)
    counts[proof["case"]] = counts.get(proof["case"], 0) + 1
print("LP", counts, flush=True)
x = sp.Symbol("x")
for _ in range(150):
    coeff = [rng.randint(-7, 7) for _ in range(rng.randint(1, 7))] + [rng.randint(1, 4)]
    a, b = rng.randint(-3, 3), rng.randint(-3, 3)
    p = sp.Poly.from_list(coeff, x).as_expr() * (x - a) ** 2
    q = (x - b) * (x + 2)
    t = {"kind": "roots", "numerator": str(p), "denominator": str(q)}
    got = algebra.check(t, algebra.solve(t))["value"]
    while (g := sp.gcd(p, q)).has(x):
        p = sp.cancel(p / g)
    expected = sp.Poly(p, x).real_roots(multiple=False)
    assert len(got) == len(expected), (t, got, expected)
    for record, (root, mult) in zip(got, expected, strict=True):
        lo, hi = map(sp.Rational, record["open_interval"])
        assert lo < root < hi and mult == record["multiplicity"], (t, got, expected)
print("150 real root sets, multiplicities and isolating intervals matched SymPy")
