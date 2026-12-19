"""Optional loopback chat adapter. Only propose JSON certificates."""

from http.client import HTTPConnection

from .data import LIMIT, dump, require
from .prompts import EXPRESSION, PLAN, equation

SHAPES = {
    "integer": '{"weights":[s,t]} for gcd/lcm/mod_inverse, {"divisor":d} for prime/composite (null if none), {"quotient":q,"remainder":r} for remainder, {"value":"x","modulus":"m"} or {"inconsistent":true} for crt, {"sign":±1,"factors":[[p,e],...]} or {"zero":true} for factor, otherwise {"value":"n"}',
    "calculate": '{"value":"rational"}',
    "system": '{"point":[...],"weights":[...]} feasible assignment and row weights isolating the requested variable',
    "products": '{"point":[...],"products":[{"weight":"1","factors":[0,1]}]} positive weighted products of slacks b-Ax with zero-based indices. Include a feasible point. For a negative witness send just point.',
    "bound": '{"case":"optimal","x":[...],"y":[...]} for max c.x, Ax <= b, free x, nonnegative dual y',
    "sum": '{"ascending":[0,...]} coefficients of sum from 1 to n in ascending powers',
    "integral": '{"ascending":[0,...]} coefficients of antiderivative in ascending powers',
    "derivative": '{"ascending":[0,...]} coefficients of the derivative in ascending powers',
    "determinant": '{"value":"rational"}',
    "inverse": '{"matrix":[[...],...]} or {"nullspace":[...]} for a singular matrix',
    "matrix_solve": '{"point":[...],"nullspace":[[...],...]} or {"contradiction":[row weights]}',
    "rank": '{"value":integer}',
    "interval": '{"interval":["lower","upper"]}',
    "interval_expression": '{"interval":["lower","upper"]}',
    "probability": '{"event_weight":"rational","total_weight":"1"}',
    "expectation": '{"weighted":[...]} products of weights and values',
    "variance": '{"mean":"rational","second_moment":"rational"}',
    "identity": '{"normalize":true} or {"point":[...]} refuting the identity',
    "polynomial_gcd": '{"gcd":[...],"s":[...],"t":[...]} with gcd=s*lhs+t*rhs',
    "squarefree": '{"scale":"rational","factors":[{"coefficients":[...],"multiplicity":1}]}',
    "rational_roots": '{"roots":[...]} sorted and complete, or {"zero":true} for the zero polynomial',
    "sos": '{"squares":[{"base":"x-y","weight":"1/2"}]} or {"point":[...]} where polynomial is negative',
    "nonnegative": '{"negative":"1/2"} where the ratio is negative',
    "lp": '{"case":"optimal","x":[...],"y":[...]} for max c.x, Ax <= b, free x, nonnegative dual y',
    "strict_lp": '{"case":"feasible","x":[...],"margin":"positive"} or {"case":"infeasible","certificate":LP certificate for the margin task}',
    "lean": '{"tactic":"omega"} or grind, simp, auto',
    "clique": '{"clique":[...],"bound":{"colors":[[...],...]}} with independent color classes',
    "independent_set": "same certificate as clique, but for the complement graph",
    "vertex_cover": "maximum independent-set certificate for the complement graph",
    "roots": '{"intervals":[["-1","1"]]} sorted disjoint open intervals each isolating one real root',
}


class LocalChat:
    def __init__(self, model, port):
        self.model = model
        self.port = port

    def propose(self, task, feedback, timeout):
        prompt = (
            "Return a single JSON certificate with no markdown. Use exact integers or rational strings. "
            "Use * and ** for products and powers. Never emit executable code. Format: "
            + SHAPES.get(task["kind"], "")
        )
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": dump({"challenge": task, "feedback": feedback}),
                },
            ],
            "max_tokens": 1024,
            "temperature": 0,
        }
        if task["kind"] == "question":
            body["messages"] = [
                {"role": "system", "content": EXPRESSION},
                {"role": "user", "content": task["text"]},
            ]
            body["max_tokens"] = 64
            if feedback:
                body["messages"][0]["content"] = PLAN
                body["max_tokens"] = 128
        conn = HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            conn.request(
                "POST",
                "/v1/chat/completions",
                dump(body),
                {"Content-Type": "application/json"},
            )
            response = conn.getresponse()
            require(response.status == 200, f"local model HTTP {response.status}")
            import json

            raw = response.read(LIMIT + 1)
            require(len(raw) <= LIMIT)
            reply = json.loads(raw)
            usage = reply.get("usage") or {}
            require(type(usage) is dict, "invalid model usage")
            counts = {}
            for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
                value = usage.get(key)
                if value is not None:
                    require(
                        type(value) is int and 0 <= value <= 10**12,
                        "invalid model token usage",
                    )
                    counts[key] = value
            if (
                "total_tokens" not in counts
                and {"prompt_tokens", "completion_tokens"} <= counts.keys()
            ):
                counts["total_tokens"] = (
                    counts["prompt_tokens"] + counts["completion_tokens"]
                )
            text = reply["choices"][0]["message"]["content"]
            if task["kind"] == "question":
                text = dump({"plan": text} if feedback else equation(text))
            return text, {
                "model": self.model,
                "usage": counts,
                "request_bytes": len(dump(body)),
            }
        finally:
            conn.close()


class LocalMLX:
    """Single-question MLX adapter. Batch benchmarks retain the prefix across questions."""

    repair = True

    def __init__(self, path):
        self.path = path

    def propose(self, task, feedback, timeout):
        import subprocess
        import sys

        from .data import load

        require(task["kind"] == "question", "MLX translation supports questions only")
        try:
            run = subprocess.run(
                [sys.executable, "-m", "solenoid.apple"],
                input=dump(
                    {
                        "path": self.path,
                        "question": task["text"],
                        "repair": feedback is not None,
                    }
                ),
                text=True,
                capture_output=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise TimeoutError("MLX time limit") from None
        require(run.returncode == 0, run.stderr[-400:])
        proof, usage = load(run.stdout)
        return dump(proof), {"model": self.path, "usage": usage}
