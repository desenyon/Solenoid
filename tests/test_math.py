import unittest
from fractions import Fraction as Q
from itertools import combinations
from random import Random

from solenoid import algebra, calculus, clique, linear, numeric, registry, squares
from solenoid.data import dump, load, rational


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

    def test_strict_linear_feasibility(self):
        for A, b, strict, expected in [
            ([[1]], [1], [True], True),
            ([[1], [-1]], [0, 0], [True, False], False),
            ([[1], [-1]], [1, 0], [False, False], True),
            ([[1], [-1]], [0, -1], [False, False], False),
        ]:
            task = {"kind": "strict_lp", "A": A, "b": b, "strict": strict}
            proof = linear.strict_solve(task)
            self.assertEqual(linear.check_strict(task, proof)["value"], expected)

    def test_tiny_violation(self):
        t = {"kind": "lp", "A": [[1, 0], [0, 1]], "b": [0, 0], "c": [1, 1]}
        x = Q(1, 10**40)
        with self.assertRaises(ValueError):
            linear.check(t, {"case": "optimal", "x": [str(x), str(-x)], "y": [1, 1]})

    def test_polynomial_gcdex(self):
        for lhs, rhs, expected in [
            ("(x-1)*(x+2)", "(x-1)*(x-3)", ["-1", "1"]),
            ("x**2-1", "x**2-2*x+1", ["-1", "1"]),
            ("0", "0", []),
            ("0", "2*x+2", ["1", "1"]),
        ]:
            task = {"kind": "polynomial_gcd", "lhs": lhs, "rhs": rhs}
            proof = algebra.polynomial_gcd(task)
            self.assertEqual(
                algebra.check_polynomial_gcd(task, proof)["value"], expected
            )
            proof["gcd"] = ["1"] if expected != ["1"] else ["1", "1"]
            with self.assertRaises(ValueError):
                algebra.check_polynomial_gcd(task, proof)

    def test_squarefree_factorization(self):
        for expression, multiplicities in [
            ("(x-1)**3*(x+2)**2", [2, 3]),
            ("3*x**2-6*x+3", [2]),
            ("x**3-x", [1]),
            ("7", []),
            ("0", []),
        ]:
            task = {"kind": "squarefree", "polynomial": expression}
            proof = algebra.squarefree(task)
            result = algebra.check_squarefree(task, proof)
            self.assertEqual(
                [factor["multiplicity"] for factor in result["value"]["factors"]],
                multiplicities,
            )
            if proof["factors"]:
                proof["factors"][0]["coefficients"] = ["1"]
                with self.assertRaises(ValueError):
                    algebra.check_squarefree(task, proof)

    def test_complete_rational_roots(self):
        for expression, expected in [
            ("x**3-x", ["-1", "0", "1"]),
            ("2*x**2+3*x-2", ["-2", "1/2"]),
            ("x**2+1", []),
            ("0", "all rationals"),
            ("5", []),
            ("x**2", ["0"]),
        ]:
            task = {"kind": "rational_roots", "polynomial": expression}
            proof = algebra.rational_roots(task)
            self.assertEqual(
                algebra.check_rational_roots(task, proof)["value"], expected
            )
            if type(expected) is list and expected:
                with self.assertRaises(ValueError):
                    algebra.check_rational_roots(task, {"roots": expected[1:]})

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
            ("x**40", "x**40", True),
            ("x**40", "x**40+1", True),
            ("-x**40", "x**40+1", False),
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
            derivative_task = {"kind": "derivative", "polynomial": p}
            certificate = calculus.solve(derivative_task)
            self.assertEqual(
                calculus.check(derivative_task, certificate)["value"],
                list(map(str, [Q(0)] * (d - 1) + [a * d])) if d else [],
            )
            certificate["ascending"] = ["999"]
            with self.assertRaises(ValueError):
                calculus.check(derivative_task, certificate)

    def test_calculus_canonical_answers_and_primitive_constants(self):
        derivative_task = {"kind": "derivative", "polynomial": "x"}
        for coefficients in (["1"], ["1/1"], ["2/2"], [1]):
            result = calculus.check(derivative_task, {"ascending": coefficients})
            self.assertEqual(result["value"], ["1"])
        integral_task = {
            "kind": "integral",
            "polynomial": "x",
            "lower": 0,
            "upper": 1,
        }
        for constant in ("0", "1", "-3/2"):
            proof = {"ascending": [constant, "0", "1/2"]}
            self.assertEqual(calculus.check(integral_task, proof)["value"], "1/2")
        sum_task = {"kind": "sum", "polynomial": "x"}
        self.assertEqual(
            calculus.check(sum_task, {"ascending": [0, "2/4", "1/2"]})["value"],
            ["0", "1/2", "1/2"],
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

    def test_independent_set_and_vertex_cover_oracle(self):
        rng = Random(84)
        for n in range(9):
            for _ in range(10):
                edges = [
                    list(edge)
                    for edge in combinations(range(n), 2)
                    if rng.random() < 0.5
                ]
                task = {"kind": "independent_set", "vertices": n, "edges": edges}
                expected = max(
                    k
                    for k in range(n + 1)
                    for subset in combinations(range(n), k)
                    if all(list(edge) not in edges for edge in combinations(subset, 2))
                )
                proof = clique.independent(task)
                self.assertEqual(
                    clique.check_independent(task, proof)["value"], expected
                )
                cover_task = {"kind": "vertex_cover", "vertices": n, "edges": edges}
                self.assertEqual(
                    clique.check_cover(cover_task, clique.cover(cover_task))["value"],
                    n - expected,
                )

    def test_bad_clique_bound(self):
        t = {"kind": "clique", "vertices": 3, "edges": [[0, 1], [1, 2], [0, 2]]}
        for colors in [[[0], [1]], [[0], [1, 2]], [[0], [0], [2]]]:
            with self.assertRaises(ValueError):
                clique.check(t, {"clique": [0, 1], "bound": {"colors": colors}})

    def test_modular_inverse_and_crt(self):
        for a, m, expected in [(3, 11, "4"), (6, 15, "no inverse"), (-2, 7, "3")]:
            task = {"kind": "integer", "operation": "mod_inverse", "args": [a, m]}
            proof = numeric.integer(task)
            self.assertEqual(numeric.check_integer(task, proof)["value"], expected)
            with self.assertRaises(ValueError):
                numeric.check_integer(task, {"weights": [0, 0]})
        for args, expected in [
            ([2, 3, 3, 5], "8"),
            ([1, 4, 3, 6], "9"),
            ([1, 4, 2, 6], "inconsistent"),
            ([2, 4, 6, 8], "6"),
        ]:
            task = {"kind": "integer", "operation": "crt", "args": args}
            proof = numeric.integer(task)
            self.assertEqual(numeric.check_integer(task, proof)["value"], expected)

    def test_integer_factorization(self):
        for n, expected in [
            (360, {"sign": 1, "factors": [[2, 3], [3, 2], [5, 1]]}),
            (-12, {"sign": -1, "factors": [[2, 2], [3, 1]]}),
            (1, {"sign": 1, "factors": []}),
            (13, {"sign": 1, "factors": [[13, 1]]}),
            (0, "0"),
        ]:
            task = {"kind": "integer", "operation": "factor", "args": [n]}
            proof = numeric.integer(task)
            self.assertEqual(numeric.check_integer(task, proof)["value"], expected)
        with self.assertRaises(ValueError):
            numeric.check_integer(
                {"kind": "integer", "operation": "factor", "args": [12]},
                {"sign": 1, "factors": [[4, 1], [3, 1]]},
            )

    def test_inputs(self):
        for raw in ['{"a":1,"a":2}', "NaN", "1.1"]:
            with self.assertRaises(ValueError):
                load(raw)
        for expr in ["x/y", "x**1000", "x^2", "x//1", "f(x)", "x**-1", "1/0", "x+z"]:
            with self.assertRaises(ValueError):
                registry.validate(
                    {"kind": "sos", "variables": ["x", "y"], "polynomial": expr}
                )
        with self.assertRaisesRegex(ValueError, "invalid polynomial"):
            algebra.parse("x+", ["x"])

    def test_strict_data_and_resource_boundaries(self):
        for value in (1.25, (1, 2), {1: "x"}, {1, 2}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                dump(value)
        huge = str(1 << 4096)
        with self.assertRaisesRegex(ValueError, "bit limit"):
            rational(huge)
        self.assertEqual(rational(str(1 << 4095)), 1 << 4095)
        task = {"kind": "identity", "variables": ["x"], "lhs": "x**40", "rhs": "0"}
        with self.assertRaisesRegex(ValueError, "point bit limit"):
            algebra.check_identity(task, {"point": [str(1 << 200)]})
