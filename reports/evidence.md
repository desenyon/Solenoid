# Solenoid evidence and reproducible experiments

18 December 2026 · [Decisions and proposed trials](solenoid-v2.md) · [Original architecture](Math%20harness%20architecture.md)

This is a targeted audit of the assumptions driving engineering decisions. I checked primary sources for the comparisons below. I did not reproduce the published theorem runs, certify third-party proofs or validate every model ranking in the notes.

## 1. What the cheap formal baseline actually buys

The [NEAR release](https://github.com/nearai/putnambench-deepseek/tree/bedec8e43507a398d873f42a2d33b1f543cee50a) describes a single tool-using loop, long contexts and retries. Its 672 IDs include repaired versions of 1974 B1 and 2013 A5. One fix concerns repeated points, the other a change of metric. Report original and patched tracks separately. The stated validation checks differ from an isolated multi-kernel replay. Some extra work, including a parallel Kimi run, was excluded. The published README's different price scenarios are historical estimates.

I grouped the [pinned TSV](https://github.com/nearai/putnambench-deepseek/blob/bedec8e43507a398d873f42a2d33b1f543cee50a/costs.tsv) by problem ID, counted each solved ID once and charged **every listed row**, including failed and overlapping efforts. There are 724 attempts, 672 distinct IDs with a solved flag and three IDs with multiple successes. These are author labels. The script checks the input digest and uses decimal arithmetic.

| Scenario in USD | Total | Mean per ID | Median | Maximum | Top 10 share | Top 34 share |
|---|---:|---:|---:|---:|---:|---:|
| Sum of published costs | 111.85 | 0.1664 | 0.0428 | 11.18 | 42.87% | 64.95% |
| Off-peak proxy | 294.22 | 0.4378 | 0.0792 | 41.89 | 59.05% | 76.62% |
| Peak proxy | 588.44 | 0.8757 | 0.1584 | 83.79 | 59.05% | 76.62% |
| Off-peak with 1% of hits lost | 341.55 | 0.5083 | 0.0811 | 50.33 | 61.27% | 78.56% |
| Off-peak with 5% of hits lost | 530.88 | 0.7900 | 0.0894 | 84.07 | 66.20% | 82.96% |
| Off-peak with all hits lost | 5,027.29 | 7.4811 | 0.2579 | 885.37 | 74.14% | 90.18% |

I used the [DeepSeek price page](https://api-docs.deepseek.com/quick_start/pricing/) as a dated sensitivity model. Per million hit, miss and generated tokens, the off-peak triples in dollars were (0.003, 0.15, 0.60) for Flash and (0.022, 0.66, 1.98) for Pro. Peak doubles all three. Flash now points to a different version. I held behavior and token counts fixed, treated input_tokens as misses and moved the indicated fraction of cached_tokens into misses. Cache share by input tokens is 99.3107% in this file. Treat this as trace accounting, not a guaranteed vendor hit rate. No hardware, review, retrieval or revalidation charges are included.

**The expensive tail matters more than the median.** In the off-peak scenario, 27 Pro attempts cost $186.62 and 697 Flash attempts cost $107.60. Pro saw unusually hard cases. This split cannot establish which model is more efficient. Even eliminating the entire top 34 bills for free would improve total cost by only about 4.3× at constant solves. A 100× improvement would also require changing the common path.

| Off-peak threshold per ID | IDs whose whole recorded bundle fits | Sum of min(bundle, threshold) across all IDs |
|---|---:|---:|
| $0.10 | 399 | $46.39 |
| $0.25 | 577 | $69.57 |
| $0.50 | 627 | $84.84 |
| $1 | 645 | $101.17 |
| $3 | 656 | $142.35 |
| $5 | 661 | $169.39 |

Use these thresholds to choose experiments. They are descriptive. Aggregate rows cannot reveal the first passing call, refunds on cancellation, what a different route would do, or how many additional problems a cap would lose. A policy estimate needs call-level traces and prospective paired trials.

## 2. A small test of Solenoid's own contribution

**Question.** Can we increase the number of checkable answers without another solver call? I used [SciPy's HiGHS interface](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html) to propose one floating answer per instance. All three reconstruction policies see the same solve. Solenoid supplies [the recovery logic](../experiments/lp_pilot.py) and [a separate standard-library checker](../experiments/lp_check.py).

For rational data and unrestricted real variables, maximize cᵀx subject to Ax ≤ b. Recompute feasibility exactly and demand nonnegative multipliers y with Aᵀy = c and bᵀy = cᵀx. Then any feasible z satisfies cᵀz = yᵀAz ≤ yᵀb = cᵀx. This proves optimality for the supplied LP, including fractional optima. No tolerance or reported solver objective enters acceptance.

- **Round** each primal and dual coordinate independently to a fraction with denominator at most 10,000.
- **Slack** selects the n tightest constraints by absolute reported slack. Solve those equations and the transposed system over rationals. Set unused multipliers to zero.
- **Dual** selects by descending absolute dual marginal, breaking ties by slack, then performs the same exact reconstruction. A nonzero multiplier identifies a constraint that supports the bound.

I generated 64 bounded cases each at 4, 8 and 12 variables with a ±5 box, 3n extra dense integer inequalities, positive right-hand sides and random integer objectives. Seeds are 20261218 + n. Then I duplicated every row and its right-hand side. This preserves the mathematics while making a naive choice of independent constraints brittle.

| Variables | Base cases | Round | Slack | Dual | Round after duplication | Slack after duplication | Dual after duplication |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 64 | 53 | 64 | 64 | 53 | 9 | 64 |
| 8 | 64 | 0 | 64 | 64 | 0 | 13 | 64 |
| 12 | 64 | 0 | 64 | 64 | 0 | 11 | 64 |
| Total | 192 | 53 | 192 | 192 | 53 | 33 | 192 |

These are **certificates recovered**, not raw solver accuracy. I added the dual policy after considering duplicate constraints. These are development cases, including 192 paired transformations, not an independent holdout. The denominator cap particularly disadvantages rounding on dense cases. Neither basis heuristic is complete. Zero dual weights, singular active sets, poor scaling or an ill-conditioned solve can yield no certificate. The pilot abstains on failure, infeasibility and unboundedness and does not handle integer constraints. A rational LP relaxation can only supply a bound for an integer problem without an integer witness attaining it.

The check is Python arithmetic inside the pilot process. It assumes trusted problem construction and bounded data. There is no hostile-input isolation, natural-language translation or Lean verification. The next test needs unseen structured sparse, degenerate and badly scaled LPs, exact infeasibility and unboundedness witnesses, and independent replay. Compare with [leanprover/lp](https://github.com/leanprover/lp), which already offers a proof-producing SoPlex path. Adopt the better backend. The part worth keeping across domains is the interface for extracting, repairing, replaying and measuring evidence.

## 3. Corrections to the research narrative

| Decision in the original plan | What the source supports | Change |
|---|---|---|
| Assume the same decomposition ladder for all provers | [NEAR's implementation](https://github.com/nearai/putnambench-deepseek) explicitly describes a simple loop. The [Minimal Agent ablation](https://arxiv.org/html/2602.24273v2) used 100 sampled PutnamBench items. | Keep a strong simple baseline. Log when a decomposition actually saves work. |
| Treat retries as fixed batches | [Cost-quality routing v2](https://arxiv.org/html/2606.04883v2) reports a 28.9% saving at parity accuracy on a selected pool of 85 previously solvable problems split 42/43. Estimates differ between revisions. | Test restart versus repair from matched failed states. Do not extrapolate to open problems. |
| Count the full gain from shorter context | [LEVER v1, §§4–5 and Appendix C.3](https://arxiv.org/html/2610.11862v1) selected cost ranks 51–150, calibrated on 20 and evaluated 80. Under its $3 rule, uniform 90% caching gave 80.0% vs 96.3% solved and $1.44 vs $0.95. Actual hit accounting gave 86.3% vs 96.3% and $1.07 vs $0.90. | The reported savings fall from 34% to 16%. Include actual hits and cancellation waste. Do not multiply by the routing paper's savings. |
| Five clean reviews establish correctness | [Huang and Yang](https://arxiv.org/html/2507.15855v4) report five solved IMO problems out of six, a small competition sample. [Aletheia §3](https://arxiv.org/html/2602.10177) retained 212 of 700. Experts could classify 200, with 137 flawed, 63 technically correct and only 13 meaningful. | Repeated critics share blind spots. Use blinded review and targeted checks. The 68.5% is conditional on that selected research sample. |
| Agreement and mutual implication establish intent | [Formal benchmark audit](https://arxiv.org/abs/2606.29493), [structure-aware equivalence](https://arxiv.org/abs/2610.25018) and [FaithformBench](https://arxiv.org/abs/2608.10916) give distinct failure mechanisms. | Compare definitions and binders locally. Test whether false inputs remain false after translation. |
| Optimize competition solve rate first | [ASyMOB](https://proceedings.mlr.press/v306/shalyt26a.html) tests symbolic perturbations. [SorryDB](https://arxiv.org/abs/2603.02668) tests repository work. [Formal Conjectures](https://arxiv.org/abs/2605.13171) distinguishes known and open research. | Keep separate scoreboards. Include fresh author-written families and project-level holdouts. |
| One online research workflow fits benchmarks | [Epoch's protocol](https://epoch.ai/latest/announcing-frontiermath-erdos) constrains external access and budgets. Literature work is essential in open research. | Physically separate sealed evaluation from assisted research, including memory and retrieval. |

## 4. A real integration constraint

I retrieved each repository's default-branch revision and read its lean-toolchain file. These observed pins are evidence of incompatibility between defaults, not tested build combinations. The top-level repositories returned Apache-2.0 metadata. Native dependencies, corpora and weight licenses need separate review.

| Tool | Revision with toolchain declaration | Observed Lean |
|---|---|---|
| LP | [e87b229](https://github.com/leanprover/lp/blob/e87b229a42a0373e6750f5af17ec409787c42832/lean-toolchain) | 4.33.1 |
| SOS | [fb7ae41](https://github.com/leanprover/sos/blob/fb7ae417609093f04cf0608dc92e9343550c2ae4/lean-toolchain) | 4.33.1 |
| SMT | [6750ec1](https://github.com/ufmg-smite/lean-smt/blob/6750ec1ec0a85716cb5a8c921e09d2ef9d756eb3/lean-toolchain) | 4.36.0 |
| REPL | [da3905e](https://github.com/leanprover-community/repl/blob/da3905e879214ac4327117e92a1cd6f78839a254/lean-toolchain) | 4.38.0-rc1 |
| Plausible | [b6d7642](https://github.com/leanprover-community/plausible/blob/b6d76426a778d5a133956ce483e1f182583dd974/lean-toolchain) | 4.38.0-rc1 |
| Mathlib | [b9bef84](https://github.com/leanprover-community/mathlib4/blob/b9bef846a079e51f9962c51c2e0974e1acb1bf3f/lean-toolchain) | 4.38.0-rc1 |

The local Lean 4.36.0 help advertises sandboxing via bubblewrap and a manifest requirement. The [Lean reference](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) explains proof validation. I checked the CLI interface only. Start with the challenge's toolchain, choose compatible dependency revisions, build the frozen image on Linux, and gate each adapter with a valid and an invalid fixture. Across incompatible versions pass data witnesses and reconstruct locally. Never import another worker's compiled objects as proof.

## Reproduce from the Solenoid directory

The trace script fetches only the pinned public TSV, or accepts a local costs.tsv path. The LP pilot uses an isolated uv environment. No model keys or paid calls are needed.

```sh
python3 experiments/trace_cost.py
uv run --python 3.13 experiments/lp_pilot.py
uv run --python 3.13 --with scipy==1.16.3 python -m unittest discover -s experiments -v
lake +leanprover/lean4:v4.36.0 help comparator
```

Observed on macOS arm64 with Python 3.13 and SciPy 1.16.3 for the LP run. Floating tie choices can vary by build. The acceptance conditions stay exact. The tests include a violation of 10⁻⁴⁰, false dual bounds, changed inputs, a singular hint, zero optimum, and cache repricing.
