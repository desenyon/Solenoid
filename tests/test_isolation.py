import unittest
from unittest.mock import patch

from solenoid import isolation
from solenoid.isolation import WorkerError, call

IDENTITY = {"kind": "identity", "variables": ["x"], "lhs": "x+x", "rhs": "2*x"}


class WorkerTests(unittest.TestCase):
    def setUp(self):
        isolation.close_pool()
        self.addCleanup(isolation.close_pool)

    def test_persistent_worker_reuse_and_stateless_results(self):
        with patch("solenoid.isolation.spawn", wraps=isolation.spawn) as spawn:
            for _ in range(3):
                result = call("verify", IDENTITY, proof={"normalize": True})
                self.assertTrue(result["value"])
            self.assertEqual(spawn.call_count, 1)

    def test_timeout_kills_and_next_call_recovers(self):
        with self.assertRaises(WorkerError):
            call("verify", IDENTITY, timeout=0.000001, proof={"normalize": True})
        result = call("verify", IDENTITY, proof={"normalize": True})
        self.assertTrue(result["value"])

    def test_fresh_process_mode(self):
        result = isolation.fresh_call("verify", IDENTITY, proof={"normalize": True})
        self.assertTrue(result["value"])
