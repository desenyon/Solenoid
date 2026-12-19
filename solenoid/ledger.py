"""Persistent work accounting, content addressing and split-scoped retrieval."""

import sqlite3
import sys
from pathlib import Path
from uuid import uuid4

from .data import digest, dump, load, require

VERSION = digest(
    [sys.version, *[f.read_text() for f in sorted(Path(__file__).parent.glob("*.py"))]]
)


class Ledger:
    def __init__(self, path=":memory:", scope="default"):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.scope = scope
        self.db = sqlite3.connect(path, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS objects(id TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, scope TEXT, version TEXT,
            root TEXT, cap INTEGER, spent INTEGER DEFAULT 0, held INTEGER DEFAULT 0,
            status TEXT DEFAULT 'started', result TEXT, started TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,run TEXT,goal TEXT,
            action TEXT, reserved INTEGER, charged INTEGER, status TEXT, ms INTEGER, detail TEXT);
        CREATE INDEX IF NOT EXISTS by_run ON attempts(run);
        CREATE TABLE IF NOT EXISTS cache(scope TEXT,version TEXT,goal TEXT,artifact TEXT,
            PRIMARY KEY(scope,version,goal));
        """)

    def put(self, obj):
        key = digest(obj)
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO objects VALUES (?,?)", (key, dump(obj))
            )
        return key

    def get(self, key):
        row = self.db.execute("SELECT body FROM objects WHERE id=?", (key,)).fetchone()
        require(row is not None, "missing artifact")
        data = load(row[0])
        require(digest(data) == key, "corrupt artifact")
        return data

    def begin(self, task, cap):
        require(type(cap) is int and 0 <= cap <= 10**9, "invalid work cap")
        run = uuid4().hex
        key = self.put(task)
        with self.db:
            self.db.execute(
                "INSERT INTO runs(id,scope,version,root,cap) VALUES(?,?,?,?,?)",
                (run, self.scope, VERSION, key, cap),
            )
        return run

    def reserve(self, run, goal, action, amount):
        require(type(amount) is int and amount >= 0)
        with self.db:
            changed = self.db.execute(
                """UPDATE runs SET held=held+?
                WHERE id=? AND spent+held+?<=cap AND status='started'""",
                (amount, run, amount),
            )
            if not changed.rowcount:
                return None
            return self.db.execute(
                """INSERT INTO attempts(run,goal,action,reserved,status)
                    VALUES(?,?,?,?,'pending')""",
                (run, goal, action, amount),
            ).lastrowid

    def settle(self, ticket, status, ms, detail, charged=None):
        require(status != "pending")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute(
                "SELECT * FROM attempts WHERE id=? AND status='pending'", (ticket,)
            ).fetchone()
            require(row is not None, "unknown or already settled ticket")
            # Missing usage and interrupted work consume the full reservation.
            actual = row["reserved"] if charged is None else charged
            require(
                type(actual) is int and 0 <= actual <= row["reserved"],
                "invalid settlement",
            )
            self.db.execute(
                "UPDATE runs SET held=held-?,spent=spent+? WHERE id=?",
                (row["reserved"], actual, row["run"]),
            )
            self.db.execute(
                "UPDATE attempts SET charged=?,status=?,ms=?,detail=? WHERE id=?",
                (actual, status, ms, dump(detail), ticket),
            )

    def remaining(self, run):
        return self.db.execute(
            "SELECT cap-spent-held FROM runs WHERE id=?", (run,)
        ).fetchone()[0]

    def snapshot(self, run):
        row = self.db.execute(
            "SELECT * FROM runs WHERE id=? AND scope=?", (run, self.scope)
        ).fetchone()
        require(row is not None, "unknown run")
        attempts = [
            dict(a)
            for a in self.db.execute(
                "SELECT * FROM attempts WHERE run=? ORDER BY id", (run,)
            )
        ]
        for item in attempts:
            if item["detail"]:
                item["detail"] = load(item["detail"])
        return {**dict(row), "attempts": attempts}

    def finish(self, run, report):
        key = self.put(report)
        with self.db:
            updated = self.db.execute(
                "UPDATE runs SET result=?,status=? WHERE id=? AND held=0 AND status='started'",
                (key, report["status"], run),
            )
            require(updated.rowcount, "pending or closed run")

    def save(self, goal, proof):
        key = self.put(proof)
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO cache VALUES(?,?,?,?)",
                (self.scope, VERSION, goal, key),
            )

    def lookup(self, goal):
        row = self.db.execute(
            "SELECT artifact FROM cache WHERE scope=? AND version=? AND goal=?",
            (self.scope, VERSION, goal),
        ).fetchone()
        return row[0] if row else None

    def stats(self):
        return {
            r[0]: (r[1], r[2])
            for r in self.db.execute(
                """
            SELECT action,COUNT(*),SUM(a.status='checked') FROM attempts a JOIN runs r ON a.run=r.id
            WHERE r.scope=? AND r.version=? AND a.status!='pending' GROUP BY action""",
                (self.scope, VERSION),
            )
        }

    def close(self):
        self.db.close()
