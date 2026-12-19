# Solenoid

A local mathematical problem solver with replayable evidence. The Python runtime has no third-party dependencies. It works offline by default. The current version accepts structured problems, a small mathematical expression language and bounded English math questions.

## Try it

From the project directory with uv installed, run

```sh
uv sync --locked
uv run solenoid ask 'What is 2 + 3 * 4?'
uv run solenoid ask 'Solve 2*x + y = 7, x - y = 2 for x.'
uv run solenoid solve examples/derivative.json
uv run solenoid prove 'x+y <= 8/3' --given '2*x+y <= 4' --given 'x+2*y <= 4'
uv run solenoid prove '(x-y)**2 >= 0'
uv run solenoid prove 'x**3 = x'
uv run solenoid solve examples/products.json > /tmp/solenoid-proof.json
uv run solenoid replay examples/products.json /tmp/solenoid-proof.json
```

The first `prove` problem has a witness at (4/3, 4/3). Each hypothesis has weight 1/3 in the upper bound. The cubic identity is false. A counterexample counts as a checked answer. The last example proves x²+y² ≤ x+y on the unit triangle. Solenoid finds the decomposition 2xy + x(1−x−y) + y(1−x−y) for the difference by solving a second rational linear program. Replay checks the identity and each factor's sign.

Read `status` first. **checked** means the evidence passes the task-specific checker. **interpreted** means the arithmetic or system certificate replayed, but the translation from English remains an explicitly unchecked assumption. **local-only** marks a Lean diagnostic without the strict Linux sandbox. **unknown** includes unsupported input, exhausted budgets and verification failures. For propositions `result.value` is the truth value, including false. Check `vacuous` for inconsistent hypotheses on the affine and constrained product paths. A checked structured task makes no assertion about the fidelity of a translation from prose.

Exit codes are 0 for a completed check including local-only diagnostics, 1 for an unresolved solve or incomplete benchmark, and 2 for a rejected replay or command error. Automated acceptance must inspect the grade and status.

## Challenge language

Use integers or quoted fractions like `"2/3"`. Expressions support single lowercase variables, parentheses, unary minus, addition, subtraction, multiplication, division by nonzero constants and nonnegative integral powers written with `**`. Use explicit multiplication. All real variables are unrestricted unless constrained. No implicit assumptions, floating inputs, executable strings or arbitrary Lean files.

