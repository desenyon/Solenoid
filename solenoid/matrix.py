"""Small exact rational matrices with replayable determinant and inverse evidence."""

from fractions import Fraction as Q

from .data import exact, fields, rational, require, vector


def parse_matrix(value, rows=None, columns=None):
    require(type(value) is list and 1 <= len(value) <= 24, "expected 1..24 matrix rows")
    width = len(value[0]) if type(value[0]) is list else 0
    require(1 <= width <= 24, "expected 1..24 matrix columns")
    result = [vector(row, width) for row in value]
    require(rows is None or len(result) == rows, "matrix row dimension")
    require(columns is None or width == columns, "matrix column dimension")
    require(
        all(
            max(v.numerator.bit_length(), v.denominator.bit_length()) <= 128
            for row in result
            for v in row
        ),
        "matrix input bit limit",
    )
    return result


def parse(task):
    fields(task, "kind", "A")
    n = len(task["A"]) if type(task["A"]) is list else 0
    return parse_matrix(task["A"], n, n)


def bounded(A):
    require(
        all(
            max(v.numerator.bit_length(), v.denominator.bit_length()) <= 2048
            for row in A
            for v in row
        ),
        "matrix arithmetic limit",
    )
    return A


def multiply(A, B):
    require(A and B and len(A[0]) == len(B), "matrix product dimension")
    return [
        [sum((a * b for a, b in zip(row, column)), Q(0)) for column in zip(*B)]
        for row in A
    ]


def determinant_value(A):
    """Bareiss elimination with exact divisions and a row-swap sign."""
    n = len(A)
    a = [list(row) for row in A]
    sign, previous = 1, Q(1)
    for k in range(n - 1):
        pivot = next((i for i in range(k, n) if a[i][k]), None)
        if pivot is None:
            return Q(0)
        if pivot != k:
            a[k], a[pivot] = a[pivot], a[k]
            sign = -sign
        pivot_value = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * pivot_value - a[i][k] * a[k][j]) / previous
        bounded(a)
        previous = pivot_value
        for i in range(k + 1, n):
            a[i][k] = Q(0)
    return sign * a[-1][-1]


def determinant(task):
    return {"value": str(determinant_value(parse(task)))}


def check_determinant(task, proof):
    fields(proof, "value")
    value = rational(proof["value"])
    require(value == determinant_value(parse(task)))
    return exact(str(value))


def null_vector(A):
    """RREF construction of a nonzero kernel vector for a singular square matrix."""
    n = len(A)
    rows = [list(row) for row in A]
    pivots = {}
    for column in range(n):
        i = len(pivots)
        pivot = next((h for h in range(i, n) if rows[h][column]), None)
        if pivot is None:
            continue
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [v / rows[i][column] for v in rows[i]]
        for h in range(n):
            if h != i and rows[h][column]:
                rows[h] = [a - rows[h][column] * v for a, v in zip(rows[h], rows[i])]
        bounded(rows)
        pivots[column] = i
    free = next((j for j in range(n) if j not in pivots), None)
    require(free is not None, "matrix is invertible")
    result = [Q(0)] * n
    result[free] = Q(1)
    for column, i in pivots.items():
        result[column] = -rows[i][free]
    return result


def inverse(task):
    A = parse(task)
    n = len(A)
    rows = [list(row) + [Q(i == j) for j in range(n)] for i, row in enumerate(A)]
    for column in range(n):
        pivot = next((i for i in range(column, n) if rows[i][column]), None)
        if pivot is None:
            return {"nullspace": list(map(str, null_vector(A)))}
        rows[column], rows[pivot] = rows[pivot], rows[column]
        rows[column] = [v / rows[column][column] for v in rows[column]]
        for i in range(n):
            if i != column and rows[i][column]:
                rows[i] = [
                    a - rows[i][column] * v for a, v in zip(rows[i], rows[column])
                ]
        bounded(rows)
    return {"matrix": [list(map(str, row[n:])) for row in rows]}


