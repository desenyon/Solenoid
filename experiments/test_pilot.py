import unittest
from decimal import Decimal
from fractions import Fraction as Q
from types import SimpleNamespace

from lp_check import Problem, check
from lp_pilot import recover, solve_square, trial
from trace_cost import price


class CertificateTests(unittest.TestCase):
    p = Problem(((2, 1), (1, 2)), (4, 4), (1, 1))
    x = (Q(4, 3),) * 2
    y = (Q(1, 3),) * 2

    def test_rational_optimum(self):
        self.assertEqual(check(self.p, self.x, self.y), Q(8, 3))
        self.assertEqual(trial(self.p), (True, True, True, True))

    def test_reject_malformed(self):
        for x in [(0,), (0, 0, 0), (True, 0), (1.0, 0), (float("nan"), 0), [1, 1]]:
            self.assertIsNone(check(self.p, x, self.y))
        self.assertIsNone(check(self.p, self.x, (Q(1, 3),)))
        with self.assertRaises(ValueError):
            Problem(((1,),), (1,), (1, 1))

    def test_zero_optimum(self):
        self.assertEqual(check(Problem(((1,),), (0,), (1,)), (0,), (1,)), 0)

    def test_tiny_violation_at_equal_objective(self):
        eps = Q(1, 10**40)
        self.assertIsNone(check(self.p, (self.x[0] + eps, self.x[1] - eps), self.y))

    def test_dual_gap(self):
        self.assertIsNone(check(self.p, (1, 1), self.y))

    def test_bad_dual(self):
        self.assertIsNone(check(self.p, self.x, (0, Q(2, 3))))
        self.assertIsNone(check(Problem(((1,),), (0,), (-1,)), (0,), (-1,)))

    def test_changed_challenge(self):
        self.assertIsNone(check(Problem(self.p.A, (5, 4), self.p.c), self.x, self.y))

    def test_singular_hint_abstains(self):
        p = Problem(((1, 0), (2, 0), (0, 1)), (1, 2, 1), (1, 1))
        self.assertIsNone(recover(p, SimpleNamespace(slack=[0, 0, 0])))
        self.assertEqual(check(p, (1, 1), (1, 0, 1)), 2)

    def test_dual_hint_replaces_singular_basis(self):
        p = Problem(((1, 0), (2, 0), (0, 1)), (1, 2, 1), (1, 1))
        hint = SimpleNamespace(slack=[0, 0, 0], ineqlin=SimpleNamespace(marginals=[-1, 0, -1]))
        self.assertEqual(check(p, *recover(p, hint, dual_first=True)), 2)

    def test_pivot(self):
        self.assertEqual(solve_square(((0, 1), (2, 1)), (2, 4)), (1, 2))

    def test_infeasible_and_unbounded_abstain(self):
        for p in [Problem(((1,), (-1,)), (0, -1), (1,)), Problem(((-1,),), (0,), (1,))]:
            self.assertEqual(trial(p), (False, False, False, False))


class CostTests(unittest.TestCase):
    def test_cache_loss_reclassifies_hits(self):
        row = dict(model="deepseek-v4-flash", cached_tokens=10**6,
                   input_tokens=10**6, output_tokens=10**6)
        self.assertEqual(price(row), Decimal("0.753"))
        self.assertEqual(price(row, Decimal(1)), Decimal("0.90"))


if __name__ == "__main__":
    unittest.main()
