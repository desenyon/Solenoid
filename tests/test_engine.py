import http.server
import json
import sqlite3
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from solenoid.data import digest, dump
from solenoid.engine import Engine, replay
from solenoid.features import signature
from solenoid.isolation import WorkerError, call
from solenoid.ledger import VERSION, Ledger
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
        retry = self.engine.solve(IDENTITY, credits=1)
        self.assertEqual(retry["status"], "unknown")
        retry = self.engine.solve(IDENTITY, credits=1)
        self.assertNotIn("cache", retry["diagnostics"][0])
        recovered = self.engine.solve(IDENTITY, credits=2)
        self.assertTrue(recovered["result"]["value"])
        self.assertEqual(
            self.ledger.snapshot(recovered["run"])["attempts"][0]["action"],
            "normalize",
        )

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

    def test_failed_probe_cannot_starve_complete_fallback(self):
        task = {
            "kind": "clique",
            "vertices": 5,
            "edges": [[i, (i + 1) % 5] for i in range(5)],
        }

        def fail_color(op, *args, **kwargs):
            if op == "color":
                raise WorkerError("injected color failure")
            return call(op, *args, **kwargs)

        with patch("solenoid.engine.call", fail_color):
            report = self.engine.solve(task, 7)
        self.assertEqual(report["status"], "checked")
        self.assertEqual(report["result"]["value"], 2)
        self.assertEqual(
            [a["action"] for a in self.ledger.snapshot(report["run"])["attempts"]],
            ["branch"],
        )

    def test_contextual_action_learning(self):
        first = {"kind": "sos", "variables": ["x", "y"], "polynomial": "(x-y)**4"}
        second = {
            "kind": "sos",
            "variables": ["x", "y"],
            "polynomial": "(3*x-3*y)**4",
        }
        cold = self.engine.solve(first)
        warm = self.engine.solve(second)
        self.assertEqual(cold["status"], "checked")
        self.assertEqual(warm["status"], "checked")
        cold_attempts = self.ledger.snapshot(cold["run"])["attempts"]
        warm_attempts = self.ledger.snapshot(warm["run"])["attempts"]
        self.assertEqual([a["action"] for a in cold_attempts], ["complete", "extract"])
        self.assertEqual([a["action"] for a in warm_attempts], ["extract"])
        self.assertEqual(cold["credits"], 3)
        self.assertEqual(warm["credits"], 2)
        self.assertEqual(cold_attempts[0]["context"], warm_attempts[0]["context"])
        self.assertIn("score", warm_attempts[0]["detail"])
        self.assertTrue(self.ledger.learning()["actions"])
        outcomes = [
            row for row in self.ledger.root_outcomes() if row["run"] == cold["run"]
        ]
        self.assertEqual(len(outcomes), 2)
        self.assertEqual({row["root_status"] for row in outcomes}, {"checked"})
        self.assertEqual({row["root_credits"] for row in outcomes}, {3})

    def test_root_route_template_avoids_known_failed_route(self):
        first = {"kind": "sos", "variables": ["x", "y"], "polynomial": "(x-y)**4"}
        second = {
            "kind": "sos",
            "variables": ["x", "y"],
            "polynomial": "(3*x-3*y)**4",
        }
        cold = self.engine.solve(first)
        context = signature(first)
        self.ledger.db.execute(
            """INSERT INTO route_templates VALUES(?,?,?,?,1,0,2,1)""",
            (self.ledger.scope, VERSION, context, "extract"),
        )
        report = self.engine.solve(second)
        attempts = self.ledger.snapshot(report["run"])["attempts"]
        self.assertEqual([a["action"] for a in attempts], ["complete", "extract"])
        self.assertEqual(attempts[0]["detail"]["route_template"], "complete>extract")
        templates = self.ledger.templates(context)
        self.assertTrue(any(row["route"] == "complete>extract" for row in templates))
        self.assertTrue(self.ledger.failed_route(context, "extract"))
        self.assertEqual(cold["status"], "checked")

    def test_global_learning_updates_within_a_root(self):
        task = {
            "kind": "all",
            "claims": [
                IDENTITY,
                {
                    "kind": "identity",
                    "variables": ["x", "y"],
                    "lhs": "x+y",
                    "rhs": "y+x",
                },
            ],
        }
        report = self.engine.solve(task)
        self.assertEqual(report["status"], "checked")
        attempts = self.ledger.snapshot(report["run"])["attempts"]
        self.assertEqual(attempts[1]["detail"]["global"], [1, 1])

    def test_engine_serializes_overlapping_solves(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            reports = list(pool.map(self.engine.solve, [IDENTITY, FALSE]))
        self.assertEqual({report["status"] for report in reports}, {"checked"})
        self.assertEqual(len({report["run"] for report in reports}), 2)
        self.assertTrue(reports[0]["result"]["value"])
        self.assertFalse(reports[1]["result"]["value"])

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
    def test_legacy_attempts_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.sqlite"
            db = sqlite3.connect(path)
            db.execute(
                """CREATE TABLE attempts(id INTEGER PRIMARY KEY,run TEXT,goal TEXT,
                action TEXT,reserved INTEGER,charged INTEGER,status TEXT,ms INTEGER,detail TEXT)"""
            )
            db.close()
            ledger = Ledger(path)
            try:
                columns = {
                    row[1] for row in ledger.db.execute("PRAGMA table_info(attempts)")
                }
                self.assertIn("context", columns)
            finally:
                ledger.close()

            concurrent = Path(tmp) / "concurrent.sqlite"
            db = sqlite3.connect(concurrent)
            db.execute(
                """CREATE TABLE attempts(id INTEGER PRIMARY KEY,run TEXT,goal TEXT,
                action TEXT,reserved INTEGER,charged INTEGER,status TEXT,ms INTEGER,detail TEXT)"""
            )
            db.close()

            def open_ledger(_):
                local = Ledger(concurrent)
                local.close()

            with ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(open_ledger, range(16)))
            db = sqlite3.connect(concurrent)
            columns = [row[1] for row in db.execute("PRAGMA table_info(attempts)")]
            self.assertEqual(columns.count("context"), 1)
            db.close()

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

    def test_scope_mutation_and_settlement_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.sqlite"
            owner, other = Ledger(path, "owner"), Ledger(path, "other")
            try:
                run = owner.begin(IDENTITY, 5)
                self.assertIsNone(other.reserve(run, digest(IDENTITY), "model", 2))
                ticket = owner.reserve(run, digest(IDENTITY), "model", 2)
                for status, ms in [("unknown", -1), ("nonsense", 0), ("checked", True)]:
                    with (
                        self.subTest(status=status, ms=ms),
                        self.assertRaises(ValueError),
                    ):
                        owner.settle(ticket, status, ms, {})
                with self.assertRaises(ValueError):
                    other.settle(ticket, "failed", 0, {})
                with self.assertRaises(ValueError):
                    other.finish(run, {"status": "unknown"})
                self.assertEqual(owner.snapshot(run)["held"], 2)
            finally:
                owner.close()
                other.close()

    def test_interrupted_reservation_recovery(self):
        ledger = Ledger()
        try:
            run = ledger.begin(IDENTITY, 5)
            ledger.reserve(run, digest(IDENTITY), "model", 3)
            snapshot = ledger.recover(run)
            self.assertEqual(snapshot["held"], 0)
            self.assertEqual(snapshot["spent"], 3)
            self.assertEqual(snapshot["status"], "cancelled")
            self.assertEqual(snapshot["attempts"][0]["status"], "interrupted")
        finally:
            ledger.close()
