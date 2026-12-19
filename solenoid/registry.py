"""Action vocabulary, challenge shape checks and proof composition."""

from . import (
    algebra,
    calculus,
    clique,
    intervals,
    language,
    lean,
    linear,
    matrix,
    numeric,
    probability,
    products,
    reduce,
    squares,
)
from .data import digest, exact, fields, require

LEAVES = {
    "question": (language.validate, language.check),
    "calculate": (numeric.parse_calc, numeric.check_calc),
    "system": (numeric.system, numeric.check_system),
    "integer": (numeric.parse_integer, numeric.check_integer),
    "products": (products.parse, products.check),
    "bound": (lambda t: linear.parse(reduce.validate_bound(t)), reduce.check_bound),
    "sum": (calculus.parse, calculus.check),
    "integral": (calculus.parse, calculus.check),
    "derivative": (calculus.parse, calculus.check),
    "determinant": (matrix.parse, matrix.check_determinant),
    "inverse": (matrix.parse, matrix.check_inverse),
    "matrix_solve": (matrix.parse_system, matrix.check_matrix_solve),
    "rank": (matrix.parse_rank, matrix.check_rank),
    "interval": (intervals.parse, intervals.check),
    "interval_expression": (intervals.parse_expression, intervals.check_expression),
    "probability": (probability.weights, probability.check_probability),
    "expectation": (probability.weights, probability.check_expectation),
    "variance": (probability.weights, probability.check_variance),
    "identity": (algebra.difference, algebra.check_identity),
    "polynomial_gcd": (algebra.polynomial_pair, algebra.check_polynomial_gcd),
    "squarefree": (algebra.squarefree_parse, algebra.check_squarefree),
    "rational_roots": (algebra.rational_roots_parse, algebra.check_rational_roots),
    "nonnegative": (algebra.prepare, algebra.check),
    "roots": (algebra.prepare, algebra.check),
    "sos": (squares.polynomial, squares.check),
    "lp": (linear.parse, linear.check),
    "strict_lp": (linear.parse_strict, linear.check_strict),
    "clique": (clique.graph, clique.check),
    "independent_set": (clique.complement_task, clique.check_independent),
    "vertex_cover": (clique.complement_task, clique.check_cover),
    "lean": (lean.statement, lean.check),
}
# A local work credit is a scheduling unit, never a dollar estimate.
ACTIONS = {
    "question": [("interpret", 1, language.propose)],
    "calculate": [("evaluate", 1, numeric.calc_proof)],
    "system": [("eliminate", 2, numeric.eliminate)],
    "integer": [("number", 1, numeric.integer)],
    "products": [
        ("expand", 4, products.search),
        ("lift", 6, lambda t: products.search(t, 1)),
    ],
    "bound": [("dual", 3, lambda t: linear.solve(reduce.validate_bound(t)))],
    "sum": [("telescope", 2, calculus.solve)],
    "integral": [("integrate", 1, calculus.solve)],
    "derivative": [("differentiate", 1, calculus.solve)],
    "determinant": [("bareiss", 2, matrix.determinant)],
    "inverse": [("eliminate_matrix", 3, matrix.inverse)],
    "matrix_solve": [("rref_solve", 3, matrix.matrix_solve)],
    "rank": [("rref_rank", 2, matrix.rank)],
    "interval": [("interval_arithmetic", 1, intervals.solve)],
    "interval_expression": [("interval_tree", 2, intervals.solve_expression)],
    "probability": [("enumerate_probability", 1, probability.probability)],
    "expectation": [("enumerate_expectation", 1, probability.expectation)],
    "variance": [("enumerate_variance", 1, probability.variance)],
    "identity": [("normalize", 1, algebra.identity)],
    "polynomial_gcd": [("gcdex", 2, algebra.polynomial_gcd)],
    "squarefree": [("yun", 2, algebra.squarefree)],
    "rational_roots": [("rational_root_theorem", 2, algebra.rational_roots)],
    "nonnegative": [("sign_cells", 3, algebra.solve)],
    "roots": [("isolate", 3, algebra.solve)],
    "sos": [
        ("complete", 1, squares.complete),
        ("extract", 1, squares.extract),
        ("reverse", 1, lambda t: squares.complete(t, True)),
        ("refute", 2, squares.counterexample),
    ],
    "lp": [("simplex", 3, linear.solve)],
    "strict_lp": [("margin", 4, linear.strict_solve)],
    "clique": [
        ("color", 1, lambda t: clique.search(t, True)),
        ("branch", 5, clique.search),
    ],
    "independent_set": [
        ("complement_color", 1, lambda t: clique.independent(t, True)),
        ("complement_branch", 5, clique.independent),
    ],
    "vertex_cover": [("complement_branch", 5, clique.cover)],
    "lean": [("tactics", 10, lambda t: {"tactic": "auto"})],
}
LOGIC = ("all", "any")


def validate(t, depth=0):
    require(
        type(t) is dict and depth <= 12 and type(t.get("kind")) is str, "bad challenge"
    )
    kind = t["kind"]
    if kind == "prove":
        validate(reduce.lower(t), depth + 1)
    elif kind in LOGIC:
        fields(t, "kind", "claims")
        require(
            type(t["claims"]) is list and 1 <= len(t["claims"]) <= 64,
            "expected 1..64 claims",
        )
        for child in t["claims"]:
            validate(child, depth + 1)
    else:
        require(kind in LEAVES, "unknown task kind")
        require(
            not depth
            or kind in ("identity", "sos", "nonnegative", "lean", "bound", "products"),
            "expected Boolean children",
        )
        LEAVES[kind][0](t)


def compose(t, results):
    """Only a decisive witness or complete coverage licenses a Boolean result."""
    expected = {digest(c) for c in t["claims"]}
    require(
        results.keys() <= expected
        and all(type(r["value"]) is bool for r in results.values())
    )
    decisive = t["kind"] == "any"
    if any(r["value"] is decisive for r in results.values()):
        value = decisive
    elif results.keys() == expected:
        value = not decisive
    else:
        return None
    outcome = exact(value, children=sorted(results))
    if any(r["grade"] == "local-only" for r in results.values()):
        outcome["grade"] = "local-only"
    if any(r.get("vacuous") for r in results.values()):
        outcome["vacuous"] = True
        outcome["warning"] = "includes an implication with inconsistent assumptions"
    return outcome


def check(t, proof):
    require(type(proof) is dict)
    if t["kind"] == "prove":
        fields(proof, "reduction", "certificate")
        child = reduce.lower(t)
        require(digest(child) == digest(proof["reduction"]), "changed reduction")
        return reduce.derive(
            child, proof["certificate"], check(child, proof["certificate"])
        )[1]
    if t["kind"] not in LOGIC:
        return LEAVES[t["kind"]][1](t, proof)
    fields(proof, "children")
    children = {digest(child): child for child in t["claims"]}
    parts = proof["children"]
    require(type(parts) is dict and parts.keys() <= children.keys())
    result = compose(t, {k: check(children[k], v) for k, v in parts.items()})
    require(result is not None, "incomplete proof")
    return result
