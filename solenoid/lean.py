"""The only Lean input is a generated integer proposition and a fixed tactic menu."""

import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .algebra import names, parse
from .data import fields, require

PIN = "leanprover--lean4---v4.36.0"
TACTICS = {
    "auto": "first | omega | grind | simp_all | decide",
    "omega": "omega",
    "grind": "grind",
    "simp": "simp_all",
}
CONFIG = {
    "challenge_module": "Challenge",
    "solution_module": "Solution",
    "theorem_names": ["goal"],
    "permitted_axioms": ["propext", "Quot.sound", "Classical.choice"],
}


def statement(t):
    fields(t, "kind", "variables", "assume", "show", "profile")
    vs = names(t["variables"])
    require(t["profile"] in ("local", "strict"), "invalid Lean profile")
    require(type(t["assume"]) is list and len(t["assume"]) <= 24)

    def term(text):
        parse(text, vs)

        def render(e):
            if isinstance(e, ast.Name):
                return "v" + e.id
            if isinstance(e, ast.Constant):
                return f"({e.value} : Int)"
            if isinstance(e, ast.UnaryOp):
                return "(-" + render(e.operand) + ")"
            if isinstance(e.op, ast.Pow):
                return f"({render(e.left)} ^ {e.right.value})"
            require(
                type(e.op) in (ast.Add, ast.Sub, ast.Mult),
                "no division in integer terms",
            )
            op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}[type(e.op)]
            return f"({render(e.left)} {op} {render(e.right)})"

        return render(ast.parse(text.strip(), mode="eval").body)

    def relation(r):
        require(
            type(r) is list
            and len(r) == 3
            and r[1] in ("<", ">", "=", "<=", ">=", "!=")
        )
        return term(r[0]) + " " + ("≠" if r[1] == "!=" else r[1]) + " " + term(r[2])

    binders = " ".join("v" + x for x in vs)
    hypotheses = "".join(f" (h{i} : {relation(r)})" for i, r in enumerate(t["assume"]))
    return f"import Std\nset_option autoImplicit false\ntheorem goal ({binders} : Int){hypotheses} : {relation(t['show'])} := by "


def project(path, challenge, solution):
    (path / "Challenge.lean").write_text(challenge + "sorry\n")
    (path / "Solution.lean").write_text(solution + "\n")
    (path / "lakefile.toml").write_text(
        'name = "Trial"\n[[lean_lib]]\nname = "Challenge"\n[[lean_lib]]\nname = "Solution"\n'
    )
    (path / "comparator.json").write_text(json.dumps(CONFIG))
    (path / "lake-manifest.json").write_text(
        json.dumps(
            {
                "version": "1.3.0",
                "packagesDir": ".lake/packages",
                "packages": [],
                "name": "Trial",
                "lakeDir": ".lake",
                "fixedToolchain": False,
            }
        )
    )


def compare(challenge, solution, strict):
    if strict and sys.platform != "linux":
        raise RuntimeError("strict Comparator needs Linux and bubblewrap")
    tools = Path.home() / ".elan" / "toolchains" / PIN / "bin"
    lake = tools / "lake"
    if not lake.exists():
        raise RuntimeError("missing Lean 4.36.0 toolchain")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        project(root, challenge, solution)
        args = [str(lake), "comparator", "--paranoid"]
        if not strict:
            # Local diagnostics only. No user-supplied Lean, tactic or project files.
            args.append("--inadvisably-no-sandbox")
        env = {
            "PATH": f"{tools}:/usr/bin:/bin:/opt/homebrew/bin",
            "HOME": tmp,
            "TMPDIR": tmp,
        }
        result = subprocess.run(
            args,
            check=False,
            cwd=root,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        if result.returncode:
            raise ValueError("Comparator: " + result.stdout[-600:])
        require("Your solution is okay!" in result.stdout, "missing comparator verdict")


def check(t, proof):
    fields(proof, "tactic")
    tactic = proof["tactic"]
    require(tactic in TACTICS, "unknown tactic")
    target = statement(t)
    strict = t["profile"] == "strict"
    compare(target, target + TACTICS[tactic], strict)
    return {
        "grade": "formal" if strict else "local-only",
        "value": True,
        "toolchain": PIN,
        "source": target + TACTICS[tactic],
        "sandbox": strict,
    }
