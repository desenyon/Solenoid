import unittest
from itertools import permutations
from random import Random

from solenoid import matrix
from solenoid.engine import Engine, replay
from solenoid.ledger import Ledger


def oracle(A):
    n = len(A)
    return sum(
        (-1) ** sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n))
        * __import__("math").prod(A[i][p[i]] for i in range(n))
        for p in permutations(range(n))
    )


class MatrixTests(unittest.TestCase):
    def test_determinants_and_inverses_against_permutations(self):
        rng = Random(81)
        for n in range(1, 6):
            for _ in range(12):
                A = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(n)]
                task = {"kind": "determinant", "A": A}
                expected = oracle(A)
                self.assertEqual(matrix.determinant_value(A), expected)
                certificate = matrix.determinant(task)
                self.assertEqual(
                    matrix.check_determinant(task, certificate)["value"], str(expected)
                )
                with self.assertRaises(ValueError):
                    matrix.check_determinant(task, {"value": str(expected + 1)})

                inverse_task = {"kind": "inverse", "A": A}
                certificate = matrix.inverse(inverse_task)
                result = matrix.check_inverse(inverse_task, certificate)
                if expected:
                    self.assertEqual(result["value"], certificate["matrix"])
                else:
                    self.assertEqual(result["value"], "singular")

    def test_general_solve_and_rank(self):
        cases = [
            ([[1, 1], [1, -1]], [3, 1], {"point": ["2", "1"], "nullspace": []}, 2),
            ([[1, 1]], [3], {"point": ["3", "0"], "nullspace": [["-1", "1"]]}, 1),
            ([[1, 2], [2, 4]], [3, 7], "inconsistent", 1),
            (
                [[0, 0], [0, 0]],
                [0, 0],
                {
                    "point": ["0", "0"],
                    "nullspace": [["1", "0"], ["0", "1"]],
                },
                0,
            ),
        ]
        for A, b, expected, expected_rank in cases:
            task = {"kind": "matrix_solve", "A": A, "b": b}
            proof = matrix.matrix_solve(task)
            self.assertEqual(matrix.check_matrix_solve(task, proof)["value"], expected)
            rank_task = {"kind": "rank", "A": A}
            self.assertEqual(
                matrix.check_rank(rank_task, matrix.rank(rank_task))["value"],
                expected_rank,
            )

    def test_engine_replay(self):
        ledger = Ledger()
        self.addCleanup(ledger.close)
        engine = Engine(ledger)
        for task in (
            {"kind": "determinant", "A": [[2, 1], [1, 3]]},
            {"kind": "inverse", "A": [[2, 1], [1, 3]]},
            {"kind": "inverse", "A": [[1, 2], [2, 4]]},
            {"kind": "matrix_solve", "A": [[1, 1]], "b": [3]},
            {"kind": "rank", "A": [[1, 2], [2, 4]]},
        ):
            with self.subTest(task=task):
                report = engine.solve(task)
                self.assertEqual(report["status"], "checked")
                replay(task, report)
