"""Maximum clique. A feasible witness and a branching coloring proof bound its size."""

from itertools import combinations

from .data import exact, fields, require


def graph(t):
    fields(t, "kind", "vertices", "edges")
    n = t["vertices"]
    require(type(n) is int and 0 <= n <= 100 and type(t["edges"]) is list, "bad graph")
    adj = [set() for _ in range(n)]
    for pair in t["edges"]:
        require(
            type(pair) is list
            and len(pair) == 2
            and all(type(i) is int and 0 <= i < n for i in pair)
        )
        a, b = pair
        require(a != b and b not in adj[a], "loop or duplicate edge")
        adj[a].add(b)
        adj[b].add(a)
    return adj


def complement_task(t):
    fields(t, "kind", "vertices", "edges")
    adj = graph({"kind": "clique", "vertices": t["vertices"], "edges": t["edges"]})
    n = len(adj)
    edges = [[i, j] for i in range(n) for j in range(i + 1, n) if j not in adj[i]]
    return {"kind": "clique", "vertices": n, "edges": edges}


def independent(t, greedy_only=False):
    return search(complement_task(t), greedy_only)


def check_independent(t, proof):
    original = graph({"kind": "clique", "vertices": t["vertices"], "edges": t["edges"]})
    result = check(complement_task(t), proof)
    witness = proof["clique"]
    require(all(b not in original[a] for a, b in combinations(witness, 2)))
    return exact(len(witness), witness=witness, bound_nodes=result["bound_nodes"])


def cover(t):
    return independent(t)


def check_cover(t, proof):
    result = check_independent(t, proof)
    independent_vertices = set(result["witness"])
    witness = [i for i in range(t["vertices"]) if i not in independent_vertices]
    return exact(len(witness), witness=witness, bound_nodes=result["bound_nodes"])


def search(t, greedy_only=False):
    adj = graph(t)
    best = []
    nodes = 0

    def expand(vertices, chosen):
        nonlocal best, nodes
        nodes += 1
        require(nodes <= 15000, "branch limit")
        if len(chosen) > len(best):
            best = chosen
        order = sorted(vertices, key=lambda v: (-len(adj[v] & vertices), v))
        colors = []
        for v in order:
            for group in colors:
                if not adj[v].intersection(group):
                    group.append(v)
                    break
            else:
                colors.append([v])
        if len(chosen) + len(colors) <= len(best):
            return {"colors": colors}
        v = order[0]
        yes = expand(vertices & adj[v], chosen + [v])
        if len(chosen) + len(colors) <= len(best):
            return {"colors": colors}
        if greedy_only:
            return None
        no = expand(vertices - {v}, chosen)
        return {"vertex": v, "include": yes, "exclude": no}

    tree = expand(set(range(len(adj))), [])
    return {"clique": best, "bound": tree} if tree else None


def check(t, proof):
    adj = graph(t)
    fields(proof, "clique", "bound")
    witness = proof["clique"]
    require(
        type(witness) is list
        and all(type(i) is int and 0 <= i < len(adj) for i in witness)
    )
    require(all(b in adj[a] for a, b in combinations(witness, 2)))

    nodes = 0

    def upper(node, remaining, k, depth=0):
        nonlocal nodes
        nodes += 1
        require(nodes <= 15000 and depth <= len(adj) + 1, "proof tree too large")
        require(k >= 0)
        if "colors" in node:
            fields(node, "colors")
            groups = node["colors"]
            require(type(groups) is list and len(groups) <= k)
            seen = set()
            for group in groups:
                require(type(group) is list and group)
                for i in group:
                    require(type(i) is int and i in remaining and i not in seen)
                    seen.add(i)
                require(not any(b in adj[a] for a, b in combinations(group, 2)))
            require(seen == remaining, "coloring missed vertices")
            return 1
        fields(node, "vertex", "include", "exclude")
        v = node["vertex"]
        require(type(v) is int and v in remaining)
        return (
            1
            + upper(node["include"], remaining & adj[v], k - 1, depth + 1)
            + upper(node["exclude"], remaining - {v}, k, depth + 1)
        )

    nodes = upper(proof["bound"], set(range(len(adj))), len(witness))
    return exact(len(witness), witness=witness, bound_nodes=nodes)
