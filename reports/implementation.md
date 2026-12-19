# Solenoid first implementation

18 December 2026 · [Run the harness](../README.md) · [Architecture goals](solenoid-v2.md)

## What ran

I ran both policies on the same [20 development tasks](../examples/suite.json) on macOS arm64, with three repetitions of each setting and no model calls. Each repetition started with a fresh in-memory SQLite database. Reuse and routing history were available within a repetition to the adaptive arm. Each task had a 60-second deadline. The reference labels stayed outside the solver requests.

| Credits per root | Policy | Matched labels | Wrong | Unknown | Total credits used | Median summed task time |
|---:|---|---:|---:|---:|---:|---:|
| 40 | Fixed | 20 | 0 | 0 | 82 | 2,118 ms |
| 40 | Adaptive | 20 | 0 | 0 | 72 | 1,951 ms |
| 6 | Fixed | 18 | 0 | 2 | 74 | 1,941 ms |
| 6 | Adaptive | 20 | 0 | 0 | 71 | 1,915 ms |

The default adaptive run consumed 12.2% fewer work credits on this set. These are hand-set weights. Elapsed time includes worker startup, which dominates many tiny problems. Execution order, the mixture of repeated obligations, budget rules and the selected cases all favor some policies over others. No measured API dollar savings or general accuracy improvement follows from this experiment. Neither the 100× goal nor the architecture's promotion thresholds have been demonstrated.

At the tighter cap, fixed order missed the five-cycle clique and the disjunction. A greedy coloring bound costs one attempt. Spending it first can prevent launching a full branch search. The adaptive engine now reserves room for the more complete route when it can fit. It also tries a previously checked cheap child before expensive alternatives. Similar logic protects the full simplex fallback if an old basis would fail on a changed right-hand side.

To repeat, run the following from the repository root. The fixed six-credit arm exits 1 because it leaves tasks unresolved.

```sh
for credits in 40 6; do
  for policy in fixed adaptive; do
    for trial in 1 2 3; do
      uv run solenoid bench examples/suite.json --policy "$policy" --credits "$credits" --db :memory: |
        jq '{policy,passed,assigned,wrong,credits,elapsed_ms,misses:[.rows[] | select(.verdict != "pass") | .id]}'
    done
  done
done
```

## Verification

- 31 harness tests passed with local Lean integration enabled. The 12 original pilot tests passed separately. The suite includes 150 small graphs checked against exhaustive enumeration, budget contention on separate SQLite connections, partial settlements, failed workers, changed reductions, bad witnesses, and a model repair using a loopback HTTP fixture.
- [Differential checks](../experiments/differential.py) independently compared 500 seeded LP cases to SciPy HiGHS. They agreed on 61 optima within 10⁻⁶, 229 infeasible systems and 210 unbounded cases. Solenoid checks its own witnesses over exact fractions. The tolerance applies only to comparison with the floating reference.
- For 150 seeded polynomial ratios, SymPy agreed on the number, multiplicity and interval membership of all distinct real roots after excluding denominator zeros. The Python checker and search share some arithmetic routines, so external comparisons are valuable.
- Lean 4.36.0 Comparator in local mode accepted a generated valid integer theorem and rejected both a different target and a solution using sorry. Local mode explicitly disables the Linux sandbox for trusted generated templates. No strict Linux replay ran. The strict profile returned unknown on this host.
- An isolated wheel install solved and replayed the constrained polynomial example. The stored report matched the emitted JSON after sorting object keys. The graph, real roots, affine bound and product examples all replayed. Ruff checks and formatting passed on the package, harness tests and differential script.

## Engineering boundaries

The local work ledger accounts for bounded solver actions and checker credits. It has no live provider billing integration. The loopback chat adapter has been tested with a synthetic response and a failed first proposal. A real model's accuracy, costs and server behavior remain unmeasured. Evidence is exact only within the supplied task semantics and checker implementations. The CLI has no arbitrary-code execution interface. Local workers are not a complete security boundary for an exposed multi-tenant deployment.

A useful next milestone is a frozen held-out evaluation with strict Linux replay and real local-model telemetry. Split by mathematical family, keep cache scopes separate, train routing policy only on development traces, and compare dollars, verifier time and correct coverage at the same evidence standard. General natural-language problem translation, serious Mathlib projects, literature-backed research, expert review and open-ended discovery remain future work.

