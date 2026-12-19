"""Budgeted search with shared Boolean obligations and checked artifact reuse."""

from fractions import Fraction as Q
from http.client import HTTPException
from threading import Lock
from time import monotonic

from .data import digest, dump, load, require, time_limit
from .features import signature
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
    time_limit(seconds)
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
        self._lock = Lock()

    def solve(self, task, credits=40, seconds=60):
        # Per-run fields and SQLite connections are deliberately serialized.
        with self._lock:
            return self._solve(task, credits, seconds)

    def _solve(self, task, credits=40, seconds=60):
        time_limit(seconds)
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
        context = signature(t)
        if self.policy == "adaptive" and (artifact := self.ledger.lookup(key)):
            yield "cache", 0, artifact, {"context": context, "route": "exact-task"}
        actions = [(name, cost, None) for name, cost, _ in ACTIONS[t["kind"]]]
        local = self.ledger.stats(context) if self.policy == "adaptive" else {}
        metadata = {}
        if self.policy == "adaptive":
            if t["kind"] == "lp" and (basis := self.ledger.lookup(basis_key(t))):
                actions.append(("reuse", 1, basis))

            def score(entry):
                name, cost, _ = entry
                n, wins = local.get(name, (0, 0))
                total, global_wins = self.stats.get(name, (0, 0))
                # Four pseudo-observations shrink a new context toward global experience.
                prior = Q(global_wins + 2, total + 4)
                rate = (wins + 4 * prior) / (n + 4)
                score = rate / (cost + 1)
                metadata[name] = {
                    "local": [n, wins],
                    "global": [total, global_wins],
                    "score": str(score),
                }
                return score

            actions.sort(key=score, reverse=True)
            templates = self.ledger.templates(context)
            if (
                actions
                and templates
                and self.ledger.failed_route(context, actions[0][0])
            ):
                preferred = templates[0]["route"].split(">")
                actions.sort(
                    key=lambda entry: (
                        preferred.index(entry[0])
                        if entry[0] in preferred
                        else len(preferred)
                    )
                )
                for name, _, _ in actions:
                    metadata[name]["route_template"] = templates[0]["route"]
            # Avoid probes which would make a more complete route unaffordable.
            fallback = {
                "clique": "branch",
                "independent_set": "complement_branch",
                "lp": "simplex",
            }.get(t["kind"])
            if fallback:
                needed = next(cost + 1 for name, cost, _ in actions if name == fallback)
                remaining = self.ledger.remaining(self.run)
                if remaining >= needed:
                    actions = [
                        a
                        for a in actions
                        if a[0] == fallback or remaining - (a[1] + 1) >= needed
                    ]
        if self.policy != "model":
            for name, cost, artifact in actions:
                yield (
                    name,
                    cost,
                    artifact,
                    {
                        "context": context,
                        **metadata.get(name, {}),
                    },
                )
        if self.model is not None:
            yield "model", 8, None, {"context": context}
            if getattr(self.model, "repair", True):
                yield "repair", 8, None, {"context": context}

    def search(self, t, key):
        seen = set()
        feedback = None
        for action, cost, artifact, routing in self.routes(t, key):
            if self.remaining() <= 0:
                self.issues.append("deadline exhausted")
                break
            ticket = self.ledger.reserve(
                self.run, key, action, cost + 1, routing["context"]
            )
            if ticket is None:
                self.issues.append(f"{action}: insufficient credits")
                continue
            start = monotonic()
            detail = routing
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
                    budget = 300 if t["kind"] == "lean" else 10
                    proof = call(action, t, min(budget, self.remaining()))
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
                if action == "cache":
                    self.ledger.evict(key, artifact)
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
                if self.policy == "adaptive":
                    n, wins = self.stats.get(action, (0, 0))
                    self.stats[action] = (n + 1, wins + int(status == "checked"))
        if not self.issues:
            self.issues.append("no route produced a certificate")
        return None
