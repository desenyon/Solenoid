"""Two-phase rational simplex with free variables and replayable witnesses."""

from fractions import Fraction as Q

from .data import exact, fields, rational, require, vector


def parse(t):
    fields(t, "kind", "A", "b", "c")
    rows, costs = t["A"], t["c"]
    require(type(rows) is list and 1 <= len(rows) <= 96, "1..96 rows")
    require(type(costs) is list and 1 <= len(costs) <= 32, "1..32 columns")
    A = [vector(row, len(costs)) for row in rows]
    b, c = vector(t["b"], len(rows)), vector(costs, len(costs))
    require(
        all(
            max(x.numerator.bit_length(), x.denominator.bit_length()) <= 128
            for row in [*A, b, c]
            for x in row
        ),
        "oversized LP input",
    )
    return A, b, c


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def bounded(row):
    require(
        all(
            max(v.numerator.bit_length(), v.denominator.bit_length()) <= 2048
            for v in row
        ),
        "simplex arithmetic limit",
    )
    return row


def check(t, proof):
    A, b, c = parse(t)
    m, n = len(b), len(c)
    mode = proof.get("case")
    if mode == "infeasible":
        fields(proof, "case", "y")
        y = vector(proof["y"], m)
        require(
            min(y) >= 0 and dot(b, y) < 0 and all(dot(col, y) == 0 for col in zip(*A))
        )
        return exact("infeasible")
    x = vector(proof["x"], n)
    require(all(dot(row, x) <= rhs for row, rhs in zip(A, b)))
    if mode == "unbounded":
        fields(proof, "case", "x", "ray")
        d = vector(proof["ray"], n)
        require(dot(c, d) > 0 and all(dot(row, d) <= 0 for row in A))
        return exact("unbounded")
    fields(proof, "case", "x", "y")
    y = vector(proof["y"], m)
    require(
        mode == "optimal" and min(y) >= 0 and tuple(dot(col, y) for col in zip(*A)) == c
    )
    require(dot(c, x) == dot(b, y))
    return exact(str(dot(c, x)), maximizer=proof["x"])


def solve(t):
    A, b, c = parse(t)
    n, m = len(c), len(b)
    # x = x+ - x-. Slack columns retain the row operations, giving dual weights.
    k = 2 * n + m
    negative = [i for i, v in enumerate(b) if v < 0]
    size = k + len(negative)
    rows, basis = [], []
    for i, (a, rhs) in enumerate(zip(A, b)):
        sign = -1 if rhs < 0 else 1
        row = [v * sign for v in a] + [-v * sign for v in a] + [Q(0)] * (size - 2 * n)
        row[2 * n + i] = Q(sign)
        j = 2 * n + i
        if sign < 0:
            j = k + negative.index(i)
            row[j] = Q(1)
        rows.append(row + [abs(rhs)])
        basis.append(j)

    def pivot(i, j):
        p = rows[i][j]
        r = rows[i] = bounded([v / p for v in rows[i]])
        basis[i] = j
        for h, other in enumerate(rows):
            if h != i and other[j]:
                rows[h] = bounded([a - other[j] * v for a, v in zip(other, r)])

    def maximize(cost):
        # Bland ordering keeps degenerate vertices from cycling.
        for _ in range(1500):
            reduced = list(cost) + [Q(0)]
            for r, j in zip(rows, basis):
                if cost[j]:
                    reduced = bounded([a - cost[j] * v for a, v in zip(reduced, r)])
            entering = next((j for j, v in enumerate(reduced[:-1]) if v > 0), None)
            if entering is None:
                return [-v for v in reduced[2 * n : k]], None
            choices = [
                (r[-1] / r[entering], basis[i], i)
                for i, r in enumerate(rows)
                if r[entering] > 0
            ]
            if not choices:
                return None, entering
            pivot(min(choices)[2], entering)
        raise ValueError("pivot limit")

    if negative:
        y, _ = maximize([Q(0)] * k + [-Q(1)] * len(negative))
        if dot(b, y) < 0:
            return {"case": "infeasible", "y": list(map(str, y))}
        for i, j in enumerate(basis):
            if j >= k:
                # Every original row has its own slack, so full row rank is guaranteed.
                pivot(i, next(h for h in range(k) if rows[i][h]))
        rows = [r[:k] + r[-1:] for r in rows]

    y, entering = maximize([*c, *(-v for v in c), *([Q(0)] * m)])

    def project(values):
        return [str(values[i] - values[i + n]) for i in range(n)]

    x = [Q(0)] * k
    for j, r in zip(basis, rows):
        x[j] = r[-1]
    if entering is None:
        return {"case": "optimal", "x": project(x), "y": list(map(str, y))}
    ray = [Q(0)] * k
    ray[entering] = Q(1)
    for j, r in zip(basis, rows):
        ray[j] = -r[entering]
    return {"case": "unbounded", "x": project(x), "ray": project(ray)}


