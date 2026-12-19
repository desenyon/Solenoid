import unittest
from fractions import Fraction as Q
from itertools import combinations
from random import Random

from solenoid import algebra, calculus, clique, linear, registry, squares
from solenoid.data import load


class ExactTests(unittest.TestCase):
    def test_lp(self):
        for A, b, c, expected in [
            ([[1], [-1]], [1, -2], [1], "infeasible"),
            ([[-1]], [-1], [1], "unbounded"),
            ([[0]], [-1], [0], "infeasible"),
            ([[2, 1], [2, 1], [1, 2]], [4, 4, 4], [1, 1], "8/3"),
            ([[1], [-1]], [-1, 1], [1], "-1"),
            ([[0]], [0], [0], "0"),
        ]:
            t = {"kind": "lp", "A": A, "b": b, "c": c}
            cert = linear.solve(t)
            self.assertEqual(linear.check(t, cert)["value"], expected)
            key = "ray" if "ray" in cert else "y"
            bad = {**cert, key: [-1] * len(cert[key])}
            with self.assertRaises(ValueError):
                linear.check(t, bad)

    def test_tiny_violation(self):
        t = {"kind": "lp", "A": [[1, 0], [0, 1]], "b": [0, 0], "c": [1, 1]}
        x = Q(1, 10**40)
        with self.assertRaises(ValueError):
            linear.check(t, {"case": "optimal", "x": [str(x), str(-x)], "y": [1, 1]})

    def test_real_roots(self):
        t = {
            "kind": "roots",
            "numerator": "(x-1)**3*(x+2)**2*(x**2-2)",
            "denominator": "x-1",
        }
        proof = algebra.solve(t)
        values = algebra.check(t, proof)["value"]
        self.assertEqual([r["multiplicity"] for r in values], [2, 1, 1])
        self.assertEqual(values[0]["exact"], "-2")
        for intervals in [
            [],
            proof["intervals"][:-1],
            proof["intervals"][::-1],
            [[0, 1]] * 3,
        ]:
            with self.assertRaises(ValueError):
                algebra.check(t, {"intervals": intervals})

    def test_zero_polynomial(self):
        t = {"kind": "roots", "numerator": "x-x", "denominator": "x"}
        self.assertEqual(algebra.check(t, algebra.solve(t))["exclude_zeros_of"], "x")
        with self.assertRaises(ValueError):
            algebra.solve(dict(t, denominator="0"))

    def test_sign(self):
        for p, q, want in [
            ("0", "x", True),
            ("-1", "1", False),
            ("1", "x", False),
            ("(x-5)**2-1/1000000", "1", False),
            ("x", "x", True),
            ("x**2", "1", True),
        ]:
            t = {"kind": "nonnegative", "numerator": p, "denominator": q}
            self.assertEqual(algebra.check(t, algebra.solve(t))["value"], want)

    def test_identity_counterexample(self):
        t = {
            "kind": "identity",
            "lhs": "x*(x-1)*(x-2)*y",
            "rhs": "0",
            "variables": ["x", "y"],
        }
        r = algebra.check_identity(t, algebra.identity(t))
        self.assertEqual(r["point"], [3, 1])

    def test_squares(self):
        t = {"kind": "sos", "variables": ["x", "y"], "polynomial": "(x-y)**4"}
        self.assertIsNone(squares.complete(t))
        proof = squares.extract(t)
        self.assertTrue(squares.check(t, proof)["value"])
        proof["squares"][0]["weight"] = "1/2"
        with self.assertRaises(ValueError):
            squares.check(t, proof)

    def test_calculus(self):
        rng = Random(4)
        for d in range(17):
            a = rng.randint(1, 20)
            p = f"{a}*x**{d}"
            t = {"kind": "sum", "polynomial": p}
            cert = calculus.solve(t)
            vs = calculus.check(t, cert)["value"]
            self.assertEqual(
                algebra.value(list(map(Q, vs)), 20), sum(a * i**d for i in range(1, 21))
            )
            t = {"kind": "integral", "polynomial": p, "lower": 1, "upper": 0}
            self.assertEqual(
                Q(calculus.check(t, calculus.solve(t))["value"]), Q(-a, d + 1)
            )

    def test_clique_exhaustive_oracle(self):
        rng = Random(42)
        for n in range(10):
            for _ in range(15):
                edges = [
                    list(e) for e in combinations(range(n), 2) if rng.random() < 0.5
                ]
                t = {"kind": "clique", "vertices": n, "edges": edges}
                oracle = max(
                    k
                    for k in range(n + 1)
                    for subset in combinations(range(n), k)
                    if all(list(e) in edges for e in combinations(subset, 2))
                )
                self.assertEqual(clique.check(t, clique.search(t))["value"], oracle)

    def test_bad_clique_bound(self):
        t = {"kind": "clique", "vertices": 3, "edges": [[0, 1], [1, 2], [0, 2]]}
        for colors in [[[0], [1]], [[0], [1, 2]], [[0], [0], [2]]]:
            with self.assertRaises(ValueError):
                clique.check(t, {"clique": [0, 1], "bound": {"colors": colors}})

    def test_inputs(self):
        for raw in ['{"a":1,"a":2}', "NaN", "1.1"]:
            with self.assertRaises(ValueError):
                load(raw)
        for expr in ["x/y", "x**1000", "x^2", "x//1", "f(x)", "x**-1", "1/0", "x+z"]:
            with self.assertRaises(ValueError):
                registry.validate(
                    {"kind": "sos", "variables": ["x", "y"], "polynomial": expr}
                )
