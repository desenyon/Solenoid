"""Strict data boundaries. No floating point or executable expressions."""

import hashlib
import json
import re
from fractions import Fraction as Q

LIMIT = 1_000_000


def require(condition, why="invalid certificate"):
    if not condition:
        raise ValueError(why)


def fields(obj, *names):
    require(type(obj) is dict and obj.keys() == set(names), f"expected fields {names}")


def rational(x):
    if type(x) is int:
        value = Q(x)
    else:
        require(
            type(x) is str
            and len(x) <= 2500
            and re.fullmatch(r"-?[0-9]+(?:/[1-9][0-9]*)?", x),
            "expected integer or rational string",
        )
        value = Q(x)
    require(
        max(value.numerator.bit_length(), value.denominator.bit_length()) <= 4096,
        "rational bit limit",
    )
    return value


def time_limit(seconds):
    require(type(seconds) is int and 0 < seconds <= 3600, "invalid time limit")
    return seconds


def vector(v, size):
    require(type(v) is list and len(v) == size, "bad dimension")
    return tuple(map(rational, v))


def dump(x):
    def validate(value, depth=0):
        require(depth <= 100, "JSON nesting limit")
        if value is None or type(value) in (str, bool):
            return
        if type(value) is int:
            return
        if type(value) is list:
            for item in value:
                validate(item, depth + 1)
            return
        if type(value) is dict:
            for key, item in value.items():
                require(type(key) is str, "JSON object keys must be strings")
                validate(item, depth + 1)
            return
        raise ValueError("expected strict JSON data")

    validate(x)
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()


def load(text):
    require(len(text) <= LIMIT, "oversized JSON")

    def unique(pairs):
        d = dict(pairs)
        require(len(d) == len(pairs), "duplicate JSON key")
        return d

    def reject(_):
        raise ValueError("use exact values, no floating point")

    return json.loads(
        text, object_pairs_hook=unique, parse_float=reject, parse_constant=reject
    )


def exact(value, **details):
    return {"grade": "exact", "value": value, **details}