def parse_strict(t):
    fields(t, "kind", "A", "b", "strict")
    require(type(t["A"]) is list and t["A"], "expected constraints")
    base = {"kind": "lp", "A": t["A"], "b": t["b"], "c": [0] * len(t["A"][0])}
    A, b, _ = parse(base)
    require(
        type(t["strict"]) is list
        and len(t["strict"]) == len(A)
        and all(type(v) is bool for v in t["strict"]),
        "strict flags must match rows",
    )
    return A, b, t["strict"]


def margin_task(t):
    A, b, strict = parse_strict(t)
    n = len(A[0])
    rows = [list(row) + [int(is_strict)] for row, is_strict in zip(A, strict)]
    rows.append([Q(0)] * n + [Q(-1)])
    rows.append([Q(0)] * n + [Q(1)])
    return {
        "kind": "lp",
        "A": [list(map(str, row)) for row in rows],
        "b": list(map(str, [*b, 0, 1])),
        "c": ["0"] * n + ["1"],
    }


def strict_solve(t):
    parse_strict(t)
    margin = margin_task(t)
    result = solve(margin)
    if result["case"] == "optimal" and rational(result["x"][-1]) > 0:
        return {"case": "feasible", "x": result["x"][:-1], "margin": result["x"][-1]}
    return {"case": "infeasible", "certificate": result}


def check_strict(t, proof):
    A, b, strict = parse_strict(t)
    fields(
        proof,
        "case",
        *(("x", "margin") if proof.get("case") == "feasible" else ("certificate",)),
    )
    if proof["case"] == "feasible":
        x = vector(proof["x"], len(A[0]))
        margin = rational(proof["margin"])
        require(margin > 0)
        for row, rhs, is_strict in zip(A, b, strict):
            residual = rhs - dot(row, x)
            require(residual > 0 if is_strict else residual >= 0)
        return exact(True, point=proof["x"], margin=str(margin))
    require(proof["case"] == "infeasible")
    result = check(margin_task(t), proof["certificate"])
    require(result["value"] in ("infeasible", "0"))
    return exact(False, margin_optimum=result["value"])


def reuse(t, prior):
    """Re-optimize at a new RHS using a previous positive dual support."""
    A, b, c = parse(t)
    if prior.get("case") != "optimal":
        return None
    y = vector(prior["y"], len(b))
    rows = [[*row, rhs] for row, rhs, w in zip(A, b, y) if w]
    n = len(c)
    if len(rows) != n:
        return None
    for i in range(n):
        pivot = next((j for j in range(i, n) if rows[j][i]), None)
        if pivot is None:
            return None
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [v / rows[i][i] for v in rows[i]]
        for j in range(n):
            if i != j and rows[j][i]:
                rows[j] = [v - rows[j][i] * a for v, a in zip(rows[j], rows[i])]
    x = [r[-1] for r in rows]
    if any(dot(row, x) > rhs for row, rhs in zip(A, b)):
        return None
    return {"case": "optimal", "x": list(map(str, x)), "y": prior["y"]}
