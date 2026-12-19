# Solenoid

A local mathematical problem solver with replayable evidence. The Python runtime has no third-party dependencies. It works offline by default. The current version accepts structured problems and a small mathematical expression language.

## Try it

From the project directory with uv installed, run

```sh
uv sync --locked
uv run solenoid prove 'x+y <= 8/3' --given '2*x+y <= 4' --given 'x+2*y <= 4'
uv run solenoid prove '(x-y)**2 >= 0'
uv run solenoid prove 'x**3 = x'
uv run solenoid solve examples/products.json > /tmp/solenoid-proof.json
uv run solenoid replay examples/products.json /tmp/solenoid-proof.json
```

The first problem has a witness at (4/3, 4/3). Each hypothesis has weight 1/3 in the upper bound. The third problem is false. A counterexample counts as a checked answer. The last example proves x²+y² ≤ x+y on the unit triangle. Solenoid finds the decomposition 2xy + x(1−x−y) + y(1−x−y) for the difference by solving a second rational linear program. Replay checks the identity and each factor's sign.

Read `status` first. **checked** means the evidence passes the task-specific checker. **local-only** marks a Lean diagnostic without the strict Linux sandbox. **unknown** includes unsupported input, exhausted budgets and verification failures. For propositions `result.value` is the truth value, including false. Check `vacuous` for inconsistent hypotheses on the affine and constrained product paths. A checked structured task makes no assertion about the fidelity of a translation from prose.

Exit codes are 0 for a completed check including local-only diagnostics, 1 for an unresolved solve or incomplete benchmark, and 2 for a rejected replay or command error. Automated acceptance must inspect the grade and status.

## Challenge language

Use integers or quoted fractions like `"2/3"`. Expressions support single lowercase variables, parentheses, unary minus, addition, subtraction, multiplication, division by nonzero constants and nonnegative integral powers written with `**`. Use explicit multiplication. All real variables are unrestricted unless constrained. No implicit assumptions, floating inputs, executable strings or arbitrary Lean files.

| kind | Input and meaning | Evidence |
|---|---|---|
| [prove](examples/prove.json) | variables, assume and show. Each relation is a triple such as `["x+y","<=","8/3"]`. The CLI also accepts a single quoted comparison with repeated --given. | Reduces real claims to identity, sign, weighted squares, linear bounds, or [products of slacks](examples/products.json). Checks the reduction and root. |
| identity | variables, lhs, rhs | Polynomial normalization or an explicit unequal point. |
| [roots](examples/roots.json) | numerator and denominator in x | All distinct real zeros on the original domain. Rational open intervals isolate one root each, with multiplicity. Some simple roots also get an exact label. |
| nonnegative | numerator and denominator in x | Nonnegative everywhere defined, or a negative point. Sturm counts and sign samples account for poles. |
| sos | variables and polynomial | Positive rational weighted squares or a negative point. Search is incomplete. |
| lp | A, b, c for max cᵀx subject to Ax ≤ b | Exact optimum with primal and dual witnesses, infeasibility multipliers or a feasible point and improving ray. |
| sum | polynomial in x | Closed form for the sum over 1 through n, n a nonnegative integer. Coefficients are in ascending powers of n. |
| integral | polynomial in x, lower and upper rational endpoints | A checked polynomial primitive and exact definite integral. |
| clique | vertices as a count, edges as undirected pairs of zero-based indices | Maximum clique witness plus a recursive coloring upper bound. |
| [all / any](examples/graph.json) | claims array of Boolean tasks | Reuses shared goals and short-circuits only on decisive evidence. |
| [lean](examples/lean.json) | variables, assume, show, profile for an integer proposition | Generated Std theorem and fixed tactic menu. Comparator checks the frozen statement and permitted axioms. |

The `prove` reducer supports weak affine assumptions and equalities, affine conclusions including strict bounds, and selected weak polynomial inequalities. Nonlinear assumptions, general strict polynomial bounds and arbitrary functions remain outside it. Variable denominators must be explicit in roots or nonnegative tasks. For an expression starting with a minus, put it in parentheses on the CLI. The [development suite](examples/suite.json) gives concrete data shapes.

## Search and accounting

The [engine](solenoid/engine.py) tries solver actions, records proposals, checks them in fresh Python processes and replays composed proofs before release. Expressions are parsed as bounded data. The checker is ordinary Python code using exact arithmetic. Its implementation and the challenge translation are trusted. Process separation, CPU and size limits are defense in depth. This is a local application for structured data, without a hostile-code sandbox.

The adaptive policy ranks actions by smoothed observed successes per work credit. It replays cached certificates, tries previous dual supports on related LPs and protects the budget for complete fallback searches. The fixed policy uses registry order without cross-task reuse. Both share repeated obligations within a root. Set `--credits` (default 40) and `--seconds` (default 60) per root. Reservations include a check credit. A no-candidate action releases that credit. Crashes after a reservation can leave it pending. Work credits are heuristic units. Wall times include setup and checking. Neither is a dollar bill.

```sh
uv run solenoid solve examples/graph.json --scope demo > /tmp/solenoid-graph.json
run_id=$(jq -r .run /tmp/solenoid-graph.json)
uv run solenoid trace "$run_id" --scope demo
uv run solenoid report "$run_id" --scope demo
jq .proof /tmp/solenoid-graph.json | uv run solenoid check examples/graph.json -
```

The default SQLite store at `.solenoid/history.sqlite` retains challenges, proposals, diagnostics and results in plaintext. Use `--db :memory:` for an ephemeral run. Use separate database files for confidential or sealed evaluations. Scopes separate routing history and caches within one file. Artifact IDs identify content, without authenticating who produced it. Replay checks mathematics against the separately supplied task. Cost metadata is outside the proof.

For an optional local chat server, pass `--model NAME --port 8080`. This sends task data to the selected loopback server only when local actions fail. Confirm that your server runs locally if you need offline processing. The model can propose a JSON certificate and make one repair using checker feedback. The model-only baseline uses `--policy model --model NAME`. No API keys, external model endpoints or paid billing integrations are configured. Only a mock loopback server has been tested.

## Test and compare

```sh
uv run python -m unittest discover -s tests -v
uv run ruff check solenoid tests experiments/differential.py
uv run --python 3.13 experiments/differential.py
uv run solenoid bench examples/suite.json --policy fixed --db :memory:
uv run solenoid bench examples/suite.json --policy adaptive --db :memory:
```

Differential tests use isolated SciPy and SymPy dependencies. For a tighter comparison add `--credits 6` to both benchmark commands. The [first measurements](reports/implementation.md) cover development examples only.

Lean integration requires the Elan Lean 4.36.0 toolchain at its default path. The local test deliberately uses the Comparator sandbox-disabled option on generated templates and fixed negative controls. It never produces a formal grade. The strict test requires Linux, bubblewrap and functioning namespaces. It has no fallback.

```sh
SOLENOID_LEAN=local uv run python -m unittest discover -s tests -p test_lean.py -v
# On a compatible Linux worker
SOLENOID_LEAN=strict uv run python -m unittest discover -s tests -p test_lean.py -v
```

## Research

[Revised plan](reports/solenoid-v2.md) · [Evidence and original pilot commands](reports/evidence.md) · [Original architecture](reports/Math%20harness%20architecture.md) · [Research notes](research_notes/Math%20harness%20architecture/)