| kind | Input and meaning | Evidence |
|---|---|---|
| [question](examples/questions.json) | Bounded English arithmetic, percentages, derivatives, elementary counting, integer questions and simultaneous affine equations. The CLI uses `ask 'question'`. | Replays the interpreted calculation, named steps or mathematical certificate. The English interpretation is not certified. |
| [prove](examples/prove.json) | variables, assume and show. Each relation is a triple such as `["x+y","<=","8/3"]`. The CLI also accepts a single quoted comparison with repeated --given. | Reduces real claims to identity, sign, weighted squares, linear bounds, or [products of slacks](examples/products.json). Checks the reduction and root. |
| calculate | Exact arithmetic `expression` using decimal literals and `+ - * / **`. | Replays every arithmetic operation. |
| integer | `operation` and `args` for gcd, lcm, remainder, primality, combinations, permutations, factorials, modular inverses or two-equation CRT. | Checks divisibility, Bézout weights, Euclidean division, congruences or the exact product. |
| system | variables, affine equations and a target variable | A feasible point and equation weights for a unique target, two assignments for an underdetermined target, or a contradiction. |
| identity | variables, lhs, rhs | Polynomial normalization or an explicit unequal point. |
| polynomial_gcd / [squarefree](examples/squarefree.json) | Univariate polynomial pair or polynomial | Monic Bézout GCD certificate; squarefree factors with product, coprimality and multiplicity checks. |
| [roots](examples/roots.json) | numerator and denominator in x | All distinct real zeros on the original domain. Rational open intervals isolate one root each, with multiplicity. Some simple roots also get an exact label. |
| nonnegative | numerator and denominator in x | Nonnegative everywhere defined, or a negative point. Sturm counts and sign samples account for poles. |
| sos | variables and polynomial | Positive rational weighted squares or a negative point. Search is incomplete. |
| lp | A, b, c for max cᵀx subject to Ax ≤ b | Exact optimum with primal and dual witnesses, infeasibility multipliers or a feasible point and improving ray. |
| [strict_lp](examples/strict.json) | Mixed weak and strict linear constraints | Positive-margin feasible point or the complete margin-LP dual certificate. |
| sum | polynomial in x | Closed form for the sum over 1 through n, n a nonnegative integer. Coefficients are in ascending powers of n. |
| integral | polynomial in x, lower and upper rational endpoints | A checked polynomial primitive and exact definite integral. |
| [derivative](examples/derivative.json) | polynomial in x | Exact coefficients in ascending powers of x, checked against the polynomial derivative. |
| determinant / [inverse](examples/matrix.json) | Square rational matrix A | Exact Bareiss determinant; two-sided inverse identities or a nonzero nullspace witness for singular matrices. |
| [matrix_solve](examples/matrix-solve.json) / rank | Rectangular rational matrix, optionally with b | RREF rank; feasible point and complete nullspace basis, or equation weights proving inconsistency. |
| [interval](examples/interval.json) | Closed rational intervals and add/subtract/multiply/divide | Exact endpoint arithmetic; division requires a zero-free divisor interval. |
| probability / expectation / variance | Normalized finite rational weights, event indices or outcome values | Complete weighted enumeration and canonical exact results. |
| clique | vertices as a count, edges as undirected pairs of zero-based indices | Maximum clique witness plus a recursive coloring upper bound. |
| [independent_set](examples/independent.json) / vertex_cover | Same undirected graph input | Checked complement-clique certificate; vertex cover uses the complementary vertex set. |
| [all / any](examples/graph.json) | claims array of Boolean tasks | Reuses shared goals and short-circuits only on decisive evidence. |
| [lean](examples/lean.json) | variables, assume, show, profile for an integer proposition | Generated Std theorem and fixed tactic menu. Comparator checks the frozen statement and permitted axioms. |

The `prove` reducer supports weak affine assumptions and equalities, affine conclusions including strict bounds, and selected weak polynomial inequalities. Nonlinear assumptions, general strict polynomial bounds and arbitrary functions remain outside it. Variable denominators must be explicit in roots or nonnegative tasks. For an expression starting with a minus, put it in parentheses on the CLI. The [development suite](examples/suite.json) gives concrete data shapes.

English rules deliberately abstain on ambiguous quantities and unsupported stories. Model-produced expressions and named-step plans are also **interpreted**, never promoted to checked mathematical facts about the original prose. Plans must be acyclic, use every named quantity and end in a nontrivial `answer` calculation; a claimed final answer is not accepted as evidence.

## Search and accounting

The [engine](solenoid/engine.py) tries solver actions, records proposals, checks them in separate Python worker processes and replays composed proofs before release. A persistent worker handles independent stateless requests without paying interpreter startup on every call; set `SOLENOID_FRESH_WORKER=1` for a fresh process per call. Expressions are parsed as bounded data. The checker is ordinary Python code using exact arithmetic. Its implementation and the challenge translation are trusted. Process separation, CPU and size limits are defense in depth. This is a local application for structured data, without a hostile-code sandbox.

The adaptive policy ranks actions by exact, smoothed success rates per work credit. It learns separate statistics for structural contexts such as polynomial degree, LP dimensions and graph size, shrinking sparse local experience toward global action performance. Similar tasks share routing experience only: evidence-cache keys still require the exact canonical task. The engine replays cached certificates, tries previous dual supports on related LPs and protects the budget for complete fallback searches. The fixed policy uses registry order without cross-task reuse. Only checked structured certificates enter the verified cache; interpreted English answers do not. Both policies share repeated obligations within a root. Set `--credits` (default 40) and `--seconds` (default 60) per root. Reservations include a check credit. A no-candidate action releases that credit. Crashes after a reservation can leave it pending. Work credits are heuristic units. Wall times include setup and checking. Neither is a dollar bill. Use `solenoid stats --scope demo` to inspect aggregated learning and `trace` to see each routing decision.

