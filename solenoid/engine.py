"""Budgeted search with shared Boolean obligations and checked artifact reuse."""

from http.client import HTTPException
from time import monotonic

from .data import digest, dump, load, require
from .isolation import WorkerError, call
from .ledger import VERSION
from .reduce import derive
from .registry import ACTIONS, LOGIC, compose


def grade(result):
    return {
        "formal": "checked",
        "exact": "checked",
        "local-only": "local-only",
        "interpreted": "interpreted",
    }[result["grade"]]


def replay(task, report, seconds=60):
    require(digest(task) == report["challenge"], "challenge changed")
    require(
        report["status"] in ("checked", "local-only", "interpreted"),
        "no completed proof",
    )
    checked = call("verify", task, seconds, proof=report["proof"])
    require(dump(checked) == dump(report["result"]), "replayed result differs")
    require(
        grade(checked) == report["status"],
        "incorrect grade",
    )
    return checked


def basis_key(t):
    return digest(["lp-support", t["A"], t["c"]])


class Engine:
    def __init__(self, ledger, model=None, policy="adaptive"):
        self.ledger = ledger
        self.model = model
        require(policy in ("adaptive", "fixed", "model"), "bad policy")
        require(
            policy != "model" or model is not None,
            "model baseline requires a loopback model",
        )
        self.policy = policy

    def solve(self, task, credits=40, seconds=60):
        require(type(seconds) is int and 0 < seconds <= 3600, "invalid time limit")
        task = load(dump(task))
        start = monotonic()
        self.deadline = start + seconds
        self.run = self.ledger.begin(task, credits)
        self.memo = {}
        self.issues = []
        self.stats = self.ledger.stats() if self.policy == "adaptive" else {}
        outcome = None
        try:
            call("validate", task, min(6, self.remaining()))
            candidate = self.visit(task)
            if candidate is not None and task["kind"] in (*LOGIC, "prove"):
                # Reconstruct every reduction against the original root before release.
                proof, result = candidate
                verified = call("verify", task, self.remaining(), proof=proof)
                require(dump(verified) == dump(result), "composition mismatch")
            outcome = candidate
        except (WorkerError, ValueError) as error:
            self.issues.append(str(error))
        state = self.ledger.snapshot(self.run)
        report = {
            "run": self.run,
            "challenge": digest(task),
            "version": VERSION,
            "policy": self.policy,
            "credits": state["spent"],
            "cap": credits,
            "elapsed_ms": round((monotonic() - start) * 1000),
            "status": "unknown",
            "diagnostics": self.issues[:20],
        }
        if outcome is not None:
            proof, result = outcome
            report.update(
                status=grade(result),
                proof=proof,
                result=result,
            )
        self.ledger.finish(self.run, report)
        return report

    def remaining(self):
        return self.deadline - monotonic()

    def visit(self, t):
        key = self.ledger.put(t)
        if key in self.memo:
            return self.memo[key]
        if self.remaining() <= 0:
            self.issues.append("deadline exhausted")
            return None
        if t["kind"] == "prove":
            child = call("lower", t, min(6, self.remaining()))
            pair = self.visit(child)
            found = derive(child, *pair) if pair else None
        elif t["kind"] in LOGIC:
            found = self.join(t)
        else:
            found = self.search(t, key)
        self.memo[key] = found
        return found

    def join(self, t):
        parts = {}
        results = {}
        claims = t["claims"]
        if self.policy == "adaptive":
            claims = sorted(claims, key=self.minimum)
        for child in claims:
            pair = self.visit(child)
            if pair is None:
                continue
            key = digest(child)
            parts[key], results[key] = pair
            decision = compose(t, results)
            if decision is not None:
                if results[key]["value"] is (t["kind"] == "any"):
                    # Keep only the decisive branch, even if an earlier child was local-only.
                    parts = {key: parts[key]}
                    decision = compose(t, {key: results[key]})
                return {"children": parts}, decision
        return None

    def minimum(self, t):
        if t["kind"] == "prove":
            return 3
        if t["kind"] in LOGIC:
            return min(self.minimum(child) for child in t["claims"])
        if self.ledger.lookup(digest(t)):
            return 1
        return min(cost for _, cost, _ in ACTIONS[t["kind"]]) + 1

    def routes(self, t, key):
        if self.policy == "adaptive" and (artifact := self.ledger.lookup(key)):
            yield "cache", 0, artifact
        actions = [(name, cost, None) for name, cost, _ in ACTIONS[t["kind"]]]
        if self.policy == "adaptive":

            def score(entry):
                name, cost, _ = entry
                n, wins = self.stats.get(name, (0, 0))
                # Smoothed action success per credit. Descriptive, not a causal estimator.
                return (wins + 2) / (n + 4) / (cost + 1)

            actions.sort(key=score, reverse=True)
            if t["kind"] == "lp" and (basis := self.ledger.lookup(basis_key(t))):
                actions.insert(0, ("reuse", 1, basis))
            # Avoid probes which would make a more complete route unaffordable.
            fallback = {"clique": "branch", "lp": "simplex"}.get(t["kind"])
            if fallback:
                needed = next(cost + 1 for name, cost, _ in actions if name == fallback)
                remaining = self.ledger.remaining(self.run)
                if remaining >= needed:
                    actions = [
                        a
                        for a in actions
                        if a[0] == fallback or remaining - a[1] >= needed
                    ]
        if self.policy != "model":
            yield from actions
        if self.model is not None:
            yield "model", 8, None
            if getattr(self.model, "repair", True):
                yield "repair", 8, None

    def search(self, t, key):
        seen = set()
        feedback = None
        for action, cost, artifact in self.routes(t, key):
            if self.remaining() <= 0:
                self.issues.append("deadline exhausted")
                break
            ticket = self.ledger.reserve(self.run, key, action, cost + 1)
            if ticket is None:
                self.issues.append(f"{action}: insufficient credits")
                continue
            start = monotonic()
            detail = {}
            status = "failed"
            charged = None
            proof = None
            try:
                if action == "cache":
                    proof = self.ledger.get(artifact)
                elif action == "reuse":
                    detail["source"] = artifact
                    proof = call(
                        "reuse",
                        t,
                        min(5, self.remaining()),
                        prior=self.ledger.get(artifact),
                    )
                elif action in ("model", "repair"):
                    raw, meta = self.model.propose(
                        t, feedback, min(30, self.remaining())
                    )
                    detail.update(meta)
                    proof = load(raw)
                else:
                    proof = call(action, t, min(10, self.remaining()))
                if proof is None:
                    status = "no_candidate"
                    charged = cost
                    continue
                candidate = self.ledger.put(proof)
                detail["candidate"] = candidate
                if candidate in seen:
                    status = "duplicate"
                    charged = cost
                    continue
                seen.add(candidate)
                result = call("verify", t, self.remaining(), proof=proof)
                detail["result"] = result
                status = grade(result)
                if status == "checked" and self.policy == "adaptive":
                    self.ledger.save(key, proof)
                    if t["kind"] == "lp" and proof["case"] == "optimal":
                        self.ledger.save(basis_key(t), proof)
                return proof, result
            except (
                WorkerError,
                ValueError,
                TypeError,
                KeyError,
                IndexError,
                OSError,
                ArithmeticError,
                RecursionError,
                HTTPException,
                AttributeError,
            ) as exc:
                detail["error"] = str(exc)[:800]
                self.issues.append(f"{action}: {exc}"[:850])
                feedback = {
                    "previous": dump(proof)[:1500],
                    "diagnostic": detail["error"],
                }
            finally:
                self.ledger.settle(
                    ticket, status, round((monotonic() - start) * 1000), detail, charged
                )
        if not self.issues:
            self.issues.append("no route produced a certificate")
        return None
