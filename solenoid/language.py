"""Bounded English-to-math translation. Semantic fidelity is never auto-certified."""

import re
from fractions import Fraction as Q

from . import calculus, numeric
from .data import digest, fields, require

SOLVERS = {
    "calculate": (numeric.calc_proof, numeric.check_calc),
    "derivative": (calculus.solve, calculus.check),
    "integer": (numeric.integer, numeric.check_integer),
    "system": (numeric.eliminate, numeric.check_system),
}


def validate(t):
    fields(t, "kind", "text")
    require(
        type(t["text"]) is str and 0 < len(t["text"].strip()) <= 4000,
        "expected question text",
    )


def calc(expr):
    return {"kind": "calculate", "expression": expr}


def integer(op, *args):
    return {"kind": "integer", "operation": op, "args": list(map(int, args))}


def translate(text):
    s = (
        " ".join(text.split())
        .replace("−", "-")
        .replace("×", "*")
        .replace("÷", "/")
        .replace("^", "**")
    )
    s = s.removesuffix("?").removesuffix(".")
    # Keep symbol case intact. Never collapse X and x into the same unknown.
    if m := re.fullmatch(r"(?i:solve) (.+) (?i:for) ([a-z])", s):
        equations = [
            [a.strip() for a in eq.split("=")] for eq in re.split(r",| and |;", m[1])
        ]
        return {
            "kind": "system",
            "variables": sorted(set(re.findall("[a-z]", m[1]))),
            "equations": equations,
            "target": m[2],
        }, "Solve all equations simultaneously over the reals."
    if m := re.fullmatch(
        r"(?i:let) ([a-z])\(([a-z])\)\s*=\s*(.+?)[.,] (?i:determine|give|calculate|evaluate|find|what is) \1\((-?\d+)\)",
        s,
    ):
        require(
            re.fullmatch(r"[0-9*/()+ \-" + m[2] + r"]+", m[3]),
            "unexpected symbol in function",
        )
        return calc(m[3].replace(m[2], f"({m[4]})")), f"Substitute {m[4]} for {m[2]}."
    q = re.sub(
        r"^(?:what is|compute|calculate|determine|evaluate|find|give) (?:the )?(?:value of )?",
        "",
        s.lower(),
    )
    if m := re.fullmatch(r"(?:derivative of|differentiate) (.+)", q):
        return {
            "kind": "derivative",
            "polynomial": m[1],
        }, "Differentiate the polynomial with respect to x."
    if re.fullmatch(r"[0-9.+*/() \-]+", q):
        return calc(q), "Evaluate with exact rational arithmetic."
    if m := re.fullmatch(
        r"(?:gcd|hcf|(?:greatest|highest) common (?:divisor|factor))(?: of |\()(\d+)(?: and |, ?)(\d+)\)?",
        q,
    ):
        return integer("gcd", *m.groups()), "Find the greatest positive common divisor."
    if m := re.fullmatch(
        r"(?:lcm|(?:least|lowest|smallest) common multiple)(?: of |\()(\d+)(?: and |, ?)(\d+)\)?",
        q,
    ):
        return integer("lcm", *m.groups()), "Find the least common multiple."
    if m := re.fullmatch(
        r"(?:least )?common denominator of (-?\d+(?:/\d+)?) and (-?\d+(?:/\d+)?)", q
    ):
        return integer(
            "lcm", Q(m[1]).denominator, Q(m[2]).denominator
        ), "Use the least common denominator of the reduced fractions."
    if m := re.fullmatch(
        r"remainder when (-?\d+) is divided by (\d+)", q
    ) or re.fullmatch(r"(-?\d+) (?:mod|modulo) (\d+)", q):
        return integer(
            "remainder", *m.groups()
        ), "Take the nonnegative Euclidean remainder."
    if m := re.fullmatch(r"is (\d+) (?:a )?(prime|composite)(?: number)?", q):
        return integer(m[2], m[1]), "Test divisibility up to the square root."
    if m := re.fullmatch(r"(\d+) choose (\d+)", q):
        return integer(
            "choose", *m.groups()
        ), "Count unordered selections without repetition."
    if m := re.fullmatch(
        r"how many ways (?:can (?:i|we|you)|are there to) (choose|select|arrange) (\d+) (?:\w+ )?(?:from|out of) (\d+)(?: \w+)?",
        q,
    ):
        return integer(
            "permute" if m[1] == "arrange" else "choose", m[3], m[2]
        ), "Choose distinct elements. Order matters only for arrangements."
    if m := re.fullmatch(r"(?:factor|factorize|factorise) (-?\d+)", q):
        return integer("factor", m[1]), "Factor into verified positive prime powers."
    if m := re.fullmatch(r"(\d+)!", q):
        return integer("factorial", m[1]), "Evaluate the factorial."
    if m := re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:percent|%) of (\d+(?:\.\d+)?)", q):
        return calc(
            f"{m[1]}*{m[2]}/100"
        ), "Convert the percentage to a fraction of 100."
    if m := re.fullmatch(
        r"(sum|difference|product|quotient) of (-?\d+(?:\.\d+)?) and (-?\d+(?:\.\d+)?)",
        q,
    ):
        op = {"sum": "+", "difference": "-", "product": "*", "quotient": "/"}[m[1]]
        return calc(m[2] + op + m[3]), "Combine the numbers in their stated order."
    return story(s.lower())


