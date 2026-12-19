# Solenoid checkpoint · December 18, 2026

**Resumed on December 18, 2026.** The interpreted-answer hardening milestone and the first large correctness/performance expansion are complete. No background jobs or model reruns are queued. See [README](README.md), the [293-item upgrade programme](reports/Solenoid%20math%20harness%20upgrades.md), and [benchmark artifacts](reports/benchmarks/).

## What changed since the README

- The new `ask` command supports bounded English templates, arithmetic stories, simultaneous affine equations, polynomial evaluation, percentages and elementary counting and integer questions. New structured kinds are `calculate`, `integer`, `system` and `question`. See [numeric.py](solenoid/numeric.py) and [language.py](solenoid/language.py).
- English answers have status **interpreted**. The exact calculation is replayable. The translation may be wrong. These answers stay outside the verified cache. For linear systems, a feasible point plus weights on the equations certify a unique target value. Alternate assignments or a contradiction certify other outcomes.
- Local inference is optional. [MLX](solenoid/apple.py) translates to bounded arithmetic and can retry with named steps. The benchmark runner reuses the fixed system prefix. The single-question CLI starts a fresh subprocess for each model call. Rules run without model weights. Never execute model-generated code.
- Interpreted answers now have regression tests for replay, tampering, malformed expressions, named-step dependencies, answer leakage, ambiguous stories and underdetermined or contradictory systems. The general benchmark reports `interpreted_passed` and `interpreted_wrong` separately from checked results. The README documents the new tasks and evidence boundary.
- The adaptive router now learns action outcomes by structural task context with global shrinkage. Attempts record exact routing scores, `stats` exposes aggregated experience, and legacy databases migrate automatically. Exact-task evidence caching remains separate from contextual routing.
- Polynomial derivatives are available as checked structured tasks and interpreted English questions. `compare` reports paired wins, regressions, per-family changes, credit/time speedups and exact yield ratios; benchmarks include per-family scorecards.
- A deep audit added fixes for high-degree rational signs, arithmetic growth, canonical calculus answers, primitive constants, fallback budgeting, cache eviction, concurrent migration, scope isolation, recovery, strict JSON, benchmark integrity and incorrect English quantity selection.
- New checked lanes cover matrix determinants/inverses, maximum independent sets, minimum vertex covers, finite probability/expectation/variance, modular inverses and non-coprime two-equation CRT.
- Stateless persistent workers are now the default; `SOLENOID_FRESH_WORKER=1` retains one-process-per-call execution. On the development suite, pooled and fresh runs both passed 20/20 with 72 credits; summed task time was 57 ms versus 3,336 ms.
- General matrix solve/rank, polynomial GCD and squarefree factorization, strict linear feasibility, and exact rational interval arithmetic are now checked task lanes. Attempts join to final root outcomes, and CLI exit codes have subprocess regression tests.
- The full suite now passes 74 tests, with the opt-in Lean comparator skipped. Ruff passes. The seven-question example benchmark matches all seven labels as interpreted results. No paid inference was used.

## Quick restart

```sh
uv sync --locked
uv run solenoid ask 'Solve 2*x + y = 7, x - y = 2 for x.'
uv run solenoid ask 'What is the greatest common divisor of 72 and 120?'
uv run python -m unittest discover -s tests -v
uv run python experiments/public_bench.py deepmind
```

