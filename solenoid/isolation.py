"""Send data to fresh isolated Python interpreters with a wall clock deadline."""

import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from .data import LIMIT, dump, load, require

ROOT = Path(__file__).resolve().parent.parent
BOOT = f"import sys; sys.path.insert(0,{str(ROOT)!r}); from solenoid.worker import main; main()"


class WorkerError(Exception):
    pass


def call(op, task, timeout=10, **kwargs):
    if timeout <= 0:
        raise WorkerError("deadline exhausted")
    raw = dump({"op": op, "task": task, **kwargs}).encode()
    require(len(raw) <= LIMIT, "request too large")
    with (
        tempfile.TemporaryDirectory() as tmp,
        subprocess.Popen(
            [sys.executable, "-I", "-S", "-c", BOOT],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
            cwd=tmp,
            env={"PATH": "/usr/bin:/bin", "HOME": str(Path.home()), "TMPDIR": tmp},
        ) as p,
    ):
        try:
            out, stderr = p.communicate(raw, timeout=timeout)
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