def story(s):
    """Small quantity rules. Prefer abstention when units or event direction are unclear."""
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s).replace("$", "")
    s = " ".join(s.split())
    pair = re.split(r"\bhow (?:many|much) ", s)
    if len(pair) != 2:
        return None
    body, question = pair
    nums = re.findall(r"\b\d+(?:\.\d+)?\b", body)
    if re.search(r"\d|\b(?:half|twice|double|percent|triple)\b", question) or re.search(
        r"%|\b(?:half|twice|triple|double|percent)\b", body
    ):
        return None
    if len(nums) < 2:
        return None
    if len(nums) == 3 and re.search(
        r"\b(?:still have|have left|left|remaining)\b", question
    ):
        initial = re.search(r"\b\d+(?:\.\d+)? (\w+)", body)
        events = re.findall(
            r"\b(gave|ate|lost|spent|sold|removed|received|bought|added|found) (\d+(?:\.\d+)?) (\w+)",
            body,
        )
        if (
            initial
            and [v for _, v, _ in events] == nums[1:]
            and all(noun == initial[1] for _, _, noun in events)
            and " than " not in body
        ):
            expr = nums[0] + "".join(
                ("+" if verb in ("received", "bought", "added", "found") else "-") + v
                for verb, v, _ in events
            )
            return calc(
                expr
            ), "Track a single inventory through two successive changes."
        if initial and [v for _, v, _ in events] == nums[1:]:
            return None
    if (
        (
            m := re.fullmatch(
                r"(?:\w+ )?(?:has|had|bought|packed) (\d+) (?:bags|packs|boxes|sets|groups) (?:of|with) (\d+) (\w+)(?: each)?\. ?",
                body,
            )
        )
        and question.startswith(m[3] + " ")
        and "left" not in question
    ):
        return calc(
            f"{m[1]}*{m[2]}"
        ), "Multiply the number of groups by the amount per group."
    # Identify the specific noun phrase requested before summing or subtracting quantities.
    subject = re.split(
        r"\b(?:does|did|do|are|were|is|has|will|can|would|had)\b", question
    )[0].strip()
    subject = subject.removeprefix("more ")
    if re.fullmatch(r"[a-z]+(?: [a-z]+){0,3}", subject) and " than " not in question:
        mentions = list(
            re.finditer(
                r"(\d+(?:\.\d+)?) (?:more )?" + re.escape(subject) + r"\b", body
            )
        )
        if (
            len(mentions) == 2
            and (len(nums) == 2 or "of them" not in body)
            and not re.search(r"\b(?:each|per|every|times|some|initially)\b", s)
        ):
            a, b = mentions
            transition = body[a.end() : b.start()]
            if re.search(
                r"\b(?:gave|sold|ate|spent|lost|removed|used|donated|took|put in)\b",
                transition,
            ) and re.search(r"\b(?:left|remain|remaining|still|now|need)\b", question):
                return calc(
                    f"{a[1]}-{b[1]}"
                ), f"Subtract the removed {subject} from the starting quantity."
            if re.search(
                r"\b(?:altogether|in total|together)\b", question
            ) and not re.search(r"\b(?:gave|lost|sold|spent|ate|left|removed)\b", body):
                return calc(f"{a[1]}+{b[1]}"), f"Add the two quantities of {subject}."
    if len(nums) != 2 or re.search(r"\b(?:one more|another|additional|less than)\b", s):
        return None
    a, b = nums
    diff = f"{a}-{b}" if Q(a) >= Q(b) else f"{b}-{a}"
    named = re.search(r"\bdoes (\w+) .* than (\w+)", question)
    amounts = {
        name: value
        for name, value in re.findall(
            r"(\w+) (?:has|have) (\d+(?:\.\d+)?) " + re.escape(subject) + r"\b",
            body,
        )
    }
    if named and named[1] in amounts and named[2] in amounts:
        target, anchor = amounts[named[1]], amounts[named[2]]
        if "more" in question:
            if Q(target) < Q(anchor):
                return None
            diff = f"{target}-{anchor}"
        elif "fewer" in question or "less" in question:
            if Q(target) > Q(anchor):
                return None
            diff = f"{anchor}-{target}"
    if re.search(
        r"\b(?:more|fewer|less|longer|shorter|taller|older)\b.*\bthan\b", question
    ) and not re.search(r"\b(?:each|times|per|some)\b", body):
        if re.search(r"stayed|behind|remaining|were left", question):
            return None
        return (
            calc(diff),
            "Interpret this as the magnitude of the difference between the two stated quantities.",
        )
    if re.search(
        r"\b(?:each|every|per|equally|equal groups|groups of)\b", body + " " + question
    ):
        if re.search(r"\b(?:discount|left|some|gave|lost|sold|ate|more|spent)\b", body):
            return None
        if re.search(
            r"\b(?:each|per|groups|sets|boxes|packs|bags|equally)\b", question
        ):
            first = re.search(r"\b(\d+(?:\.\d+)?) (\w+)", body)
            stated_rate = re.search(
                r"\b(?:with|of) \d+(?:\.\d+)? \w+ (?:each|per)\b", body
            )
            if stated_rate and re.search(r"\b(?:each|per)\b", question):
                return None
            if (
                first
                and question.startswith(first[2])
                and not re.search(r"\b(?:each|per)\b", question)
            ):
                return None
            if min(Q(a), Q(b)) > 0 and max(Q(a), Q(b)) % min(Q(a), Q(b)) == 0:
                return (
                    calc(f"{a}/{b}" if Q(a) >= Q(b) else f"{b}/{a}"),
                    "Assume equal whole groups and divide the total by the group count or size.",
                )
        elif re.search(
            r"\b(?:total|altogether|in all|make|score|cost|have|there|pay)\b", question
        ):
            return calc(
                f"{a}*{b}"
            ), "Multiply the group count by the per-group quantity."
    if "some" in body and re.search(
        r"\b(?:initially|originally|start|beginning|first)\b", question
    ):
        if re.search(r"\b(?:left|gave|sold|ate|spent|removed|lost)\b", body):
            return calc(
                f"{a}+{b}"
            ), "Undo a decrease by adding back the amount removed."
        if re.search(r"\b(?:joined|added|more|got|bought|received)\b", body):
            return calc(f"{b}-{a}"), "Subtract the increase from the final amount."
    return None


