import http.server
import json
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from solenoid.data import digest, dump
from solenoid.engine import Engine, replay
from solenoid.isolation import WorkerError, call
from solenoid.ledger import Ledger
from solenoid.model import LocalChat

IDENTITY = {"kind": "identity", "variables": ["x"], "lhs": "x+x", "rhs": "2*x"}
FALSE = dict(IDENTITY, rhs="x")
LP = {"kind": "lp", "A": [[2, 1], [1, 2], [1, 0]], "b": [4, 4, 5], "c": [1, 1]}


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.addCleanup(self.ledger.close)
        self.engine = Engine(self.ledger)

    def test_round_trip(self):
        r = self.engine.solve(FALSE)
        self.assertFalse(replay(FALSE, r)["value"])
        with self.assertRaises(ValueError):
            replay(IDENTITY, r)
        with self.assertRaises(ValueError):
            replay(FALSE, dict(r, result={"grade": "exact", "value": True}))
        self.assertEqual(self.ledger.get(self.ledger.snapshot(r["run"])["result"]), r)

    def test_graph(self):
        t = {"kind": "all", "claims": [IDENTITY, IDENTITY]}
        r = self.engine.solve(t, credits=2)
        self.assertTrue(replay(t, r)["value"])
        self.assertEqual(len(r["proof"]["children"]), 1)
        with self.assertRaises(WorkerError):
            call("verify", t, proof={"children": {}})
        t = {
            "kind": "all",
            "claims": [
                FALSE,
                {"kind": "sos", "variables": ["x"], "polynomial": "x**2"},
            ],
        }
        r = self.engine.solve(t, credits=2)
        self.assertFalse(replay(t, r)["value"])
        self.assertEqual(r["credits"], 2)

    def test_unknown_does_not_become_false(self):
        t = {
            "kind": "any",
            "claims": [
                FALSE,
                {"kind": "nonnegative", "numerator": "1", "denominator": "1"},
            ],
        }
        self.assertEqual(self.engine.solve(t, credits=2)["status"], "unknown")
        self.assertEqual(self.engine.solve(IDENTITY, credits=0)["status"], "unknown")

    def test_cache_replay_and_corruption(self):
        r = self.engine.solve(IDENTITY)
        self.assertEqual(self.engine.solve(IDENTITY, credits=1)["credits"], 1)
        self.ledger.save(r["challenge"], {"point": [1]})
        self.assertEqual(self.engine.solve(IDENTITY, credits=1)["status"], "unknown")
        self.assertTrue(self.engine.solve(IDENTITY)["result"]["value"])

    def test_basis_transfer_and_fallback(self):
        self.engine.solve(LP)
        nearby = dict(LP, b=[4, 5, 5])
        r = self.engine.solve(nearby, credits=2)
        self.assertEqual(replay(nearby, r)["value"], "3")
        outside = dict(LP, b=[4, 4, 0])
        r = self.engine.solve(outside)
        self.assertEqual(replay(outside, r)["value"], "2")
        self.assertEqual(
            [a["action"] for a in self.ledger.snapshot(r["run"])["attempts"]],
            ["reuse", "simplex"],
        )

    def test_preserve_budget_for_complete_route(self):
        t = {
            "kind": "clique",
            "vertices": 5,
            "edges": [[i, (i + 1) % 5] for i in range(5)],
        }
        self.assertEqual(
            Engine(self.ledger, policy="fixed").solve(t, 6)["status"], "unknown"
        )
        self.assertEqual(self.engine.solve(t, 6)["result"]["value"], 2)
        self.engine.solve(LP)
        outside = dict(LP, b=[4, 4, 0])
        self.assertEqual(self.engine.solve(outside, 4)["result"]["value"], "2")

    def test_reduction_checked_at_root(self):
        t = {
            "kind": "prove",
            "variables": ["x"],
            "assume": [],
            "show": ["x", "=", "x+1"],
        }

        def bad_reducer(op, *args, **kwargs):
            if op == "lower":
                return IDENTITY
            return call(op, *args, **kwargs)

        with patch("solenoid.engine.call", bad_reducer):
            r = self.engine.solve(t)
        self.assertEqual(r["status"], "unknown")
        self.assertIn("changed reduction", r["diagnostics"][0])

    def test_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "store.sqlite"
            first, second = Ledger(path, "dev"), Ledger(path, "held-out")
            try:
                Engine(first).solve(IDENTITY)
                self.assertIsNone(second.lookup(digest(IDENTITY)))
                self.assertEqual(second.stats(), {})
            finally:
                first.close()
                second.close()

    def test_timeout_and_checker_outage(self):
        with self.assertRaises(WorkerError):
            call("verify", IDENTITY, timeout=0.000001, proof={"normalize": True})

        def flaky(op, *args, **kwargs):
            if op == "verify":
                raise WorkerError("no checker")
            return call(op, *args, **kwargs)

        with patch("solenoid.engine.call", flaky):
            r = self.engine.solve(IDENTITY)
        self.assertEqual(r["status"], "unknown")
        self.assertEqual(r["credits"], 2)
        self.assertIsNone(self.ledger.lookup(digest(IDENTITY)))

    @unittest.skipIf(sys.platform == "linux", "Linux may support strict mode")
    def test_no_downgrade(self):
        t = {
            "kind": "lean",
            "variables": ["x"],
            "assume": [],
            "show": ["x", "=", "x"],
            "profile": "strict",
        }
        r = self.engine.solve(t)
        self.assertEqual(r["status"], "unknown")
        self.assertIn("Linux", r["diagnostics"][0])

    def test_mock_chat_repair(self):
        requests = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append(
                    json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                )
                proof = {"point": [0]} if len(requests) == 1 else {"normalize": True}
                body = dump(
                    {
                        "choices": [{"message": {"content": dump(proof)}}],
                        "usage": {"completion_tokens": 7},
                    }
                )
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body.encode())

            def log_message(self, *args):
                pass

        with http.server.HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                model = LocalChat("test", server.server_port)
                r = Engine(self.ledger, model, "model").solve(IDENTITY, credits=18)
                self.assertTrue(replay(IDENTITY, r)["value"])
                self.assertEqual(r["credits"], 18)
                self.assertIn("diagnostic", requests[1]["messages"][1]["content"])
                self.assertEqual(
                    self.ledger.snapshot(r["run"])["attempts"][0]["detail"]["usage"][
                        "completion_tokens"
                    ],
                    7,
                )
                Engine(self.ledger, model).solve(IDENTITY)
                self.assertEqual(len(requests), 2)
            finally:
                server.shutdown()
                thread.join()


class AccountingTests(unittest.TestCase):
    def test_atomic_reservations(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.sqlite"
            db = Ledger(path)
            run = db.begin(IDENTITY, 10)

            def reserve(_):
                local = Ledger(path)
                try:
                    return local.reserve(run, digest(IDENTITY), "model", 3)
                finally:
                    local.close()

            with ThreadPoolExecutor(max_workers=8) as pool:
                ids = [i for i in pool.map(reserve, range(12)) if i is not None]
            self.assertEqual(len(ids), 3)
            self.assertEqual(db.snapshot(run)["held"], 9)
            db.settle(ids[0], "cancelled", 10, {}, charged=1)
            db.settle(ids[1], "unknown", 5, {})
            db.settle(ids[2], "failed", 1, {})
            self.assertEqual(db.snapshot(run)["spent"], 7)
            with self.assertRaises(ValueError):
                db.settle(ids[2], "retry", 1, {})
            self.assertEqual(db.snapshot(run)["held"], 0)
            db.close()