def rref(A, b=None):
    """Reduced row echelon form, optionally retaining equation-row weights."""
    m, n = len(A), len(A[0])
    augmented = b is not None
    width = n + int(augmented) + (m if augmented else 0)
    rows = []
    for i, row in enumerate(A):
        values = list(row)
        if augmented:
            values += [b[i]] + [Q(i == j) for j in range(m)]
        rows.append(values)
    pivots = {}
    for column in range(n):
        i = len(pivots)
        if i >= m:
            break
        pivot = next((h for h in range(i, m) if rows[h][column]), None)
        if pivot is None:
            continue
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [v / rows[i][column] for v in rows[i]]
        for h in range(m):
            if h != i and rows[h][column]:
                rows[h] = [a - rows[h][column] * v for a, v in zip(rows[h], rows[i])]
        bounded(rows)
        pivots[column] = i
    return rows, pivots, width


def parse_system(task):
    fields(task, "kind", "A", "b")
    A = parse_matrix(task["A"])
    b = vector(task["b"], len(A))
    return A, b


def matrix_solve(task):
    A, b = parse_system(task)
    n = len(A[0])
    rows, pivots, _ = rref(A, b)
    for row in rows:
        if not any(row[:n]) and row[n]:
            return {"contradiction": list(map(str, row[n + 1 :]))}
    point = [rows[pivots[j]][n] if j in pivots else Q(0) for j in range(n)]
    basis = []
    for free in (j for j in range(n) if j not in pivots):
        vector_value = [Q(0)] * n
        vector_value[free] = Q(1)
        for column, i in pivots.items():
            vector_value[column] = -rows[i][free]
        basis.append(list(map(str, vector_value)))
    return {"point": list(map(str, point)), "nullspace": basis}


def check_matrix_solve(task, proof):
    A, b = parse_system(task)
    m, n = len(A), len(A[0])
    if "contradiction" in proof:
        fields(proof, "contradiction")
        weights = vector(proof["contradiction"], m)
        require(
            all(
                sum((weights[i] * A[i][j] for i in range(m)), Q(0)) == 0
                for j in range(n)
            )
            and sum((weights[i] * b[i] for i in range(m)), Q(0)) != 0
        )
        return exact("inconsistent")
    fields(proof, "point", "nullspace")
    point = vector(proof["point"], n)
    require(
        all(
            sum((a * x for a, x in zip(row, point)), Q(0)) == rhs
            for row, rhs in zip(A, b)
        )
    )
    basis = [vector(value, n) for value in proof["nullspace"]]
    for value in basis:
        require(
            any(value)
            and all(sum((a * x for a, x in zip(row, value)), Q(0)) == 0 for row in A)
        )
    _, pivots, _ = rref(A)
    require(len(basis) == n - len(pivots), "incomplete nullspace basis")
    # RREF columns identify the free coordinate, making these vectors independent.
    free = [j for j in range(n) if j not in pivots]
    for value, j in zip(basis, free):
        require(value[j] == 1 and all(value[k] == 0 for k in free if k != j))
    return exact(
        {
            "point": list(map(str, point)),
            "nullspace": [list(map(str, value)) for value in basis],
        }
    )


def parse_rank(task):
    fields(task, "kind", "A")
    return parse_matrix(task["A"])


def rank(task):
    A = parse_rank(task)
    _, pivots, _ = rref(A)
    return {"value": len(pivots)}


def check_rank(task, proof):
    fields(proof, "value")
    A = parse_rank(task)
    _, pivots, _ = rref(A)
    require(type(proof["value"]) is int and proof["value"] == len(pivots))
    return exact(len(pivots), pivots=sorted(pivots))


def check_inverse(task, proof):
    A = parse(task)
    n = len(A)
    if "nullspace" in proof:
        fields(proof, "nullspace")
        kernel = vector(proof["nullspace"], n)
        require(
            any(kernel)
            and all(not any(row) for row in multiply(A, [[v] for v in kernel]))
        )
        return exact("singular", nullspace=proof["nullspace"])
    fields(proof, "matrix")
    B = parse_matrix(proof["matrix"], n, n)
    identity = [[Q(i == j) for j in range(n)] for i in range(n)]
    require(multiply(A, B) == identity and multiply(B, A) == identity)
    return exact([list(map(str, row)) for row in B])
