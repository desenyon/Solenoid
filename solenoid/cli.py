"""CLI for solving, checking, replaying and comparing fixed challenge sets."""

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

from .data import LIMIT, digest, dump, fields, load, require, time_limit
from .engine import Engine, replay
from .evaluation import compare
from .isolation import WorkerError, call
from .ledger import Ledger
from .model import LocalChat, LocalMLX


def read(name):
    if name == "-":
        return load(sys.stdin.buffer.read(LIMIT + 1))
    with Path(name).open("rb") as f:
        return load(f.read(LIMIT + 1))


def benchmark(engine, cases, credits, seconds):
    require(type(cases) is list and 0 < len(cases) <= 1000, "expected 1..1000 tasks")
    rows = []
    seen = set()
    prepared = []
    for case in cases:
        fields(
            case,
            *(
                ("id", "task", "expected", "family")
                if "family" in case
                else ("id", "task", "expected")
            ),
        )
        task = case["task"]
        family = case.get(
            "family", task.get("kind", "unknown") if type(task) is dict else "unknown"
        )
        require(
            type(case["id"]) is str and case["id"] and type(family) is str and family,
            "invalid task ID or family",
        )
        require(case["id"] not in seen, "duplicate task ID")
        seen.add(case["id"])
        prepared.append((case, task, family))
    for case, task, family in prepared:
        result = engine.solve(task, credits, seconds)
        status = result["status"]
        verdict = status
        if status in ("checked", "interpreted"):
            value = result["result"]["value"]
            verdict = "pass" if dump(value) == dump(case["expected"]) else "wrong"
        rows.append(
            {
                "id": case["id"],
                "family": family,
                "challenge": digest(task),
                "expected": digest(case["expected"]),
                "status": status,
                "verdict": verdict,
                **{k: result[k] for k in ("run", "credits", "elapsed_ms")},
            }
        )

    def scorecard(group):
        def count(status, verdict):
            return sum(r["status"] == status and r["verdict"] == verdict for r in group)

        return {
            "passed": count("checked", "pass"),
            "assigned": len(group),
            "credits": sum(r["credits"] for r in group),
            "wrong": count("checked", "wrong"),
            "interpreted_passed": count("interpreted", "pass"),
            "interpreted_wrong": count("interpreted", "wrong"),
            "local_only": sum(r["status"] == "local-only" for r in group),
            "unresolved": sum(r["verdict"] not in ("pass", "wrong") for r in group),
            "elapsed_ms": sum(r["elapsed_ms"] for r in group),
        }

    output = {"schema": 1, "policy": engine.policy, **scorecard(rows), "rows": rows}
    output["families"] = {
        family: scorecard([r for r in rows if r["family"] == family])
        for family in sorted({r["family"] for r in rows})
    }
    return output


def claim(goal, given):
    def relation(expr):
        pieces = re.split(r"(<=|>=|=|<|>)", expr)
        require(len(pieces) == 3, "expected one comparison per expression")
        return [part.strip() for part in pieces]

    variables = sorted(set(re.findall("[a-z]", " ".join([goal, *given])))) or ["x"]
    return {
        "kind": "prove",
        "variables": variables,
        "assume": [relation(c) for c in given],
        "show": relation(goal),
    }


def main():
    p = argparse.ArgumentParser(prog="solenoid", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for cmd in (
        "ask",
        "prove",
        "solve",
        "check",
        "replay",
        "bench",
        "compare",
        "trace",
        "report",
        "recover",
        "stats",
    ):
        s = sub.add_parser(cmd)
        if cmd in (
            "ask",
            "prove",
            "solve",
            "bench",
            "trace",
            "report",
            "recover",
            "stats",
        ):
            s.add_argument("--db", default=".solenoid/history.sqlite")
            s.add_argument("--scope", default="default")
        if cmd == "compare":
            s.add_argument("baseline", help="baseline benchmark JSON")
            s.add_argument("candidate", help="candidate benchmark JSON")
            continue
        if cmd == "stats":
            continue
        if cmd in ("trace", "report", "recover"):
            s.add_argument("run")
            continue
        if cmd == "ask":
            s.add_argument("text", help="English math question")
        elif cmd == "prove":
            s.add_argument("goal", help="single comparison over real variables")
            s.add_argument(
                "--given",
                action="append",
                default=[],
                help="one linear assumption, repeat as needed",
            )
        else:
            s.add_argument("file", help="JSON path or - for stdin")
        s.add_argument("--seconds", type=int, default=60)
        if cmd in ("ask", "prove", "solve", "bench"):
            s.add_argument("--credits", type=int, default=40)
            s.add_argument(
                "--policy", choices=["fixed", "adaptive", "model"], default="adaptive"
            )
            backend = s.add_mutually_exclusive_group()
            backend.add_argument("--model", help="optional local chat model name")
            backend.add_argument(
                "--mlx", help="optional local MLX model folder for English questions"
            )
            s.add_argument("--port", type=int, default=8080)
        else:
            s.add_argument(
                "evidence", help="raw proof for check, full report for replay"
            )
    args = p.parse_args()
    ledger = None
    try:
        rc = 0
        if args.cmd == "compare":
            output = compare(read(args.baseline), read(args.candidate))
        elif args.cmd in ("replay", "check"):
            time_limit(args.seconds)
            task = read(args.file)
            proof = read(args.evidence)
            output = (
                replay(task, proof, args.seconds)
                if args.cmd == "replay"
                else call("verify", task, args.seconds, proof=proof)
            )
        else:
            ledger = Ledger(args.db, args.scope)
            if args.cmd == "stats":
                output = ledger.learning()
            elif args.cmd == "recover":
                output = ledger.recover(args.run)
            elif args.cmd in ("trace", "report"):
                output = ledger.snapshot(args.run)
                if args.cmd == "report":
                    output = ledger.get(output["result"])
            else:
                model = (
                    LocalMLX(args.mlx)
                    if args.mlx
                    else LocalChat(args.model, args.port)
                    if args.model
                    else None
                )
                engine = Engine(ledger, model, args.policy)
                task = (
                    {"kind": "question", "text": args.text}
                    if args.cmd == "ask"
                    else claim(args.goal, args.given)
                    if args.cmd == "prove"
                    else read(args.file)
                )
                if args.cmd in ("ask", "solve", "prove"):
                    call("validate", task, min(6, args.seconds))
                    output = engine.solve(task, args.credits, args.seconds)
                    rc = int(output["status"] == "unknown")
                else:
                    output = benchmark(engine, task, args.credits, args.seconds)
                    matched = output["passed"] + output["interpreted_passed"]
                    rc = int(matched < output["assigned"])
        print(json.dumps(output, indent=2))
        return rc
    except (
        WorkerError,
        ValueError,
        TypeError,
        KeyError,
        OSError,
        sqlite3.Error,
        RecursionError,
    ) as exc:
        print(dump({"error": str(exc)}), file=sys.stderr)
        return 2
    finally:
        if ledger:
            ledger.close()
