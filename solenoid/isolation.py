"""Stateless worker calls with strict data, wall deadlines and optional process reuse."""

import atexit
import os
import select
import signal
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from .data import LIMIT, dump, load, require

ROOT = Path(__file__).resolve().parent.parent
BOOT = f"import sys; sys.path.insert(0,{str(ROOT)!r}); from solenoid.worker import main; main()"


class WorkerError(Exception):
    pass


def spawn(cwd, env):
    return subprocess.Popen(
        [sys.executable, "-I", "-S", "-c", BOOT],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
        cwd=cwd,
        env=env,
    )


def fresh_call(op, task, timeout=10, **kwargs):
    if timeout <= 0:
        raise WorkerError("deadline exhausted")
    raw = dump({"op": op, "task": task, **kwargs}).encode()
    require(len(raw) <= LIMIT, "request too large")
    with (
        tempfile.TemporaryDirectory() as tmp,
        spawn(
            tmp, {"PATH": "/usr/bin:/bin", "HOME": str(Path.home()), "TMPDIR": tmp}
        ) as p,
    ):
        try:
            out, stderr = p.communicate(raw + b"\n", timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.communicate()
            raise WorkerError("deadline exhausted") from None
    if p.returncode:
        raise WorkerError(f"worker exit {p.returncode}: {stderr[-200:]!r}")
    reply = load(out)
    if "error" in reply:
        raise WorkerError(reply["error"])
    return reply["ok"]


class PersistentWorker:
    """One reusable interpreter; every request is independent bounded JSON data."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.process = spawn(
            self.tmp.name,
            {
                "PATH": "/usr/bin:/bin",
                "HOME": str(Path.home()),
                "TMPDIR": self.tmp.name,
            },
        )
        self.requests = 0

    def close(self):
        if self.process.poll() is None:
            try:
                os.killpg(self.process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.process.communicate()
        self.tmp.cleanup()

    def call(self, raw, timeout):
        if self.process.poll() is not None or self.requests >= 500:
            self.close()
            self.__init__()
        try:
            self.process.stdin.write(raw + b"\n")
            self.process.stdin.flush()
            ready, _, _ = select.select([self.process.stdout], [], [], timeout)
            if not ready:
                raise WorkerError("deadline exhausted")
            out = self.process.stdout.readline()
            if not out:
                raise WorkerError("worker closed without a response")
            self.requests += 1
            return out
        except (OSError, BrokenPipeError, WorkerError):
            self.close()
            self.__init__()
            raise


_pool = None
_pool_lock = threading.Lock()


def pooled_call(raw, timeout):
    global _pool
    with _pool_lock:
        if _pool is None:
            _pool = PersistentWorker()
        try:
            out = _pool.call(raw, timeout)
        except WorkerError:
            raise
        except (OSError, ValueError) as exc:
            raise WorkerError(str(exc)) from None
    reply = load(out)
    if "error" in reply:
        raise WorkerError(reply["error"])
    return reply["ok"]


def close_pool():
    global _pool
    with _pool_lock:
        if _pool is not None:
            _pool.close()
            _pool = None


def call(op, task, timeout=10, **kwargs):
    if timeout <= 0:
        raise WorkerError("deadline exhausted")
    raw = dump({"op": op, "task": task, **kwargs}).encode()
    require(len(raw) <= LIMIT, "request too large")
    if os.environ.get("SOLENOID_FRESH_WORKER") == "1":
        return fresh_call(op, task, timeout, **kwargs)
    return pooled_call(raw, timeout)


atexit.register(close_pool)