```sh
uv run solenoid solve examples/graph.json --scope demo > /tmp/solenoid-graph.json
run_id=$(jq -r .run /tmp/solenoid-graph.json)
uv run solenoid trace "$run_id" --scope demo
uv run solenoid report "$run_id" --scope demo
jq .proof /tmp/solenoid-graph.json | uv run solenoid check examples/graph.json -
```

The default SQLite store at `.solenoid/history.sqlite` retains challenges, proposals, diagnostics and results in plaintext. Use `--db :memory:` for an ephemeral run. Use separate database files for confidential or sealed evaluations. Scopes separate routing history, mutations and caches within one file. Artifact IDs identify content, without authenticating who produced it. Replay checks mathematics against the separately supplied task. Cost metadata is outside the proof. Failed cache artifacts are evicted after replay failure. Use `solenoid recover RUN_ID` to charge and close interrupted reservations without creating evidence.

For an optional local chat server, pass `--model NAME --port 8080`. This sends task data to the selected loopback server only when local actions fail. Confirm that your server runs locally if you need offline processing. The model can propose a JSON certificate and make one repair using checker feedback. The model-only baseline uses `--policy model --model NAME`. On Apple Silicon, `ask --mlx MODEL_DIRECTORY` uses an optional separately installed MLX environment for English translation. No API keys, external model endpoints or paid billing integrations are configured. Only a mock loopback server has been tested by the unit suite.

## Test and compare

```sh
uv run python -m unittest discover -s tests -v
uv run ruff check solenoid tests experiments/differential.py
uv run --python 3.13 experiments/differential.py
uv run solenoid bench examples/suite.json --policy fixed --db :memory:
uv run solenoid bench examples/suite.json --policy adaptive --db :memory:
uv run solenoid bench examples/questions.json --policy fixed --db :memory:
```

Benchmark `passed` and `wrong` count only checked structured results. `interpreted_passed` and `interpreted_wrong` report English-answer label agreement separately; neither upgrades the evidence grade. Each row retains its `status` and `family`, and `families` provides per-family scorecards. The benchmark exits successfully only when every task has a matching checked or interpreted result.

Save two runs on identical task IDs and compare them without hiding regressions:

```sh
uv run solenoid bench examples/suite.json --policy fixed --db :memory: > /tmp/fixed.json
uv run solenoid bench examples/suite.json --policy adaptive --db :memory: > /tmp/adaptive.json
uv run solenoid compare /tmp/fixed.json /tmp/adaptive.json
```

The comparison reports paired wins and losses, per-family accuracy changes, exact credit and time speedups, and separate checked, interpreted and combined yields. Schema-1 rows bind the challenge and expected-label digests, and all aggregates are recomputed before comparison. These are descriptive measurements, not significance tests or automatic evidence of a 100× improvement.

On the 20-task development suite, one measured persistent-worker run used 57 ms of summed task time versus 3,336 ms with fresh workers, with identical 20/20 results and 72 credits. This is a local systems measurement, not a held-out 56× capability claim.

Differential tests use isolated SciPy and SymPy dependencies. For a tighter comparison add `--credits 6` to both benchmark commands. The [first measurements](reports/implementation.md) cover development examples only.

Lean integration requires the Elan Lean 4.36.0 toolchain at its default path. The local test deliberately uses the Comparator sandbox-disabled option on generated templates and fixed negative controls. It never produces a formal grade. The strict test requires Linux, bubblewrap and functioning namespaces. It has no fallback.

```sh
SOLENOID_LEAN=local uv run python -m unittest discover -s tests -p test_lean.py -v
# On a compatible Linux worker
SOLENOID_LEAN=strict uv run python -m unittest discover -s tests -p test_lean.py -v
```

## Research

[293-item upgrade programme](reports/Solenoid%20math%20harness%20upgrades.md) · [Revised plan](reports/solenoid-v2.md) · [Evidence and original pilot commands](reports/evidence.md) · [Original architecture](reports/Math%20harness%20architecture.md) · [Research notes](research_notes/Math%20harness%20architecture/)

