"""Exact optimality check for max c.x subject to Ax <= b, free real variables."""
from dataclasses import dataclass
from fractions import Fraction

Vector = tuple[int | Fraction, ...]


@dataclass(frozen=True)
class Problem:
    A: tuple[Vector, ...]
    b: Vector
    c: Vector

    def __post_init__(self):
        if (not self.b or not self.c or type(self.A) is not tuple
                or len(self.A) != len(self.b)
                or not vector(self.b, len(self.b)) or not vector(self.c, len(self.c))
                or any(not vector(row, len(self.c)) for row in self.A)):
            raise ValueError("Expected nonempty rectangular rational data")


def vector(v, size):
    return type(v) is tuple and len(v) == size and all(type(x) in (int, Fraction) for x in v)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def check(problem: Problem, x: Vector, y: Vector) -> Fraction | None:
    """Return the certified optimum or None. Never trust a proposed objective."""
    A, b, c = problem.A, problem.b, problem.c
    if not vector(x, len(c)) or not vector(y, len(b)):
        return None
    if any(dot(row, x) > rhs for row, rhs in zip(A, b, strict=True)):
        return None
    if any(v < 0 for v in y) or tuple(dot(col, y) for col in zip(*A)) != c:
        return None
    value = dot(c, x)
    return Fraction(value) if value == dot(b, y) else None
