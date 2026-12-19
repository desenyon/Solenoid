"""Strict, paired benchmark comparison with exact ratios and explicit regressions."""

from fractions import Fraction as Q

from .data import require

SCORE_FIELDS = (
    "passed",
    "assigned",
    "credits",
    "wrong",
    "interpreted_passed",
    "interpreted_wrong",
    "local_only",
    "unresolved",
    "elapsed_ms",
)


def scorecard(rows):
    def count(status, verdict):
        return sum(
            row["status"] == status and row["verdict"] == verdict for row in rows
        )

    return {
        "passed": count("checked", "pass"),
        "assigned": len(rows),
        "credits": sum(row["credits"] for row in rows),
        "wrong": count("checked", "wrong"),
        "interpreted_passed": count("interpreted", "pass"),
        "interpreted_wrong": count("interpreted", "wrong"),
        "local_only": sum(row["status"] == "local-only" for row in rows),
        "unresolved": sum(row["verdict"] not in ("pass", "wrong") for row in rows),
        "elapsed_ms": sum(row["elapsed_ms"] for row in rows),
    }


def index(report):
    require(
        type(report) is dict and report.get("schema") == 1,
        "expected benchmark schema 1",
    )
    require(type(report.get("rows")) is list, "bad benchmark rows")
    rows = {}
    for row in report["rows"]:
        require(
            type(row) is dict
            and type(row.get("id")) is str
            and row["id"]
            and row["id"] not in rows
            and type(row.get("family")) is str
            and row["family"]
            and type(row.get("challenge")) is str
            and len(row["challenge"]) == 64
            and type(row.get("expected")) is str
            and len(row["expected"]) == 64
            and type(row.get("status")) is str
            and type(row.get("credits")) is int
            and row["credits"] >= 0
            and type(row.get("elapsed_ms")) is int
            and row["elapsed_ms"] >= 0,
            "bad benchmark row",
        )
        status, verdict = row["status"], row.get("verdict")
        require(
            (status in ("checked", "interpreted") and verdict in ("pass", "wrong"))
            or (status in ("unknown", "local-only") and verdict == status),
            "inconsistent benchmark status and verdict",
        )
        rows[row["id"]] = row
    values = list(rows.values())
    require(values, "empty benchmark")
    expected = scorecard(values)
    for key in SCORE_FIELDS:
        require(
            report.get(key) == expected[key], f"benchmark aggregate mismatch: {key}"
        )
    families = {}
    for family in sorted({row["family"] for row in values}):
        families[family] = scorecard([row for row in values if row["family"] == family])
    require(report.get("families") == families, "benchmark family aggregates differ")
    return rows


def ratio(numerator, denominator):
    return str(Q(numerator, denominator)) if denominator else None


def summary(rows):
    return {
        "correct": sum(row["verdict"] == "pass" for row in rows.values()),
        "checked": sum(
            row["verdict"] == "pass" and row["status"] == "checked"
            for row in rows.values()
        ),
        "interpreted": sum(
            row["verdict"] == "pass" and row["status"] == "interpreted"
            for row in rows.values()
        ),
        "credits": sum(row["credits"] for row in rows.values()),
        "elapsed_ms": sum(row["elapsed_ms"] for row in rows.values()),
    }


def yield_ratio(before, after, grade):
    a = before[grade]
    b = after[grade]
    if not a or not after["credits"] or not before["credits"]:
        return None
    return str(Q(b, after["credits"]) / Q(a, before["credits"]))


def compare(baseline, candidate):
    """Compare identical frozen tasks; checked and interpreted yields stay separate."""
    before, after = index(baseline), index(candidate)
    require(before.keys() == after.keys(), "benchmark task IDs differ")
    for key in before:
        require(
            before[key]["challenge"] == after[key]["challenge"],
            "benchmark challenges differ",
        )
        require(
            before[key]["expected"] == after[key]["expected"],
            "benchmark expected labels differ",
        )
        require(
            before[key]["family"] == after[key]["family"],
            "benchmark families differ",
        )
    wins = sorted(
        key
        for key in before
        if before[key]["verdict"] != "pass" and after[key]["verdict"] == "pass"
    )
    losses = sorted(
        key
        for key in before
        if before[key]["verdict"] == "pass" and after[key]["verdict"] != "pass"
    )
    a, b = summary(before), summary(after)
    assigned = len(before)
    families = {}
    for family in sorted({row["family"] for row in before.values()}):
        keys = [key for key, row in before.items() if row["family"] == family]
        x = sum(before[key]["verdict"] == "pass" for key in keys)
        y = sum(after[key]["verdict"] == "pass" for key in keys)
        families[family] = {
            "assigned": len(keys),
            "baseline_correct": x,
            "candidate_correct": y,
            "accuracy_delta": str(Q(y - x, len(keys))),
            "wins": sum(
                before[key]["verdict"] != "pass" and after[key]["verdict"] == "pass"
                for key in keys
            ),
            "losses": sum(
                before[key]["verdict"] == "pass" and after[key]["verdict"] != "pass"
                for key in keys
            ),
        }
    return {
        "assigned": assigned,
        "baseline": a,
        "candidate": b,
        "families": families,
        "paired": {
            "wins": len(wins),
            "losses": len(losses),
            "new_solves": wins,
            "regressions": losses,
        },
        "accuracy_delta": str(Q(b["correct"] - a["correct"], assigned)),
        "credit_speedup": ratio(a["credits"], b["credits"]),
        "time_speedup": ratio(a["elapsed_ms"], b["elapsed_ms"]),
        "checked_yield_ratio": yield_ratio(a, b, "checked"),
        "interpreted_yield_ratio": yield_ratio(a, b, "interpreted"),
        "combined_yield_ratio": yield_ratio(a, b, "correct"),
        "note": "Descriptive paired comparison, not a significance test or proof of a 100x claim.",
    }
