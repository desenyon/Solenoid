"""Exact finite probability, expectation and variance certificates."""

from fractions import Fraction as Q

from .data import exact, fields, rational, require, vector


def weights(task):
    fields(
        task,
        "kind",
        "weights",
        *(("event",) if task["kind"] == "probability" else ("values",)),
    )
    require(type(task["weights"]) is list and 1 <= len(task["weights"]) <= 10000)
    w = vector(task["weights"], len(task["weights"]))
    require(min(w) >= 0 and sum(w) == 1, "expected a normalized finite distribution")
    if task["kind"] == "probability":
        event = task["event"]
        require(
            type(event) is list
            and all(type(i) is int and 0 <= i < len(w) for i in event)
            and len(set(event)) == len(event),
            "invalid event indices",
        )
        return w, event
    values = vector(task["values"], len(w))
    return w, values


def probability(task):
    w, event = weights(task)
    return {"event_weight": str(sum((w[i] for i in event), Q(0))), "total_weight": "1"}


def check_probability(task, proof):
    w, event = weights(task)
    fields(proof, "event_weight", "total_weight")
    numerator, denominator = (
        rational(proof["event_weight"]),
        rational(proof["total_weight"]),
    )
    require(numerator == sum((w[i] for i in event), Q(0)) and denominator == sum(w))
    require(denominator > 0)
    return exact(str(numerator / denominator), outcomes=sorted(event))


def expectation(task):
    w, values = weights(task)
    terms = [a * b for a, b in zip(w, values)]
    return {"weighted": list(map(str, terms))}


def check_expectation(task, proof):
    w, values = weights(task)
    fields(proof, "weighted")
    terms = vector(proof["weighted"], len(w))
    require(terms == tuple(a * b for a, b in zip(w, values)))
    return exact(str(sum(terms)), weighted=proof["weighted"])


def variance(task):
    w, values = weights(task)
    mean = sum((a * b for a, b in zip(w, values)), Q(0))
    second = sum((a * b * b for a, b in zip(w, values)), Q(0))
    return {"mean": str(mean), "second_moment": str(second)}


def check_variance(task, proof):
    w, values = weights(task)
    fields(proof, "mean", "second_moment")
    mean, second = rational(proof["mean"]), rational(proof["second_moment"])
    require(mean == sum((a * b for a, b in zip(w, values)), Q(0)))
    require(second == sum((a * b * b for a, b in zip(w, values)), Q(0)))
    return exact(str(second - mean * mean), mean=str(mean))
