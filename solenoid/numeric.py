"""Exact arithmetic, small integer tasks and certificates for linear systems."""

import ast
import math
import re
from fractions import Fraction as Q

from . import algebra, linear, reduce
from .data import exact, fields, rational, require, vector


def calculation(text):
    """Interpret bounded arithmetic directly. Decimal literals retain their exact value."""
    require(
        type(text) is str
        and 0 < len(text) <= 750
        and re.fullmatch(r"[0-9. +*/()\-]+", text),
        "expected arithmetic expression",
    )
    text = text.strip()
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError:
        raise ValueError("invalid arithmetic expression") from None
    require(sum(1 for _ in ast.walk(tree)) <= 240, "expression too large")
    trace = []

    def evaluate(node):
        if isinstance(node, ast.Constant):
            literal = ast.get_source_segment(text, node)
            require(
                re.fullmatch(r"\d+(?:\.\d+)?|\.\d+", literal) and len(literal) <= 80
            )
            return Q(literal)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = evaluate(node.operand)
            return v if isinstance(node.op, ast.UAdd) else -v
        require(isinstance(node, ast.BinOp), "unsupported arithmetic")
        a, b = evaluate(node.left), evaluate(node.right)
        if isinstance(node.op, ast.Add):
            y, op = a + b, "+"
        elif isinstance(node.op, ast.Sub):
            y, op = a - b, "-"
        elif isinstance(node.op, ast.Mult):
            y, op = a * b, "*"
        elif isinstance(node.op, ast.Div):
            require(b != 0, "division by zero")
            y, op = a / b, "/"
        else:
            require(
                isinstance(node.op, ast.Pow) and b.denominator == 1 and 0 <= b <= 40,
                "unsupported exponent",
            )
            exponent = int(b)
            estimate = exponent * max(
                1, a.numerator.bit_length(), a.denominator.bit_length()
            )
            require(exponent == 0 or estimate <= 2048, "power arithmetic limit")
            y, op = a**exponent, "**"
        require(
            max(y.numerator.bit_length(), y.denominator.bit_length()) <= 2048,
            "result too large",
        )
        trace.append(f"({a}) {op} ({b}) = {y}")
        return y

    return evaluate(tree.body), trace


def parse_calc(t):
    fields(t, "kind", "expression")
    return calculation(t["expression"])


def calc_proof(t):
    return {"value": str(parse_calc(t)[0])}


def check_calc(t, p):
    fields(p, "value")
    value, steps = parse_calc(t)
    require(rational(p["value"]) == value)
    return exact(str(value), steps=steps)


def parse_integer(t):
    fields(t, "kind", "operation", "args")
    op, args = t["operation"], t["args"]
    require(
        op
        in (
            "gcd",
            "lcm",
            "remainder",
            "prime",
            "composite",
            "choose",
            "permute",
            "factorial",
            "mod_inverse",
            "crt",
            "factor",
        )
    )
    require(
        type(args) is list
        and len(args)
        == (1 if op in ("prime", "composite", "factorial", "factor") else 4 if op == "crt" else 2)
    )
    require(
        all(type(v) is int and abs(v) <= 10**12 for v in args),
        "expected small integers",
    )
    if op in ("choose", "permute", "factorial"):
        require(0 <= args[-1] <= args[0] <= 300)
    if op in ("remainder", "mod_inverse"):
        require(args[1] > 0)
    if op == "crt":
        require(args[1] > 0 and args[3] > 0)
    return op, args


def divisor(n):
    if n < 2:
        return None
    if n % 2 == 0 and n > 2:
        return 2
    return next((i for i in range(3, math.isqrt(n) + 1, 2) if n % i == 0), None)


