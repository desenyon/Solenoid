# /// script
# requires-python = ">=3.11"
# dependencies = ["scipy==1.16.3"]
# ///
"""Compare three ways of recovering exact evidence from the same floating solve."""
from fractions import Fraction as Q
from random import Random
from time import perf_counter

from scipy.optimize import linprog

from lp_check import Problem, check


def solve_square(matrix, rhs):
    """Small exact systems only. A singular proposed basis means abstain."""
    n = len(rhs)
    rows = [list(map(Q, row)) + [Q(b)] for row, b in zip(matrix, rhs, strict=True)]
    for i in range(n):
        pivot = next((k for k in range(i, n) if rows[k][i]), None)
        if pivot is None:
            return None
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [v / rows[i][i] for v in rows[i]]
        for k in range(n):
            if k != i and rows[k][i]:
                rows[k] = [a - rows[k][i] * b for a, b in zip(rows[k], rows[i])]
    return tuple(row[-1] for row in rows)


def recover(p, result, *, dual_first=False):
    # A floating hint selects constraints. It never decides validity.
    def priority(i):
        weight = abs(result.ineqlin.marginals[i]) if dual_first else 0
        return -weight, abs(result.slack[i])

    active = sorted(range(len(p.b)), key=priority)[:len(p.c)]
    basis = [p.A[i] for i in active]
    x = solve_square(basis, [p.b[i] for i in active])
    weights = solve_square(zip(*basis), p.c)
    if x is None or weights is None:
        return None
    y = [0] * len(p.b)
    for i, weight in zip(active, weights, strict=True):
        y[i] = weight
    return x, tuple(y)


def generate(n, rng):
    # Origin strictly feasible, coordinate box ensures a finite optimum.
    def random_row():
        return tuple(rng.randint(-10, 10) for _ in range(n))

    box = tuple(tuple(sign * int(i == j) for j in range(n))
                for i in range(n) for sign in (-1, 1))
    A = box + tuple(random_row() for _ in range(3 * n))
    b = (5,) * len(box) + tuple(rng.randint(1, 30) for _ in range(3 * n))
    return Problem(A, b, random_row())


def trial(p):
    result = linprog([-v for v in p.c], A_ub=p.A, b_ub=p.b,
                     bounds=(None, None), method="highs")
    if not result.success:
        return False, False, False, False

    def approx(values):
        return tuple(Q(float(v)).limit_denominator(10000) for v in values)

    simple = check(p, approx(result.x), approx(-result.ineqlin.marginals))
    values = [simple]
    for dual_first in (False, True):
        pair = recover(p, result, dual_first=dual_first)
        values.append(None if pair is None else check(p, *pair))
    if len(set(values) - {None}) > 1:
        raise ArithmeticError("Inconsistent certified optima")
    accepted = [v is not None for v in values]
    return (*accepted, any(accepted))


def duplicate(p):
    # Same feasible set, each inequality listed twice.
    return Problem(tuple(row for row in p.A for _ in range(2)),
                   tuple(v for v in p.b for _ in range(2)), p.c)


if __name__ == "__main__":
    print("vars  tasks  duplicate  round  slack  dual  any  seconds")
    for n in (4, 8, 12):
        rng = Random(20261218 + n)
        cases = [generate(n, rng) for _ in range(64)]
        for repeat in (False, True):
            start = perf_counter()
            results = [trial(duplicate(p) if repeat else p) for p in cases]
            a, b, c, d = [sum(col) for col in zip(*results)]
            print(f"{n:4} {len(results):6} {str(repeat):>10} {a:6} {b:6} {c:5} {d:4}"
                  f" {perf_counter()-start:8.3f}")