The dataset loader [pins files and checks digests](experiments/corpus.py). On the original Mac the ignored directory `.solenoid/` contains local model weights, the MLX environment, public dataset caches and raw generations. From a fresh Apple Silicon checkout, create the optional environment and fetch the pinned [4-bit Qwen2.5 1.5B Instruct weights](https://huggingface.co/mlx-community/Qwen2.5-1.5B-Instruct-4bit/tree/8b403126fc14f14cfc99bb4cfa72ecbc129ea677) as follows. No model or dataset files are part of the commit.

```sh
uv venv --python 3.13 .solenoid/mlx
uv pip install --python .solenoid/mlx/bin/python mlx-lm==0.32.2
.solenoid/mlx/bin/python -c 'from huggingface_hub import snapshot_download; snapshot_download("mlx-community/Qwen2.5-1.5B-Instruct-4bit",revision="8b403126fc14f14cfc99bb4cfa72ecbc129ea677",local_dir=".solenoid/qwen",allow_patterns=["*.json","*.safetensors","merges.txt"])'
```

Use the existing environment on the original Mac. The following commands are for a future authorized resumption. The prediction scripts overwrite local JSONL files. Copy them aside before rerunning if needed.

```sh
.solenoid/mlx/bin/python -m solenoid ask 'A factory packs 12 cartons per day. Five items fit inside a carton. How many items can the factory pack in 3 days?' --mlx .solenoid/qwen
.solenoid/mlx/bin/python experiments/predict.py
uv run python experiments/public_bench.py svamp
uv run python experiments/public_bench.py gsm8k
.solenoid/mlx/bin/python experiments/cached.py
.solenoid/mlx/bin/python experiments/confirm.py
```

## Results and limits

| Evaluation | Outcome |
|---|---|
| Persistent versus fresh workers | Identical 20/20 checked results and 72 credits; 57 ms versus 3,336 ms summed task time on one development run. Not a held-out capability claim. |
| [DeepMind interpolation](reports/benchmarks/deepmind.json) | 79,200 / 79,200 on eight selected template families. Each has 10,000 items. The first 100 per family were development data. Deterministic in-process parser and checker only. |
| [SVAMP](reports/benchmarks/svamp.json) | First sample of 160. Direct numeric baseline 74 correct, equation-only 87, rules plus equation 89 with 56 wrong and 15 unknown. |
| [GSM8K](reports/benchmarks/gsm8k.json) | First sample of 64. Direct 4 correct, hybrid 20 with 31 wrong and 13 unknown. |
| [Prefix reuse](reports/benchmarks/cached.json) | Same correct counts on both samples. SVAMP fresh prompt tokens fell from 40,741 to 6,825 and GSM8K from 19,732 to 4,360 versus the uncached hybrid accounting. These are token counts, not dollar savings. |
| [Disjoint confirmation](reports/benchmarks/confirm.json) | With named-step repair, 104/160 SVAMP and 22/64 GSM8K. Repair added only one correct result across 27 additional attempts, with 4 wrong and 22 unresolved. |

These are development experiments, not full leaderboard evaluations. DeepMind is a [mirror](https://huggingface.co/datasets/cesare-montresor/DeepMind-Mathematics-Dataset) of selected [mathematics_dataset](https://github.com/google-deepmind/mathematics_dataset) modules. [SVAMP](https://github.com/arkilpatel/SVAMP) and [GSM8K](https://github.com/openai/grade-school-math) use seeded samples after the first 100 rows. The second sample excludes exact question text from the development and first samples. Related templates and model training contamination remain possible. Prompt wording, token budgets and scoring affect comparisons. The direct baseline extracts the last number. The hybrid is graded on exact rational answer equality. Public runs called the underlying language and checker functions in process, bypassing per-item CLI and ledger overhead.

## Remaining work

1. Investigate incorrect quantity selection, units and the very low return on named-step repair. Compare against a stronger baseline at matched tokens. Keep the two measured samples frozen and reserve new families for subsequent comparisons.
2. Run strict Linux Lean verification and continue Mathlib work separately. No strict Linux run has been completed.
3. Expand held-out evaluation and real local-model telemetry. The current public samples are development experiments, not broad natural-language coverage or leaderboard results.
4. Continue the dependency-ordered [upgrade programme](reports/Solenoid%20math%20harness%20upgrades.md): route-template learning from root outcomes, complete rational solution sets, algebraic-number arithmetic, richer interval expression trees, and stronger sandboxing are the next major slices.