def integer(t):
    op, args = parse_integer(t)
    if op in ("prime", "composite"):
        return {"divisor": divisor(args[0])}
    if op in ("gcd", "lcm", "mod_inverse"):
        a, b = args
        s, u, h, k = 1, 0, 0, 1
        while b:
            d, r = divmod(a, b)
            a, b = b, r
            s, u = u, s - d * u
            h, k = k, h - d * k
        return {"weights": [s, h] if a >= 0 else [-s, -h]}
    if op == "remainder":
        q, r = divmod(*args)
        return {"quotient": q, "remainder": r}
    if op == "crt":
        r1, m1, r2, m2 = args
        g = math.gcd(m1, m2)
        if (r2 - r1) % g:
            return {"inconsistent": True}
        lcm = m1 // g * m2
        step = ((r2 - r1) // g * pow(m1 // g, -1, m2 // g)) % (m2 // g)
        return {"value": str((r1 + m1 * step) % lcm), "modulus": str(lcm)}
    if op == "factor":
        n = args[0]
        if n == 0:
            return {"zero": True}
        sign, remaining = (-1 if n < 0 else 1), abs(n)
        factors = []
        p = 2
        while p * p <= remaining:
            exponent = 0
            while remaining % p == 0:
                remaining //= p
                exponent += 1
            if exponent:
                factors.append([p, exponent])
            p = 3 if p == 2 else p + 2
        if remaining > 1:
            factors.append([remaining, 1])
        return {"sign": sign, "factors": factors}
    fn = {"choose": math.comb, "permute": math.perm, "factorial": math.factorial}
    return {"value": str(fn[op](*args))}


def check_integer(t, p):
    op, args = parse_integer(t)
    if op in ("prime", "composite"):
        fields(p, "divisor")
        n = args[0]
        d = p["divisor"]
        if d is None:
            require(n < 2 or all(n % i for i in range(2, math.isqrt(n) + 1)))
            reason = (
                f"No divisor from 2 through {math.isqrt(n)}."
                if n >= 2
                else "Integers below 2 are neither prime nor composite."
            )
        else:
            require(type(d) is int and 1 < d < n and n % d == 0)
            reason = f"{n} = {d} × {n // d}."
        return exact(n >= 2 and (d is None) == (op == "prime"), reason=reason)
    if op in ("gcd", "lcm", "mod_inverse"):
        fields(p, "weights")
        s, h = vector(p["weights"], 2)
        require(s.denominator == h.denominator == 1)
        a, b = args
        g = int(a * s + b * h)
        require((g == 0 and a == b == 0) or (g > 0 and a % g == b % g == 0))
        if op == "mod_inverse":
            return exact(
                str(s % b) if g == 1 else "no inverse",
                reason=f"{s} × {a} + {h} × {b} = {g}.",
            )
        v = g if op == "gcd" else abs(a * b) // g if g else 0
        reason = (
            f"{s} × {a} + {h} × {b} = {g}, which divides both inputs."
            if g
            else "Both inputs are zero."
        )
        if op == "lcm" and g:
            reason += f" Divide the absolute product by {g}."
        return exact(str(v), reason=reason)
    if op == "remainder":
        fields(p, "quotient", "remainder")
        q, r = p["quotient"], p["remainder"]
        a, b = args
        require(type(q) is type(r) is int and a == q * b + r and 0 <= r < b)
        return exact(str(r), reason=f"{a} = {q} × {b} + {r}.")
    if op == "crt":
        r1, m1, r2, m2 = args
        g = math.gcd(m1, m2)
        if "inconsistent" in p:
            fields(p, "inconsistent")
            require(p["inconsistent"] is True and (r2 - r1) % g)
            return exact(
                "inconsistent", reason="The residues differ modulo the modulus gcd."
            )
        fields(p, "value", "modulus")
        x, modulus = rational(p["value"]), rational(p["modulus"])
        require(
            modulus == m1 // g * m2
            and 0 <= x < modulus
            and x % m1 == r1 % m1
            and x % m2 == r2 % m2
        )
        return exact(str(x), modulus=str(modulus))
    if op == "factor":
        n = args[0]
        if "zero" in p:
            fields(p, "zero")
            require(p["zero"] is True and n == 0)
            return exact("0")
        fields(p, "sign", "factors")
        require(n != 0 and p["sign"] in (-1, 1))
        require(type(p["factors"]) is list)
        value = p["sign"]
        previous = 1
        for pair in p["factors"]:
            require(type(pair) is list and len(pair) == 2)
            prime, exponent = pair
            require(
                type(prime) is int
                and prime > previous
                and type(exponent) is int
                and exponent > 0
                and all(prime % i for i in range(2, math.isqrt(prime) + 1))
            )
            value *= prime**exponent
            previous = prime
        require(value == n)
        return exact({"sign": p["sign"], "factors": p["factors"]})
    fields(p, "value")
    n, k = args[0], args[-1]
    denominator = math.prod(range(1, k + 1)) if op == "choose" else 1
    v = rational(p["value"])
    require(v * denominator == math.prod(range(n - k + 1, n + 1)))
    return exact(
        str(v),
        reason=f"Multiply {k} descending factors from {n} and divide by {denominator}.",
    )


def system(t):
    fields(t, "kind", "variables", "equations", "target")
    vs = algebra.names(t["variables"])
    require(t["target"] in vs)
    eq = t["equations"]
    require(type(eq) is list and 1 <= len(eq) <= 24)
    A, b = [], []
    for pair in eq:
        require(type(pair) is list and len(pair) == 2)
        poly = algebra.combine(
            algebra.parse(pair[0], vs), algebra.parse(pair[1], vs), -1
        )
        row, rhs = reduce.coefficients(poly, len(vs))
        A.append(list(map(Q, row)))
        b.append(Q(rhs))
    return A, b, vs.index(t["target"])


def eliminate(t):
    A, b, target = system(t)
    m, n = len(A), len(A[0])

    def bounded(row):
        require(
            all(
                max(v.numerator.bit_length(), v.denominator.bit_length()) <= 2048
                for v in row
            ),
            "elimination arithmetic limit",
        )
        return row

    rows = [
        row + [rhs] + [Q(i == j) for j in range(m)]
        for i, (row, rhs) in enumerate(zip(A, b))
    ]
    pivots = {}
    for j in range(n):
        i = len(pivots)
        k = next((h for h in range(i, m) if rows[h][j]), None)
        if k is None:
            continue
        rows[i], rows[k] = rows[k], rows[i]
        rows[i] = bounded([v / rows[i][j] for v in rows[i]])
        for h in range(m):
            if h != i and rows[h][j]:
                rows[h] = bounded(
                    [a - rows[h][j] * v for a, v in zip(rows[h], rows[i])]
                )
        pivots[j] = i
    for row in rows:
        if not any(row[:n]) and row[n]:
            return {"contradiction": list(map(str, row[n + 1 :]))}
    x = [rows[pivots[j]][n] if j in pivots else Q(0) for j in range(n)]
    proof = {"point": list(map(str, x))}
    if target in pivots and sum(bool(v) for v in rows[pivots[target]][:n]) == 1:
        proof["weights"] = list(map(str, rows[pivots[target]][n + 1 :]))
    else:
        free = next(
            j
            for j in range(n)
            if j not in pivots
            and (j == target or (target in pivots and rows[pivots[target]][j]))
        )
        y = x.copy()
        y[free] += 1
        for j, i in pivots.items():
            y[j] -= rows[i][free]
        proof["alternative"] = list(map(str, y))
    return proof


def check_system(t, p):
    A, b, target = system(t)
    n = len(A[0])
    if "contradiction" in p:
        fields(p, "contradiction")
        y = vector(p["contradiction"], len(b))
        require(
            not any(linear.dot(col, y) for col in zip(*A)) and linear.dot(b, y) != 0
        )
        return exact(
            "inconsistent",
            reason=f"The weighted equations imply 0 = {linear.dot(b, y)}.",
        )
    x = vector(p["point"], n)
    require(all(linear.dot(row, x) == v for row, v in zip(A, b)))
    if "alternative" in p:
        fields(p, "point", "alternative")
        alt = vector(p["alternative"], n)
        require(
            alt[target] != x[target]
            and all(linear.dot(row, alt) == v for row, v in zip(A, b))
        )
        return exact(
            "underdetermined",
            reason="Two feasible assignments give different target values.",
        )
    fields(p, "point", "weights")
    y = vector(p["weights"], len(b))
    require(
        all(linear.dot(col, y) == int(i == target) for i, col in enumerate(zip(*A)))
    )
    return exact(
        str(x[target]),
        reason=f"Weight the equations by {', '.join(map(str, y))} to obtain {t['target']} = {x[target]}. The point satisfies every equation.",
    )


def plan(text):
    """Check an acyclic sequence of arithmetic bindings, returning a reproducible derivation."""
    require(type(text) is str and 0 < len(text) <= 2000, "invalid plan length")
    lines = text.strip().splitlines()
    require(1 <= len(lines) <= 12)
    values, uses, steps = {}, set(), []
    for i, line in enumerate(lines):
        m = re.fullmatch(r"\s*([a-z][a-z_]{0,31})\s*=\s*([a-z_0-9. +*/()\-]+)", line)
        require(m is not None, "expected a single named arithmetic step")
        name, expression = m.groups()
        require(
            name not in values and (name == "answer") == (i == len(lines) - 1),
            "invalid assignment target",
        )

        def resolve(match):
            key = match[0]
            require(key in values, "unknown or future reference")
            uses.add(key)
            return "(" + str(values[key]) + ")"

        expanded = re.sub(r"\b[a-z][a-z_]*\b", resolve, expression)
        value, operations = calculation(expanded)
        if name == "answer":
            require(
                operations and set(values) == uses, "disconnected or trivial answer"
            )
        steps.append(
            {"name": name, "expression": expression.strip(), "value": str(value)}
        )
        values[name] = value
    return values["answer"], steps
