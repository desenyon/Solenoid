import unittest
from copy import deepcopy

from solenoid import language, numeric
from solenoid.cli import benchmark
from solenoid.data import digest
from solenoid.engine import Engine, replay
from solenoid.isolation import WorkerError
from solenoid.ledger import Ledger
from solenoid.prompts import equation

IDENTITY = {"kind": "identity", "variables": ["x"], "lhs": "x+x", "rhs": "2*x"}


class InterpretedAnswerTests(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.addCleanup(self.ledger.close)
        self.engine = Engine(self.ledger)

    def test_rules_grade_replay_and_cache_boundary(self):
        task = {"kind": "question", "text": "What is 2 + 3 * 4?"}
        report = self.engine.solve(task)
        self.assertEqual(report["status"], "interpreted")
        self.assertEqual(report["result"]["value"], "14")
        self.assertEqual(replay(task, report)["value"], "14")
        self.assertIsNone(self.ledger.lookup(digest(task)))

        changed = deepcopy(report)
        changed["proof"]["certificate"]["value"] = "15"
        with self.assertRaises((ValueError, WorkerError)):
            replay(task, changed)

    def test_changed_rule_interpretation_is_rejected(self):
        task = {"kind": "question", "text": "What is 2 + 2?"}
        proof = language.propose(task)
        proof["task"]["expression"] = "5"
        with self.assertRaisesRegex(ValueError, "changed interpretation"):
            language.check(task, proof)

    def test_model_expression_ignores_claimed_answer(self):
        task = {"kind": "question", "text": "What is six times seven?"}
        proof = equation("6 * 7 = 999")
        result = language.check(task, proof)
        self.assertEqual(result["grade"], "interpreted")
        self.assertEqual(result["value"], "42")
        self.assertEqual(result["source"], "model")
        with self.assertRaisesRegex(ValueError, "needs a calculation"):
            language.check(task, equation("42"))

    def test_named_steps_replay_dependencies(self):
        task = {"kind": "question", "text": "A factory packing question"}
        plan = (
            "cartons = 12 * 3\n"
            "items_per_carton = 5\n"
            "answer = cartons * items_per_carton"
        )
        result = language.check(task, {"plan": plan})
        self.assertEqual(result["value"], "180")
        self.assertEqual(
            [step["name"] for step in result["steps"]],
            [
                "cartons",
                "items_per_carton",
                "answer",
            ],
        )
        self.assertEqual(
            language.check(task, {"plan": "answer = 19 + 8"})["value"], "27"
        )

    def test_named_steps_reject_bad_dependencies_and_answer_leakage(self):
        plans = [
            "answer = total + 1",
            "answer = later + 1\nlater = 2",
            "total = 2 + 3\nanswer = total",
            "first = 1 + 1\nunused = 2 + 2\nanswer = first + 3",
            "answer = 40 + 2\nextra = 1 + 1",
            "total = 2 + 3\ntotal = 4 + 5\nanswer = total + 1",
            "answer = 42",
            "answer = 40 + 2 = 42",
        ]
        task = {"kind": "question", "text": "A word problem"}
        for plan in plans:
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                language.check(task, {"plan": plan})

    def test_underdetermined_and_contradictory_systems(self):
        for text, expected in [
            ("Solve x + y = 3 for x.", "underdetermined"),
            ("Solve x = 1, x = 2 for x.", "inconsistent"),
        ]:
            with self.subTest(text=text):
                task = {"kind": "question", "text": text}
                report = self.engine.solve(task)
                self.assertEqual(report["status"], "interpreted")
                self.assertEqual(replay(task, report)["value"], expected)

    def test_benchmark_validates_all_ids_before_work(self):
        class UnusedEngine:
            policy = "fixed"

            def solve(self, *args):
                raise AssertionError("solver called during invalid benchmark")

        case = {"id": "same", "task": IDENTITY, "expected": True}
        with self.assertRaisesRegex(ValueError, "duplicate task ID"):
            benchmark(UnusedEngine(), [case, case], 40, 60)

    def test_integer_factorization_question(self):
        task = {"kind": "question", "text": "Factor 360"}
        report = self.engine.solve(task)
        self.assertEqual(report["status"], "interpreted")
        self.assertEqual(
            replay(task, report)["value"],
            {"sign": 1, "factors": [[2, 3], [3, 2], [5, 1]]},
        )

    def test_polynomial_derivative_question(self):
        task = {"kind": "question", "text": "What is the derivative of x**3 + 2*x?"}
        report = self.engine.solve(task)
        self.assertEqual(report["status"], "interpreted")
        self.assertEqual(replay(task, report)["value"], ["2", "0", "3"])

    def test_ambiguous_quantity_selection_abstains(self):
        questions = [
            "Sam has 8 apples. He buys 3 oranges. How many apples does Sam have now?",
            "Alice has 12 red marbles and 7 blue marbles. How many marbles does Alice have altogether?",
            "A box contains 6 pens and 4 pencils. How many items are in the box?",
        ]
        for text in questions:
            with self.subTest(text=text):
                self.assertIsNone(language.translate(text))

    def test_comparison_direction_and_unit_guards(self):
        ambiguous = [
            "John has 5 apples. Mary has 3 apples. How many more apples does Mary have than John?",
            "Sam had 10 apples. He bought 2 oranges and ate 3 apples. How many apples does Sam still have?",
            "There are 4 boxes with 12 pens each. How many pens are in each box?",
            "There are 6 boxes with 3 pens each. How many boxes are there?",
        ]
        for text in ambiguous:
            with self.subTest(text=text):
                self.assertIsNone(language.translate(text))
        mapped = language.translate(
            "John has 5 apples. Mary has 3 apples. How many more apples does John have than Mary?"
        )
        self.assertEqual(mapped[0]["expression"], "5-3")

    def test_benchmark_scores_interpreted_answers_separately(self):
        cases = [
            {"id": "exact", "task": IDENTITY, "expected": True},
            {
                "id": "interpreted correct",
                "task": {"kind": "question", "text": "What is 2 + 2?"},
                "expected": "4",
            },
            {
                "id": "interpreted wrong",
                "task": {"kind": "question", "text": "What is 2 + 2?"},
                "expected": "5",
            },
            {
                "id": "unknown",
                "task": {"kind": "question", "text": "Tell me a story."},
                "expected": "unknown",
            },
        ]
        result = benchmark(self.engine, cases, 40, 60)
        self.assertEqual(result["passed"], 1)
        self.assertEqual(result["wrong"], 0)
        self.assertEqual(result["interpreted_passed"], 1)
        self.assertEqual(result["interpreted_wrong"], 1)
        self.assertEqual(result["families"]["identity"]["passed"], 1)
        self.assertEqual(result["families"]["question"]["assigned"], 3)
        self.assertEqual(result["families"]["question"]["unresolved"], 1)
        self.assertEqual(
            [(row["status"], row["verdict"]) for row in result["rows"]],
            [
                ("checked", "pass"),
                ("interpreted", "pass"),
                ("interpreted", "wrong"),
                ("unknown", "unknown"),
            ],
        )


class ArithmeticValidationTests(unittest.TestCase):
    def test_malformed_expressions_are_validation_errors(self):
        expressions = [
            "",
            "2+",
            "1.2.3",
            "()",
            "1/0",
            "2**-1",
            "2**41",
            "2;3",
            "__import__('os')",
        ]
        for expression in expressions:
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                numeric.calculation(expression)

    def test_exact_arithmetic(self):
        value, steps = numeric.calculation("2**3 + 0.25 / 0.5")
        self.assertEqual(str(value), "17/2")
        self.assertEqual(len(steps), 3)
