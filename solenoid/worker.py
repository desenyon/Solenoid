"""Strict data worker. Requests never contain executable solver or checker code."""

import resource
import sys

from . import registry
from .data import LIMIT, dump, load, require


def handle(request):
    t = request["task"]
    op = request["op"]
    if op == "validate":
        registry.validate(t)
        return True
    if op == "verify":
        registry.validate(t)
        return registry.check(t, request["proof"])
    if op == "lower":
        return registry.reduce.lower(t)
    if op == "reuse":
        return registry.linear.reuse(t, request["prior"])
    for action, _, propose in registry.ACTIONS[t["kind"]]:
        if op == action:
            return propose(t)
    raise ValueError("unknown action")


def process(raw):
    try:
        result = dump({"ok": handle(load(raw))})
        require(len(result) <= LIMIT // 2, "worker result too large")
    except Exception as exc:  # noqa: BLE001 - worker boundary returns failures as data
        result = dump({"error": str(exc)[:800] or type(exc).__name__})
    return result


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (30, 31))
    resource.setrlimit(resource.RLIMIT_FSIZE, (64 << 20, 64 << 20))
    if sys.platform == "linux":
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    # EOF closes a fresh one-shot worker; a pool sends the next independent request.
    for raw in sys.stdin.buffer:
        print(process(raw), flush=True)
