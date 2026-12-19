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
        self.db = sqlite3.connect(path, timeout=10, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS objects(id TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, scope TEXT, version TEXT,
            root TEXT, cap INTEGER, spent INTEGER DEFAULT 0, held INTEGER DEFAULT 0,
            status TEXT DEFAULT 'started', result TEXT, started TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,run TEXT,goal TEXT,
            action TEXT, context TEXT NOT NULL DEFAULT '', reserved INTEGER,
            charged INTEGER, status TEXT, ms INTEGER, detail TEXT);
        CREATE INDEX IF NOT EXISTS by_run ON attempts(run);
        CREATE TABLE IF NOT EXISTS cache(scope TEXT,version TEXT,goal TEXT,artifact TEXT,
            PRIMARY KEY(scope,version,goal));
        CREATE TABLE IF NOT EXISTS route_outcomes(attempt INTEGER PRIMARY KEY,
            scope TEXT,version TEXT,context TEXT,action TEXT,root_status TEXT,
            root_credits INTEGER,root_ms INTEGER);
        CREATE INDEX IF NOT EXISTS by_root_outcome
            ON route_outcomes(scope,version,context,action);
        CREATE TABLE IF NOT EXISTS route_templates(scope TEXT,version TEXT,
            context TEXT,route TEXT,roots INTEGER,checked INTEGER,
            credits INTEGER,ms INTEGER,PRIMARY KEY(scope,version,context,route));
        """)
        # Serialize schema changes, then recheck: another opener may have migrated first.
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            columns = {row[1] for row in self.db.execute("PRAGMA table_info(attempts)")}
            if "context" not in columns:
                self.db.execute(
                    "ALTER TABLE attempts ADD COLUMN context TEXT NOT NULL DEFAULT ''"
                )
            self.db.execute(
                "CREATE INDEX IF NOT EXISTS by_context ON attempts(context, action)"
            )
            self.db.execute("PRAGMA user_version=4")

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

    def reserve(self, run, goal, action, amount, context=""):
        require(type(amount) is int and amount >= 0)
        require(type(context) is str and len(context) <= 200, "invalid task context")
        with self.db:
            changed = self.db.execute(
                """UPDATE runs SET held=held+?
                WHERE id=? AND scope=? AND spent+held+?<=cap AND status='started'""",
                (amount, run, self.scope, amount),
            )
            if not changed.rowcount:
                return None
            return self.db.execute(
                """INSERT INTO attempts(run,goal,action,context,reserved,status)
                    VALUES(?,?,?,?,?,'pending')""",
                (run, goal, action, context, amount),
            ).lastrowid

    def settle(self, ticket, status, ms, detail, charged=None):
        allowed = {
            "failed",
            "no_candidate",
            "duplicate",
            "checked",
            "interpreted",
            "local-only",
            "interrupted",
            "cancelled",
            "unknown",
        }
        require(status in allowed, "invalid attempt status")
        require(type(ms) is int and 0 <= ms <= 10**12, "invalid attempt timing")
        require(type(detail) is dict, "invalid attempt detail")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute(
                """SELECT a.* FROM attempts a JOIN runs r ON a.run=r.id
                WHERE a.id=? AND a.status='pending' AND r.scope=?""",
                (ticket, self.scope),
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
        row = self.db.execute(
            "SELECT cap-spent-held FROM runs WHERE id=? AND scope=?",
            (run, self.scope),
        ).fetchone()
        require(row is not None, "unknown run")
        return row[0]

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
                """UPDATE runs SET result=?,status=?
                WHERE id=? AND scope=? AND held=0 AND status='started'""",
                (key, report["status"], run, self.scope),
            )
            require(updated.rowcount, "pending or closed run")
            attempts = self.db.execute(
                "SELECT id,context,action FROM attempts WHERE run=?", (run,)
            )
            self.db.executemany(
                """INSERT OR REPLACE INTO route_outcomes VALUES(?,?,?,?,?,?,?,?)""",
                [
                    (
                        item["id"],
                        self.scope,
                        VERSION,
                        item["context"],
                        item["action"],
                        report["status"],
                        report["credits"],
                        report["elapsed_ms"],
                    )
                    for item in attempts
                ],
            )
            sequence = list(
                self.db.execute(
                    "SELECT context,action FROM attempts WHERE run=? ORDER BY id",
                    (run,),
                )
            )
            contexts = {}
            for item in sequence:
                contexts.setdefault(item["context"], []).append(item["action"])
            for context, actions in contexts.items():
                route = ">".join(actions)
                self.db.execute(
                    """INSERT INTO route_templates VALUES(?,?,?,?,1,?,?,?)
                    ON CONFLICT(scope,version,context,route) DO UPDATE SET
                    roots=roots+1,checked=checked+excluded.checked,
                    credits=credits+excluded.credits,ms=ms+excluded.ms""",
                    (
                        self.scope,
                        VERSION,
                        context,
                        route,
                        int(report["status"] == "checked"),
                        report["credits"],
                        report["elapsed_ms"],
                    ),
                )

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

    def evict(self, goal, artifact):
        """Quarantine a failed cache candidate by removing only that exact mapping."""
        with self.db:
            self.db.execute(
                "DELETE FROM cache WHERE scope=? AND version=? AND goal=? AND artifact=?",
                (self.scope, VERSION, goal, artifact),
            )

    def recover(self, run):
        """Charge and close interrupted reservations; never turn them into evidence."""
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute(
                "SELECT * FROM runs WHERE id=? AND scope=? AND status='started'",
                (run, self.scope),
            ).fetchone()
            require(row is not None, "unknown or closed run")
            pending = list(
                self.db.execute(
                    "SELECT * FROM attempts WHERE run=? AND status='pending'", (run,)
                )
            )
            charged = sum(item["reserved"] for item in pending)
            for item in pending:
                self.db.execute(
                    """UPDATE attempts SET charged=reserved,status='interrupted',ms=0,
                    detail=? WHERE id=?""",
                    (dump({"error": "interrupted reservation"}), item["id"]),
                )
            self.db.execute(
                """UPDATE runs SET held=0,spent=spent+?,status='cancelled'
                WHERE id=?""",
                (charged, run),
            )
        return self.snapshot(run)

    def stats(self, context=None):
        clause = "AND a.context=?" if context is not None else ""
        params = (
            (self.scope, VERSION, context)
            if context is not None
            else (self.scope, VERSION)
        )
        return {
            r[0]: (r[1], r[2])
            for r in self.db.execute(
                f"""
            SELECT action,COUNT(*),SUM(a.status='checked')
            FROM attempts a JOIN runs r ON a.run=r.id
            WHERE r.scope=? AND r.version=? AND a.status!='pending' {clause}
            GROUP BY action""",
                params,
            )
        }

    def templates(self, context):
        """Return whole-route observations, best accepted average cost first."""
        rows = self.db.execute(
            """SELECT route,roots,checked,credits,ms FROM route_templates
            WHERE scope=? AND version=? AND context=? AND checked>0
            ORDER BY CAST(checked AS REAL)/roots DESC,
                CAST(credits AS REAL)/roots ASC,route""",
            (self.scope, VERSION, context),
        )
        return [dict(row) for row in rows]

    def failed_route(self, context, route):
        row = self.db.execute(
            """SELECT roots,checked FROM route_templates
            WHERE scope=? AND version=? AND context=? AND route=?""",
            (self.scope, VERSION, context, route),
        ).fetchone()
        return row is not None and row["checked"] < row["roots"]

    def root_outcomes(self):
        """Join attempts to final root outcomes; this is observational, not causal."""
        rows = self.db.execute(
            """SELECT o.*,a.status AS attempt_status,a.run FROM route_outcomes o
            JOIN attempts a ON a.id=o.attempt
            WHERE o.scope=? AND o.version=? ORDER BY o.attempt""",
            (self.scope, VERSION),
        )
        return [dict(row) for row in rows]

    def learning(self):
        """Expose aggregated routing experience without benchmark labels or proof bodies."""
        rows = self.db.execute(
            """
            SELECT a.context,a.action,COUNT(*) AS attempts,
                SUM(a.status='checked') AS checked,
                SUM(a.status IN ('checked','interpreted','local-only')) AS completed,
                SUM(a.charged) AS credits,ROUND(AVG(a.ms),1) AS mean_ms
            FROM attempts a JOIN runs r ON a.run=r.id
            WHERE r.scope=? AND r.version=? AND a.status!='pending'
            GROUP BY a.context,a.action ORDER BY a.context,a.action""",
            (self.scope, VERSION),
        )
        return {
            "scope": self.scope,
            "version": VERSION,
            "actions": [dict(r) for r in rows],
            "root_outcomes": self.root_outcomes(),
        }

    def close(self):
        self.db.close()
