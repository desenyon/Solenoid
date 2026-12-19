import unittest

from solenoid.engine import Engine, replay
from solenoid.isolation import WorkerError
from solenoid.ledger import Ledger


class ReductionTests(unittest.TestCase):
    def setUp(self):
        db = Ledger()
        self.addCleanup(db.close)
        self.engine = Engine(db)
        self.problem = {
            "kind": "prove",
            "variables": ["x", "y"],
            "assume": [["x", ">=", "0"], ["y", ">=", "0"], ["x+y", "<=", "1"]],
            "show": ["x**2+y**2", "<=", "x+y"],
        }

    def test_positive_products(self):
        t = self.problem
        r = self.engine.solve(t)
        self.assertTrue(replay(t, r)["value"])
        r["proof"]["certificate"]["products"][0]["weight"] = "-1"
        with self.assertRaises(WorkerError):
            replay(t, r)

    def test_equality_requires_both_directions(self):
        t = dict(self.problem, assume=[["x", "=", "2*y"]], show=["x+y", "=", "3*y"])
        r = self.engine.solve(t)
        self.assertTrue(replay(t, r)["value"])
        self.assertEqual(len(r["proof"]["certificate"]["children"]), 2)

    def test_vacuity(self):
        t = dict(self.problem, assume=[["x", ">=", "5"], ["x", "<=", "2"]])
        self.assertTrue(self.engine.solve(t)["result"]["vacuous"])

    def test_strict_boundary(self):
        t = dict(self.problem, show=["x+y", "<", "1"])
        self.assertFalse(self.engine.solve(t)["result"]["value"])
        t["show"][1] = "<="
        self.assertTrue(self.engine.solve(t)["result"]["value"])

    def test_unbounded_counterexample(self):
        t = dict(self.problem, assume=[["x", ">=", "0"]], show=["x", "<", "1000"])
        result = self.engine.solve(t)["result"]
        self.assertFalse(result["value"])
        self.assertGreater(int(result["point"][0]), 1000)

    def test_unsupported_strict_assumption(self):
        t = dict(self.problem, assume=[["x", ">", "0"]])
        self.assertEqual(self.engine.solve(t)["status"], "unknown")
