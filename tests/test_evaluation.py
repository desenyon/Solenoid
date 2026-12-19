import unittest

from solenoid.data import digest
from solenoid.evaluation import compare, scorecard


def report(rows):
    families = {}
    for family in {row["family"] for row in rows}:
        families[family] = scorecard([row for row in rows if row["family"] == family])
    return {
        "schema": 1,
        "policy": "test",
        **scorecard(rows),
        "families": families,
        "rows": rows,
    }


def row(
    identifier,
    verdict,
    credits,
    elapsed,
    status=None,
    family="test",
    challenge=None,
    expected=None,
):
    status = status or ("checked" if verdict in ("pass", "wrong") else verdict)
    return {
        "id": identifier,
        "verdict": verdict,
        "status": status,
        "family": family,
        "challenge": challenge or digest(["task", identifier]),
        "expected": expected or digest(["expected", identifier]),
        "credits": credits,
        "elapsed_ms": elapsed,
    }


class ComparisonTests(unittest.TestCase):
    def test_paired_comparison_preserves_evidence_grades(self):
        baseline = report(
            [
                row("a", "pass", 4, 100, "checked"),
                row("b", "unknown", 2, 100, "unknown"),
            ]
        )
        candidate = report(
            [
                row("a", "wrong", 1, 50, "checked"),
                row("b", "pass", 1, 50, "interpreted"),
            ]
        )
        result = compare(baseline, candidate)
        self.assertEqual(result["paired"]["wins"], 1)
        self.assertEqual(result["paired"]["losses"], 1)
        self.assertEqual(result["paired"]["new_solves"], ["b"])
        self.assertEqual(result["paired"]["regressions"], ["a"])
        self.assertEqual(result["baseline"]["checked"], 1)
        self.assertEqual(result["candidate"]["checked"], 0)
        self.assertEqual(result["candidate"]["interpreted"], 1)
        self.assertEqual(result["accuracy_delta"], "0")
        self.assertEqual(result["credit_speedup"], "3")
        self.assertEqual(result["time_speedup"], "2")
        self.assertEqual(result["combined_yield_ratio"], "3")
        self.assertEqual(result["checked_yield_ratio"], "0")
        self.assertIsNone(result["interpreted_yield_ratio"])

    def test_mismatched_or_duplicate_tasks_are_rejected(self):
        baseline = report([row("a", "pass", 1, 1)])
        with self.assertRaisesRegex(ValueError, "task IDs differ"):
            compare(baseline, report([row("b", "pass", 1, 1)]))
        duplicate = report([row("a", "pass", 1, 1)] * 2)
        with self.assertRaises(ValueError):
            compare(duplicate, baseline)
        changed_family = report([row("a", "pass", 1, 1, family="changed")])
        with self.assertRaisesRegex(ValueError, "families differ"):
            compare(baseline, changed_family)
        changed_task = report([row("a", "pass", 1, 1, challenge="0" * 64)])
        with self.assertRaisesRegex(ValueError, "challenges differ"):
            compare(baseline, changed_task)
        changed_label = report([row("a", "pass", 1, 1, expected="0" * 64)])
        with self.assertRaisesRegex(ValueError, "labels differ"):
            compare(baseline, changed_label)

    def test_impossible_statuses_and_dishonest_aggregates_are_rejected(self):
        for status, verdict in [
            ("unknown", "pass"),
            ("checked", "unknown"),
            ("interpreted", "local-only"),
            ("local-only", "pass"),
        ]:
            with self.subTest(status=status, verdict=verdict):
                bad = report([row("a", verdict, 1, 1, status=status)])
                with self.assertRaisesRegex(ValueError, "inconsistent"):
                    compare(bad, bad)
        baseline = report([row("a", "pass", 1, 1)])
        for field in ("passed", "credits", "elapsed_ms", "unresolved"):
            with self.subTest(field=field):
                bad = dict(baseline)
                bad[field] += 1
                with self.assertRaisesRegex(ValueError, "aggregate mismatch"):
                    compare(bad, baseline)
        missing_status = report([row("a", "pass", 1, 1)])
        del missing_status["rows"][0]["status"]
        with self.assertRaises(ValueError):
            compare(missing_status, baseline)
