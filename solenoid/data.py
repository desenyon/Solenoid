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
    if type(x) is int and x.bit_length() <= 4096:
        return Q(x)
    require(
        type(x) is str
        and len(x) <= 2500
        and re.fullmatch(r"-?[0-9]+(?:/[1-9][0-9]*)?", x),
        "expected integer or rational string",
    )
    return Q(x)


def vector(v, size):
    require(type(v) is list and len(v) == size, "bad dimension")
    return tuple(map(rational, v))


def dump(x):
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
