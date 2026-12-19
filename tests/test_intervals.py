import unittest

from solenoid import intervals
from solenoid.engine import Engine, replay
from solenoid.ledger import Ledger


class IntervalTests(unittest.TestCase):
    def test_exact_interval_operations(self):
        cases = [
            ("add", [1, 2], [3, 5], ["4", "7"]),
            ("subtract", [1, 2], [3, 5], ["-4", "-1"]),
            ("multiply", [-2, 3], [-4, 5], ["-12", "15"]),
            ("divide", [-2, 3], [2, 4], ["-1", "3/2"]),
            ("divide", [2, 4], [-4, -2], ["-2", "-1/2"]),
        ]
        for operation, left, right, expected in cases:
            task = {
                "kind": "interval",
                "operation": operation,
                "left": left,
                "right": right,
            }
            proof = intervals.solve(task)
            self.assertEqual(intervals.check(task, proof)["value"], expected)
            with self.assertRaises(ValueError):
                intervals.check(task, {"interval": [0, 0]})
        with self.assertRaisesRegex(ValueError, "contains zero"):
            intervals.parse(
                {
                    "kind": "interval",
                    "operation": "divide",
                    "left": [1, 2],
                    "right": [-1, 1],
                }
            )

    def test_interval_expression_tree(self):
        task = {
            "kind": "interval_expression",
            "expression": "(x+2)**2/y",
            "intervals": {"x": ["-1", "2"], "y": ["2", "4"]},
        }
        proof = intervals.solve_expression(task)
        self.assertEqual(intervals.check_expression(task, proof)["value"], ["1/4", "8"])
        with self.assertRaises(ValueError):
            intervals.check_expression(task, {"interval": [0, 0]})
        task["intervals"]["y"] = [-1, 1]
        with self.assertRaisesRegex(ValueError, "contains zero"):
            intervals.solve_expression(task)

    def test_engine_replay(self):
        task = {
            "kind": "interval",
            "operation": "multiply",
            "left": ["-2", "3"],
            "right": ["-4", "5"],
        }
        ledger = Ledger()
        self.addCleanup(ledger.close)
        report = Engine(ledger).solve(task)
        self.assertEqual(report["status"], "checked")
        self.assertEqual(replay(task, report)["value"], ["-12", "15"])
