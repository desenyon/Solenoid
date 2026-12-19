"""One request per process. Never accept executable solver or checker code."""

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


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (30, 31))
    resource.setrlimit(resource.RLIMIT_FSIZE, (64 << 20, 64 << 20))
    if sys.platform == "linux":
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    try:
        result = dump({"ok": handle(load(sys.stdin.buffer.read(LIMIT + 1)))})
        require(len(result) <= LIMIT // 2, "worker result too large")
    except Exception as exc:  # noqa: BLE001 - worker boundary returns failures as data
        result = dump({"error": str(exc)[:800] or type(exc).__name__})
    print(result, flush=True)