def propose(t):
    mapped = translate(t["text"])
    if not mapped:
        return None
    task, _ = mapped
    return {"task": task, "certificate": SOLVERS[task["kind"]][0](task)}


def check(t, p):
    validate(t)
    if "plan" in p:
        fields(p, "plan")
        value, steps = numeric.plan(p["plan"])
        return {
            "grade": "interpreted",
            "value": str(value),
            "steps": steps,
            "source": "model",
            "interpretation": p["plan"],
            "assumption": "Check the named quantities against the story. Arithmetic and references were replayed.",
        }
    if "expression" in p:
        fields(p, "expression")
        expr = p["expression"]
        value, steps = numeric.calculation(expr)
        require(steps, "a model answer needs a calculation")
        return {
            "grade": "interpreted",
            "value": str(value),
            "steps": steps,
            "source": "model",
            "interpretation": calc(expr),
            "assumption": "The model's expression represents the question. Only the arithmetic was checked.",
        }
    fields(p, "task", "certificate")
    mapped = translate(t["text"])
    require(mapped is not None, "no deterministic interpretation")
    task, meaning = mapped
    require(digest(p["task"]) == digest(task), "changed interpretation")
    result = SOLVERS[task["kind"]][1](task, p["certificate"])
    return {
        **result,
        "grade": "interpreted",
        "source": "rules",
        "interpretation": task,
        "assumption": meaning,
    }
