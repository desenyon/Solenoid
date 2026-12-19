import unittest
from fractions import Fraction as Q
from random import Random

from solenoid import probability
from solenoid.engine import Engine, replay
from solenoid.ledger import Ledger


class FiniteProbabilityTests(unittest.TestCase):
    def test_exact_enumeration_and_tampering(self):
        rng = Random(19)
        for n in range(1, 20):
            raw = [rng.randint(0, 5) for _ in range(n)]
            if not any(raw):
                raw[0] = 1
            total = sum(raw)
            w = [Q(v, total) for v in raw]
            values = [Q(rng.randint(-5, 8), rng.randint(1, 4)) for _ in range(n)]
            event = [i for i in range(n) if i % 3 == 0]
            ws, vs = list(map(str, w)), list(map(str, values))
            tasks = [
                (
                    {"kind": "probability", "weights": ws, "event": event},
                    sum((w[i] for i in event), Q(0)),
                ),
                (
                    {"kind": "expectation", "weights": ws, "values": vs},
                    sum((a * b for a, b in zip(w, values)), Q(0)),
                ),
            ]
            mean = tasks[1][1]
            second = sum((a * b * b for a, b in zip(w, values)), Q(0))
            tasks.append(
                (
                    {"kind": "variance", "weights": ws, "values": vs},
                    second - mean * mean,
                )
            )
            for task, expected in tasks:
                proposer = getattr(probability, task["kind"])
                checker = getattr(probability, "check_" + task["kind"])
                proof = proposer(task)
                self.assertEqual(checker(task, proof)["value"], str(expected))
                key = next(iter(proof))
                bad = dict(proof)
                bad[key] = "999/7"
                with self.assertRaises(ValueError):
                    checker(task, bad)

    def test_engine_replay_and_invalid_distribution(self):
        task = {
            "kind": "probability",
            "weights": ["1/6"] * 6,
            "event": [0, 2, 4],
        }
        ledger = Ledger()
        self.addCleanup(ledger.close)
        report = Engine(ledger).solve(task)
        self.assertEqual(report["status"], "checked")
        self.assertEqual(replay(task, report)["value"], "1/2")
        with self.assertRaises(ValueError):
            probability.weights(
                {"kind": "probability", "weights": ["1/2"], "event": []}
            )
