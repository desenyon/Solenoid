import os
import unittest

from solenoid import lean
from solenoid.engine import Engine
from solenoid.ledger import Ledger

TASK = {
    "kind": "lean",
    "variables": ["x"],
    "assume": [["x", ">=", "4"]],
    "show": ["x+2", ">", "3"],
    "profile": "local",
}


class LeanTests(unittest.TestCase):
    def test_no_source_input(self):
        with self.assertRaises(ValueError):
            lean.statement(dict(TASK, show=["x", "=", "x\naxiom y : False"]))
        with self.assertRaises(ValueError):
            lean.check(TASK, {"tactic": "sorry"})

    @unittest.skipUnless(
        os.environ.get("SOLENOID_LEAN"), "opt-in comparator integration"
    )
    def test_comparator(self):
        strict = os.environ["SOLENOID_LEAN"] == "strict"
        ledger = Ledger()
        self.addCleanup(ledger.close)
        t = dict(TASK, profile="strict" if strict else "local")
        result = Engine(ledger).solve(t, seconds=120)
        self.assertEqual(
            result["status"], "checked" if strict else "local-only", result
        )
        if not strict:
            self.assertIsNone(ledger.lookup(result["challenge"]))
        target = lean.statement(t)
        changed = lean.statement(dict(t, show=["x", "=", "x"]))
        with self.assertRaisesRegex(
            ValueError, "statement do not match|statement.*match"
        ):
            lean.compare(target, changed + "rfl", strict)
        with self.assertRaisesRegex(ValueError, "axiom|sorryAx"):
            lean.compare(target, target + "sorry", strict)
