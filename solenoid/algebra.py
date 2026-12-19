"""Small exact polynomial language. AST is inspected, never evaluated as Python."""

import ast
import itertools
import re
from fractions import Fraction as Q

from .data import exact, fields, rational, require, vector


def names(v):
    require(
        type(v) is list
        and 1 <= len(v) <= 12
        and all(type(s) is str and re.fullmatch("[a-z]", s) for s in v)
        and len(set(v)) == len(v),
        "expected distinct lowercase variables",
    )
    return v


def combine(p, q, sign=1):
    result = p.copy()
    for key, v in q.items():
        result[key] = result.get(key, 0) + sign * v
    return {k: v for k, v in result.items() if v}


def multiply(p, q):
    require(len(p) * len(q) <= 50000, "polynomial work limit")
    result = {}
    for a, x in p.items():
        for b, y in q.items():
            key = tuple(i + j for i, j in zip(a, b))
            require(sum(key) <= 40, "degree limit")
            result[key] = result.get(key, 0) + x * y
    return {k: v for k, v in result.items() if v}


def parse(text, variables):
    require(
        type(text) is str
        and 0 < len(text) <= 750
        and re.fullmatch(r"[a-z0-9 +*/()\-]+", text),
        "use + - * / **, integers and lowercase variables",
    )
    zero = (0,) * len(variables)

    def visit(node):
        if isinstance(node, ast.Name) and node.id in variables:
            return {tuple(int(s == node.id) for s in variables): Q(1)}
        if (
            isinstance(node, ast.Constant)
            and type(node.value) is int
            and node.value.bit_length() <= 128
        ):
            return {zero: Q(node.value)} if node.value else {}
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return combine({}, visit(node.operand), -1)
        require(isinstance(node, ast.BinOp), "unsupported expression")
        a = visit(node.left)
        if isinstance(node.op, ast.Pow):
            e = node.right
            require(
                isinstance(e, ast.Constant)
                and type(e.value) is int
                and 0 <= e.value <= 40,
                "bad exponent",
            )
            result = {zero: Q(1)}
            for _ in range(e.value):
                result = multiply(result, a)
                bounded(result)
            return result
        b = visit(node.right)
        if isinstance(node.op, ast.Div):
            require(list(b) == [zero], "only divide by a nonzero constant")
            return bounded({k: v / b[zero] for k, v in a.items()})
        if isinstance(node.op, ast.Mult):
            return bounded(multiply(a, b))
        require(isinstance(node.op, (ast.Add, ast.Sub)), "unsupported operator")
        return bounded(combine(a, b, 1 if isinstance(node.op, ast.Add) else -1))

    def bounded(p):
        require(
            len(p) <= 4096
            and all(
                max(v.numerator.bit_length(), v.denominator.bit_length()) <= 1024
                for v in p.values()
            ),
            "coefficient or term limit",
        )
        return p

    tree = ast.parse(text.strip(), mode="eval")
    require(sum(1 for _ in ast.walk(tree)) <= 260, "expression too large")
    return visit(tree.body)


def difference(t):
    fields(t, "kind", "variables", "lhs", "rhs")
    vs = names(t["variables"])
    return combine(parse(t["lhs"], vs), parse(t["rhs"], vs), -1)


def substitute(p, i, x):
    result = {}
    for key, v in p.items():
        k = key[:i] + key[i + 1 :]
        result[k] = result.get(k, 0) + v * x ** key[i]
    return {k: v for k, v in result.items() if v}


def identity(t):
    p = difference(t)
    if not p:
        return {"normalize": True}
    # A nonzero degree-d polynomial cannot vanish on all d+1 specialization slices.
    xs = []
    for _ in t["variables"]:
        for x in range(max(k[0] for k in p) + 1):
            reduced = substitute(p, 0, x)
            if reduced:
                p = reduced
                xs.append(x)
                break
    return {"point": xs}


def check_identity(t, proof):
    p = difference(t)
    if "normalize" in proof:
        fields(proof, "normalize")
        require(proof["normalize"] is True and not p)
        return exact(True, method="coefficient equality")
    fields(proof, "point")
    for x in vector(proof["point"], len(t["variables"])):
        p = substitute(p, 0, x)
    require(p)
    return exact(False, difference=str(p[()]), point=proof["point"])


# Univariate dense coefficients in ascending order. [] represents zero.
def trim(p):
    while p and not p[-1]:
        p.pop()
    return p


def dense(text):
    p = parse(text, ["x"])
    return trim([p.get((i,), Q(0)) for i in range(41)])


def value(p, x):
    y = Q(0)
    for a in reversed(p):
        y = y * x + a
    return y


