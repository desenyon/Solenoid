import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

IDENTITY = {"kind": "identity", "variables": ["x"], "lhs": "x+x", "rhs": "2*x"}


class CLITests(unittest.TestCase):
    def run_cli(self, *args, input=None):
        return subprocess.run(
            [sys.executable, "-m", "solenoid", *map(str, args)],
            capture_output=True,
            text=True,
            input=input,
            check=False,
        )

    def test_solve_exit_codes_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task = root / "task.json"
            report = root / "report.json"
            task.write_text(json.dumps(IDENTITY))
            solved = self.run_cli("solve", task, "--db", ":memory:")
            self.assertEqual(solved.returncode, 0, solved.stderr)
            report.write_text(solved.stdout)
            replayed = self.run_cli("replay", task, report)
            self.assertEqual(replayed.returncode, 0, replayed.stderr)
            self.assertTrue(json.loads(replayed.stdout)["value"])

            task.write_text(json.dumps(dict(IDENTITY, rhs="x")))
            false = self.run_cli("solve", task, "--db", ":memory:")
            self.assertEqual(false.returncode, 0, false.stderr)
            self.assertFalse(json.loads(false.stdout)["result"]["value"])

            task.write_text(json.dumps({"kind": "bogus"}))
            invalid = self.run_cli("solve", task, "--db", ":memory:")
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("unknown task kind", invalid.stderr)

    def test_unresolved_and_time_limit_contracts(self):
        unresolved = self.run_cli("ask", "Tell me a story.", "--db", ":memory:")
        self.assertEqual(unresolved.returncode, 1)
        self.assertEqual(json.loads(unresolved.stdout)["status"], "unknown")
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp) / "task.json"
            task.write_text(json.dumps(IDENTITY))
            for seconds in (0, -1, 3601):
                with self.subTest(seconds=seconds):
                    result = self.run_cli(
                        "check",
                        task,
                        "-",
                        "--seconds",
                        seconds,
                        input=None,
                    )
                    self.assertEqual(result.returncode, 2)

    def test_stats_and_recover_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite"
            task = Path(tmp) / "task.json"
            task.write_text(json.dumps(IDENTITY))
            solved = self.run_cli("solve", task, "--db", db)
            run = json.loads(solved.stdout)["run"]
            stats = self.run_cli("stats", "--db", db)
            self.assertEqual(stats.returncode, 0, stats.stderr)
            payload = json.loads(stats.stdout)
            self.assertEqual(payload["root_outcomes"][0]["run"], run)
            recovered = self.run_cli("recover", run, "--db", db)
            self.assertEqual(recovered.returncode, 2)