def derivative(p):
    return [i * v for i, v in enumerate(p) if i]


def divide(p, q):
    r = p.copy()
    quotient = [Q(0)] * max(0, len(r) - len(q) + 1)
    while len(r) >= len(q):
        i = len(r) - len(q)
        a = quotient[i] = r[-1] / q[-1]
        for j, v in enumerate(q):
            r[j + i] -= a * v
        trim(r)
    return quotient, r


def gcd(a, b):
    while b:
        a, b = b, divide(a, b)[1]
    return [v / a[-1] for v in a]


def sturm(p):
    seq = [p]
    q = derivative(p)
    while q:
        r = divide(seq[-1], q)[1]
        seq.append(q)
        q = [-v / abs(r[-1]) for v in r]
    return seq


def changes(seq, x):
    signs = []
    for p in seq:
        v = value(p, x)
        if v:
            signs.append(v > 0)
    return sum(a != b for a, b in itertools.pairwise(signs))


def count(seq, a, b):
    return changes(seq, a) - changes(seq, b)


def prepare(t):
    fields(t, "kind", "numerator", "denominator")
    p, q = dense(t["numerator"]), dense(t["denominator"])
    require(q, "denominator identically zero")
    if t["kind"] == "roots":
        # Remove every copy of each forbidden root, even if cancellation would hide it.
        while p and len(common := gcd(p, q)) > 1:
            p = divide(p, common)[0]
    else:
        # sign(p/q) = sign(p*q) off poles. A negative open interval survives removed points.
        product = [Q(0)] * (len(p) + len(q))
        for i, a in enumerate(p):
            for j, b in enumerate(q):
                product[i + j] += a * b
        p = trim(product)
    require(len(p) <= 41, "degree limit")
    return p, q


def chains(p):
    seqs = []
    while len(p) > 1:
        g = gcd(p, derivative(p))
        seqs.append(sturm(divide(p, g)[0]))
        p = g
    return seqs


def bound(p):
    return 2 + int(max((abs(v / p[-1]) for v in p[:-1]), default=0))


def isolate(p):
    if len(p) < 2:
        return []
    seq = chains(p)[0]
    B = bound(p)
    stack = [(Q(-B), Q(B))]
    intervals = []
    while stack:
        a, b = stack.pop()
        k = count(seq, a, b)
        if not k:
            continue
        if k == 1 and b - a <= Q(1, 100):
            intervals.append([str(a), str(b)])
            continue
        x = (a + b) / 2
        while value(p, x) == 0:
            x = (a + x) / 2
        require(x.denominator.bit_length() < 1024, "precision limit")
        stack.extend([(x, b), (a, x)])
    return intervals


def solve(t):
    p, _q = prepare(t)
    if not p:
        return {"zero": True}
    if t["kind"] == "nonnegative":
        for i in (0, 1, -1, 2, -2):
            if value(p, i) < 0:
                return {"negative": i}
    roots = isolate(p)
    if t["kind"] == "nonnegative":
        for x in [str(-bound(p)), str(bound(p)), *(s for pair in roots for s in pair)]:
            if value(p, rational(x)) < 0:
                return {"negative": x}
    return {"intervals": roots}


def check(t, proof):
    p, _q = prepare(t)
    inequality = t["kind"] == "nonnegative"
    if not p:
        fields(proof, "zero")
        require(proof["zero"] is True)
        return (
            exact(True)
            if inequality
            else exact("all defined reals", exclude_zeros_of=t["denominator"])
        )
    if "negative" in proof:
        fields(proof, "negative")
        x = rational(proof["negative"])
        require(inequality and value(p, x) < 0)
        return exact(False, point=str(x))
    fields(proof, "intervals")
    roots = proof["intervals"]
    B = bound(p)
    seqs = chains(p)
    total = count(seqs[0], -B, B) if seqs else 0
    require(type(roots) is list and len(roots) == total, "missing or extra roots")
    previous = -B
    output = []
    samples = [-B, B]
    for pair in roots:
        a, b = vector(pair, 2)
        require(previous <= a < b <= B and value(p, a) and value(p, b))
        require(count(seqs[0], a, b) == 1, "not isolating")
        multiplicity = sum(count(seq, a, b) for seq in seqs)
        entry = {"open_interval": [str(a), str(b)], "multiplicity": multiplicity}
        candidate = ((a + b) / 2).limit_denominator(10)
        if a < candidate < b and not value(p, candidate):
            entry["exact"] = str(candidate)
        output.append(entry)
        samples.extend((a, b))
        previous = b
    if inequality:
        require(all(value(p, x) > 0 for x in samples))
        return exact(True, method="Sturm sign cells")
    return exact(output)
