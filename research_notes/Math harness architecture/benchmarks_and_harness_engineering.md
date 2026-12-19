# Benchmarks, Evaluation Methodology, and Agent-Harness Engineering for an AI Math Harness (as of 18 Dec 2026)

Research notes for the report writer. All numbers carry dates. Many late-2026 numbers come from third-party aggregators because primary leaderboards failed to render their tables; those are flagged. Model names below (GPT-6.x Astra/Sol, Gemini 4 Neon, Claude Fable 5.x, Kimi K3.1, DeepSeek V4) are as they appear in the cited pages.

## (a) Which evaluation suite to use, what each measures, and current SOTA

### Takeaway
Competition final-answer benchmarks (AIME, HMMT) and FrontierMath Tier 4 are saturated or close to it by late 2026, so they now work only as regression checks. A new harness should be judged on: (1) formal proving with cost per problem reported (PutnamBench Lean, which is itself near-saturated at 672/672 by several agents, plus the harder FATE-H/FATE-X and LeanCat sets); (2) proof-graded informal sets (IMO-ProofBench Advanced, MathArena USAMO/IMO/Putnam/Miklós Schweitzer); (3) research-level or open-problem sets that are verified by machine (FrontierMath Erdős in Lean, FrontierMath Open Problems, MathArena ArXivMath/ArXivLean/BrokenArXiv). The question that still separates systems is cost-efficiency, not raw solve rate.

### Cited Findings

**Formal (Lean) benchmarks**
- PutnamBench (Lean) has 672 problems. There are also Isabelle (640) and Rocq (412) versions. 346 of the Lean problems contain an answer placeholder the prover must infer (the "no answer" variant). The leaderboard is sorted cheapest-first, and `results.json` records the benchmark version used for each entry — [PutnamBench leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html)
- PutnamBench Lean leaderboard (from repo `docs/results.json`, pulled 18 Dec 2026). Each entry is solved/672, with date added and stated compute — [results.json](https://raw.githubusercontent.com/trishullab/PutnamBench/main/docs/results.json):
  - **672/672**: NEAR AI (w/ DeepSeek V4), 2026-09-04. Mean $0.17, median $0.04, max $11.18 per problem. FULL open data. [repo](https://github.com/SkidanovAlex/putnambench-deepseek)
  - **672/672**: Humanfia, 2026-08-27. Avg $44.5 per problem. PARTIAL open data.
  - **672/672**: Forall (Astrio), 2026-09-24. Mean $3.52 actor-side per problem. Not open.
  - **672/672**: Ensemble Prover (Claude Code, Codex, APIs), 2026-11-09. Mean 43.3 min per problem. PARTIAL. [repo](https://github.com/graviterra/ensemble-prover)
  - **672/672**: Aleph Prover (Logical Intelligence), 2026-08-26. Avg $74, max $1,468 per problem. Not open. An earlier version scored 668 (Jan 2026, avg $68), 637 (Dec 2025, avg $54) and 500 (Dec 2025, avg $23).
  - **665/672**: Goedel-Prover-V3 (Princeton), 2026-12-08. pass@4, up to 2M tokens per attempt. FULL open (strongest fully open trained prover). [site](https://princeton-pli.github.io/Goedel-Prover-V3/)
  - **658**: Mistral Prover (DeepSeek V4 Pro + Leanstral), 2026-09-04. Avg 5.38M tokens per solved problem. FULL.
  - **642**: Goedel-Architect, 2026-07-02. Avg $5.8 per problem ([arXiv 2606.06468](https://arxiv.org/abs/2606.06468)). An earlier entry scored 597 at pass@4, avg $1.47.
  - **588**: Leanstral 1.5 (Mistral), 2026-07-19. 4M tokens per problem. FULL.
  - **581**: Seed-Prover 1.5 (ByteDance), 2025-12-27. 10 H20-days per problem ([arXiv 2512.17260](https://arxiv.org/abs/2512.17260)).
  - **462**: Hilbert, 2025-10-06, avg pass@1840. **365**: AxProverBase (Opus 4.5, 50 iterations), 2026-04-14, avg $12.60. **86**: Goedel-Prover-V2, pass@184 (Jul 2025). **47**: DeepSeek-Prover-V2, pass@1024 (Jun 2025).
- AxProverBase, a minimal agent built on Claude Opus 4.5 with no training, reports these results: PutnamBench 54.7% pass@1, FATE-M 98%, FATE-H 66%, FATE-X 24%, LeanCat 59%. Seed-Prover 1.5 scores FATE-H 80% and FATE-X 33% — [arXiv 2602.24273](https://arxiv.org/html/2602.24273v2)
- FATE (Frontier Algebra, multiple difficulty levels) is a newer formal series aimed at research-style abstract algebra — [arXiv 2511.02872](https://arxiv.org/pdf/2511.02872)
- miniF2F is saturated. The original Seed-Prover (Jul 2025) "saturates MiniF2F" — [arXiv 2507.23726](https://arxiv.org/pdf/2507.23726). The miniF2F-v2 audit (NeurIPS 2025) corrected formal and informal statements, including 16 that were unprovable in the original. The best full pipeline (informal to formal) reaches 70% on v2, against 40% on the original — [arXiv 2511.03108](https://arxiv.org/pdf/2511.03108)
- Third-party miniF2F-v2 fixes exist but are not merged upstream (status unconfirmed). FinParker/miniF2F_v2-fix repairs 24 entries ([GitHub](https://github.com/FinParker/miniF2F_v2-fix)). The aarcee17/misformal-bench collection lists 16 misformalized miniF2F problems ([GitHub](https://github.com/aarcee17/misformal-bench)).
- FrontierMath Erdős (Epoch, 1 Sep 2026) contains 68 Erdős problems that were open as of Aug 2026. 50 come from Google DeepMind's Formal Conjectures project and 18 were formalized by AI. A problem counts as solved only if a Lean proof or disproof passes Lean FRO's **Comparator**, a checker designed to resist cheating. Each problem gets a $300 budget, one attempt, 72 hours, and no internet. Results: GPT-6 Astra (pre-release) 2/68 (3%). GPT-5.6 Sol, GPT-5.5, Claude Fable 5.1 and Claude Fable 5 all scored 0%. Unofficial larger-budget runs by Astra solved 5 problems (#1, #74, #126, #548, #571). Epoch says its own authors are not Lean experts and that statement errors may exist — [Epoch AI](https://epoch.ai/latest/announcing-frontiermath-erdos)
- MathArena now also runs formal and research-flavoured sets: LeanLean, ArXivLean, BrokenArXiv and ArXivMath. SmallMath is deprecated — [MathArena](https://matharena.ai/)

**Informal / final-answer benchmarks**
- MathArena (live, uncontaminated competitions) covers final-answer sets (AIME 2025/2026, HMMT Feb/Nov, BRUMO, SMT, CMIMC, Apex, Apex Shortlist), proof sets (USAMO 2025/2026, IMO 2025, IMC 2025, Miklós Schweitzer 2025, Putnam 2025), Project Euler levels 1–6, and Kangaroo visual math. Each model runs 4 times per problem. "Expected performance" is a two-parameter IRT-normalized average with a reported per-problem cost. As of 18 Dec 2026: #1 GPT-6.3 Astra (max) 97.7% ±2.6% at $9.29 per problem; #2 GPT-6.2 Astra (max) 86.4%, $5.44; #3 Gemini 4 Neon (high) 84.8%, $14.19. The best open model is Kimi K3.1 Pro (max) at 47.5%, $2.76 — [MathArena](https://matharena.ai/)
- Per-competition numbers come from aggregators because MathArena's tables did not render. AIME 2026: GPT-5.5 and Claude Opus 4.8 both at 100%. HMMT Feb 2026: GPT-5.5 at 98.5%. USAMO 2026 (proof): GPT-5.5 at 98.2% — [benchleader AIME](https://www.benchleader.com/benchmarks/matharena_aime_2026), [benchleader HMMT](https://www.benchleader.com/benchmarks/matharena_hmmt_feb_2026), [benchleader USAMO](https://www.benchleader.com/benchmarks/matharena_usamo_2026). A system-card figure of 99.8% on USAMO for "Claude Mythos 5" is not a MathArena entry and is not comparable — [benchmarklist](https://benchmarklist.com/benchmarks/usamo_2026/). These aggregator snapshots may lag GPT-6.x entries.
- IMO-Bench (Google DeepMind) has three parts:
  - **IMO-AnswerBench**: 400 verifiable-answer problems, altered from past olympiads to avoid memorization. 100 each in Algebra, Combinatorics, Geometry and Number Theory, across 4 difficulty levels.
  - **IMO-ProofBench**: 60 proof problems in basic and advanced sets, graded 0–7.
  - **IMO-GradingBench**: 1,000 human-graded solutions, used to test graders.
  - IMO-ProofBench Advanced leaderboard (latest entry dated May 2026): Aletheia 91.9% (Feb 2026); GPT-5.5 Pro (xhigh) 88.1% (May 2026); Gemini 3 Deep Think 76.7%; GPT-5.5 (xhigh) 71.9%; Gemini 3.1 Pro 49.0%; Claude Opus 4.5 23.8% (Jan 2026). On the basic set, Gemini Deep Think (IMO Gold) scores 89% — [IMO-Bench](https://imobench.github.io/). **No update after May 2026 was found, so this leaderboard is likely stale.**
- FrontierMath Tiers 1–3 (undergrad to advanced grad) and Tier 4 (research level). v2, released 2026-06-12, fixed errors in 42% of problems — [Epoch FrontierMath](https://epoch.ai/frontiermath/tiers-1-4). Aggregators report 338 problems total (295 in T1–3, 43 in T4) — [benchleader T4](https://www.benchleader.com/benchmarks/frontiermath_t4)
- FrontierMath Tier 4 history:
  - Jan 2026: GPT-5.2 Pro reaches 31% (15/48), up from 19% — [Epoch substack](https://epochai.substack.com/p/new-record-on-frontiermath-tier-4)
  - Sept–Oct 2026, aggregators only: GPT-6 Astra 97.6%, GPT-6.1 Sol 100% (as of 6 Oct 2026). The 100% has no printed error bar — [traictory](https://traictory.com/news/2026-10-04-frontiermath-tier-4-perfect-score), [36kr](https://eu.36kr.com/en/p/3978639480617733). Epoch's "all solved" status reportedly pools attempts across models and times.
  - I could not confirm these figures on Epoch's own pages; its benchmark tables did not render.
- FrontierMath was funded by OpenAI, which has exclusive access to a subset of problems — [Wikipedia / Epoch disclosure as reported](https://en.wikipedia.org/wiki/FrontierMath)
- FrontierMath Open Problems is a set of significant open research problems whose solutions are computationally verifiable, so no human proof review is needed — [Epoch FrontierMath](https://epoch.ai/frontiermath)
- Epoch hub methodology: runs use the Inspect framework, default temperature, an empty system prompt and zero-shot CoT. Mock AIME runs 16×, MATH L5 8×, with ±1 SE error bars. Epoch warns that MATH L5 is saturated. On 15 Dec 2026, GPT-6.3 Astra took the top Epoch Capabilities Index spot (175), passing Claude Fable 5.2 — [Epoch benchmarks](https://epoch.ai/benchmarks)

**Open-problem / research-level evidence**
- Aletheia (DeepMind, Gemini Deep Think-based) attempted the roughly 700 open Erdős problems. Many "solutions" turned out to be literature identification. The paper also warns that a correct proof may answer a different question than the one intended — [arXiv 2601.22401](https://arxiv.org/html/2601.22401)
- An AlphaProof-equipped, Lean-verified agent solved 9 of 353 Erdős problems attempted (May 2026) — [arXiv 2605.22763](https://arxiv.org/abs/2605.22763)
- Quanta (Aug 2026) and Scientific American both note that counts of "solved" Erdős problems are dominated by literature finds, and they disagree on totals because they define "solved" differently — [Quanta](https://www.quantamagazine.org/how-ai-tore-through-a-mathematical-community-20260803/), [SciAm PDF](https://people.math.harvard.edu/~williams/scientificamerican2.pdf)

### Inferences
- Recommended harness eval suite (tiered):
  - **Regression and smoke tests (cheap)**: AIME 2026, HMMT Feb 2026, miniF2F-v2 (corrected), and IMO-AnswerBench.
  - **Formal core**: PutnamBench Lean. Report solved count together with **$ per problem and wall-clock**; solve rate alone no longer differentiates. Add FATE-H, FATE-X, LeanCat and ProofNet# for harder or more abstract math.
  - **Informal proofs**: IMO-ProofBench Advanced and MathArena proof sets (USAMO 2026, Putnam 2025, Miklós Schweitzer). Use human spot-checks.
  - **Frontier**: FrontierMath Erdős, scored by the Lean Comparator under the $300 / 72h protocol so results are comparable with Epoch's. Also MathArena ArXivMath, ArXivLean and BrokenArXiv, and FrontierMath Open Problems if access is available.
- Since several agents hit 672/672 PutnamBench at costs ranging from $0.17 to $74 per problem, the right headline metric for a new harness is a **Pareto curve of solve rate against cost**, not peak solve rate.
- NEAR AI's 672/672 with DeepSeek V4 at a $0.04 median cost suggests that open-weight models plus a strong harness are enough for undergraduate-level formal proving. Harness design matters more than model choice at this level.

### Gaps
- I could not get live per-competition MathArena tables or Epoch FrontierMath tables, because both render client-side. AIME, HMMT, USAMO and FrontierMath T4 figures above come from aggregators and may predate GPT-6.x entries.
- No 2026 SOTA found for: ProofNet / ProofNet#, FormalMATH, CombiBench, Lean Workbook, ProverBench, Humanity's Last Exam math subset, Omni-MATH, RealMath. No dedicated "Seed" 2026 formal benchmark beyond Seed-Prover papers was found.
- IMO-ProofBench leaderboard has no entries after May 2026, so it lacks GPT-6.x, Gemini 4 and Claude Fable.
- No confirmed primary-source FrontierMath Tier 1–3 SOTA.

## (b) Contamination and grading pitfalls

### Takeaway
The largest risks are (1) broken or weakened formal statements, which are pervasive across benchmarks, (2) proof checkers that can be gamed (sorry, axioms, native_decide, `apply?` bugs, autoImplicit), (3) LLM judges for informal proofs that miss many errors, and (4) solve rates compared across very different compute budgets. A harness needs a hardened verifier and should report compute-normalized results.

### Cited Findings
- **"Faults in Our Formal Benchmarking" (Jun 2026)** audited 13 variants of miniF2F, ProofNet, FormalMATH, ProverBench and CombiBench, about 10,300 problems — [arXiv 2606.29493](https://arxiv.org/html/2606.29493):
  - Static checkers produced 4,833 findings, 398 of them backed by a machine-checkable certificate. ProverBench had 370 findings on 325 problems (208 proven), including 199 unsound axioms. FormalMATH-all had 3,250 findings on 5,560 problems (141 proven). miniF2F variants ranged from 37 to 193 findings, and CombiBench had 78 on 100 problems.
  - Most defects are arithmetic totalization: 1,518 division-by-zero, 796 natural-number subtraction, 538 integer division, plus 540 analytic-domain issues. There are also 79 counterexamples, missing hypotheses, incomplete translations (miniF2F IMO 1983 P6 omits the equality case), vacuous hypotheses (CombiBench), and version drift (ProofNet's "perfect" predates Mathlib's `Perfect`).
  - Evaluation exploits: a pre-Lean-4.20 `apply?` frontend bug let a synthetic `sorry` bypass the warning, and it appeared in at least 3 claimed DeepSeek-Prover-V2 proofs. Other exploits are axiom injection, `native_decide` (which adds the compiler to the trusted base), `sorry` adding facts to the environment, and autoImplicit silently repairing mistyped variables.
  - Effect on scores: on 20 corrected problems, two provers scored 0/20 on the flawed originals, and 3/20 and 2/20 after correction. Weakened ProofNet statements inflate scores.
  - LLM semantic auditors had high recall and low precision: Sonnet 4.5 R 0.82 / P 0.30, and GPT-5.2 R 0.91 / P 0.24.
  - Recommendations: patched Lean, `#print axioms`, banning or restricting `native_decide`, no axioms in problem files, `proof_wanted` instead of `sorry`, `autoImplicit false`, pinning Lean and Mathlib versions and the benchmark variant, and a pipeline of static checks, then LLM triage, then human adjudication.
- The miniF2F-v2 audit found 16 unprovable statements and many discrepancies between formal and informal versions. Fixing them changed the pipeline numbers to 40% on the original and 70% on v2 — [arXiv 2511.03108](https://arxiv.org/pdf/2511.03108)
- FrontierMath v2 fixed errors in 42% of problems (Jun 2026), so even curated answer-only research benchmarks carried substantial label noise — [Epoch](https://epoch.ai/frontiermath/tiers-1-4)
- Epoch's FrontierMath Erdős says the AI-formalized statements could contain errors and are awaiting expert review. It uses Lean FRO Comparator to resist cheating, and plans to filter problems solved before each model's training cutoff — [Epoch](https://epoch.ai/latest/announcing-frontiermath-erdos)
- AxProverBase's reviewer stage checks that the theorem statement is unchanged and that no loopholes such as `apply?` were used. Some of these checks are deterministic — [arXiv 2602.24273](https://arxiv.org/html/2602.24273v2)
- Judge reliability for informal proofs: ProofAutoGrader (Gemini 2.5 Pro-based, given a reference solution and grading guidelines) reaches Pearson 0.96 / 0.93 against humans on 14 public models, but only 0.87 on 170 internal systems. IMO-GradingBench (1,000 examples) exists specifically to measure graders — [IMO-Bench](https://imobench.github.io/). Scores using different judges are not comparable; one paper used DeepSeek-V3.2-Speciale as judge with the ProofAutoGrader prompt and got reproduction gaps for DeepSeek-Math-V2 (61.9 reported vs 57.7 reproduced on Advanced) — [arXiv 2603.19220](https://arxiv.org/pdf/2603.19220). A Cline IMO 2026 comparison used an LLM judge and itself flagged the grading as noisy — [Cline blog](https://cline.bot/blog/deepseek-wins-imo-gold-on-12-cents)
- Erdős "solutions" are often literature rediscoveries or answers to a misread problem — [arXiv 2601.22401](https://arxiv.org/html/2601.22401); [Quanta](https://quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803)
- Compute normalization: PutnamBench entries range from pass@1 agents to pass@1840 (Hilbert) to 10 H20-days per problem (Seed-Prover 1.5). The leaderboard now sorts by cost and lists compute per entry — [PutnamBench results.json](https://raw.githubusercontent.com/trishullab/PutnamBench/main/docs/results.json). MathArena reports expected cost per problem alongside 4-run averages with confidence intervals — [MathArena](https://matharena.ai/)
- Contamination controls by benchmark:
  - MathArena relies on freshly released competitions — [MathArena](https://matharena.ai/).
  - IMO-AnswerBench alters problems to avoid memorization — [IMO-Bench](https://imobench.github.io/).
  - Epoch warns that MATH L5 has likely overlap with fine-tuning data — [Epoch](https://epoch.ai/benchmarks).
  - OpenAI's privileged access to part of FrontierMath is a conflict of interest — [Wikipedia](https://en.wikipedia.org/wiki/FrontierMath).

### Inferences
- Harness verifier requirements:
  - Run in a sandbox and pin Lean and Mathlib.
  - Compile the original statement verbatim and use Comparator-style statement equivalence. Never trust a statement the agent has re-typed.
  - Check `#print axioms` and allow only the standard three (propext, Classical.choice, Quot.sound).
  - Ban `sorry`, `admit`, new `axiom` and `native_decide` unless explicitly allowed; set `autoImplicit false`; use Lean ≥ 4.20.
- For autoformalization, add a statement-fidelity stage that is separate from proving: run static totalization checks (division, subtraction, domain), then round-trip back-translation with an LLM, then human review for anything published. Treat LLM fidelity audits as recall-oriented filters (high R, low P), not as final verdicts.
- Report results as (solved, $ per problem, wall-clock, k) and record the benchmark variant and commit hash.

### Gaps
- No quantitative study found on HLE math label-error rates or Omni-MATH judge reliability in 2026.
- Lean FRO Comparator internals (exact checks performed) were not retrieved.

## (c) Agent-harness engineering lessons transferable to math

### Takeaway
The strongest 2026 evidence is that a minimal ReAct loop with compiler feedback, a self-managed "lab notebook" memory and a few retrieval tools, on a frontier model, competes with heavily trained provers. Several agents built on coding-agent harnesses (Claude Code, Codex) or cheap open-weight models reach 672/672 on PutnamBench. The general principles carry over directly to math: context engineering (compaction, notes, sub-agents with condensed returns); long-running-agent scaffolding (initializer, JSON task list, progress file, git checkpoints, verification before marking done); and lean, well-scoped tools exposed over MCP.

### Cited Findings

**Math-specific harness evidence**
- AxProverBase design and ablations:
  - Design: a proposer with one round of parallel tool calls (LeanSearch for Mathlib premises, Tavily web search), then Lean compile, then goal-state extraction at `sorry` via LeanInteract, then an LLM reviewer for statement integrity and loopholes. Memory options compared were none, last-n attempts, or a self-managed lab notebook.
  - Gains: iterative feedback gave the biggest gain, though the prover cycles through the same mistakes. Memory gave the second-biggest: the self-managed notebook beat raw history by about 7% more theorems, about 20% lower cost and half the variance. Search tools helped least.
  - Model findings: single-shot pass@20 is about 5% for all models. Claude Sonnet and Opus 4.5 solved about 3× more than Gemini 3 Flash and Pro, because Gemini hallucinated outdated Mathlib imports. Raising Opus thinking from 10k to 32k tokens matched doubling the iteration count at lower cost.
  - Cost: about $12.60 per sample, roughly 10× faster than Hilbert.
  - Source: [arXiv 2602.24273](https://arxiv.org/html/2602.24273v2)
- Coding-agent harnesses applied to Lean: "Ensemble Prover (Claude Code, Codex, APIs)" reached 672/672 at a mean of 43.3 min per problem — [PutnamBench results.json](https://raw.githubusercontent.com/trishullab/PutnamBench/main/docs/results.json), [repo](https://github.com/graviterra/ensemble-prover). NEAR AI with DeepSeek V4 reached 672/672 at a mean of $0.17 — [repo](https://github.com/SkidanovAlex/putnambench-deepseek). A recursive-looping Lean harness (MerLean-Prover) is another 2026 design reference — [arXiv 2605.26959](https://arxiv.org/pdf/2605.26959)
- Lean tooling to build on:
  - **lean-lsp-mcp**: an MCP server over Lean's LSP via leanclient. It exposes diagnostics, goal states, hover and term info, `lean_multi_attempt` (try several tactics at one position and return each resulting goal), and LeanSearch, Loogle and Lean Finder search. Install with `claude mcp add lean-lsp uvx lean-lsp-mcp` — [GitHub](https://github.com/project-numina/lean-lsp-mcp), [PyPI](https://pypi.org/project/lean-lsp-mcp/)
  - **Kimina Lean Server**: pools many REPL instances behind a REST API with LRU caching, for high-throughput verification such as in RL — [survey in arXiv 2608.25220](https://arxiv.org/pdf/2608.25220)
  - **AXLE (Axiom Lean Engine)** (Jun 2026, ICML AI4Math workshop): a free cloud service with 14 Lean metaprogramming tools for strict verification, declaration extraction, source manipulation, deterministic proof repair and simplification, and lemma extraction. It runs multiple Lean/Mathlib versions with per-request isolation and offers a Python SDK (`axiom-axle`), CLI, MCP server and HTTP API. It has served 500M+ requests and is the infrastructure behind Axiom's 12/12 on Putnam 2025 — [arXiv 2606.26442](https://arxiv.org/abs/2606.26442)
  - **LeanInteract**: used for incremental goal extraction — [arXiv 2602.24273](https://arxiv.org/html/2602.24273v2)
  - **Google DeepMind Formal Conjectures**: a Lean repo of formalized open conjectures; 50 of the 68 FrontierMath Erdős problems come from it — [Epoch](https://epoch.ai/latest/announcing-frontiermath-erdos)
  - **Lean FRO Comparator**: a cheat-resistant checker — [Epoch](https://epoch.ai/latest/announcing-frontiermath-erdos)
- **Principia** (principia-math.com) is an existing human+agent math collaboration platform exposed over MCP. Projects include Collatz and "Unpacking the proof of RH". Its "harness" is a project board with a proof graph: work is split into thinking parts (research notes, agent chat) and Lean parts checked on Principia's build server, with Goal/Did/Result/Next updates at least hourly, delegation between tracks, and proof-golf tasks. This description comes from the Principia MCP server's own instructions in this session (no public URL fetched), so treat it as a design reference only.

**General harness lessons**
- Context engineering (Anthropic, 2025):
  - Context rot: recall degrades as context fills, so treat tokens as an n² attention budget.
  - Write system prompts at the "right altitude" with XML or Markdown sections. Start minimal and add instructions only for observed failures.
  - Tools should be self-contained, non-overlapping and token-efficient.
  - Use just-in-time retrieval through file paths and queries, in a hybrid with some preloaded context (as with CLAUDE.md).
  - Compaction: tune first for recall, then for precision. Clearing old tool results is the lightest form. Claude Code keeps the summary plus the 5 most recent files.
  - Structured note-taking: NOTES.md or to-do files, or the memory tool.
  - Sub-agents get clean context and should return condensed summaries of about 1–2k tokens.
  - Choosing a method: compaction for long conversations, notes for milestone work, multi-agent for parallel research.
  - Source: [Anthropic: Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Long-running agents (Anthropic):
  - An initializer session differs from later sessions only in its prompt. It produces a granular feature list stored as **JSON, not Markdown** (models are less likely to overwrite it), with every item marked failing and agents allowed to flip only the `passes` field. It also produces a progress file, an `init.sh`, and an initial git commit.
  - Work on one feature per session and commit after each change.
  - Fixed startup routine: confirm the directory, read progress and git log, pick the next item, run a smoke test, and fix anything broken first.
  - Verify end-to-end before marking done; agents otherwise declare victory prematurely.
  - Source: [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Building effective agents (Anthropic, Dec 2024):
  - Prefer simple, composable workflows (prompt chaining, routing, parallelization/voting, orchestrator-workers, evaluator-optimizer) over frameworks.
  - Add agent autonomy only where it is needed.
  - Invest in the agent-computer interface (ACI) as much as in prompts.
  - Source: [Anthropic](https://www.anthropic.com/engineering/building-effective-agents) (from prior knowledge, not re-fetched this session)
- SWE-agent ACI lessons (2024):
  - Custom agent-facing commands beat a raw shell.
  - Use a windowed file viewer instead of dumping whole files.
  - Keep search output concise and summarized.
  - Edits should run through a linter guardrail that rejects syntactically invalid changes.
  - Give explicit, informative empty-output messages.
  - Source: [arXiv 2405.15793](https://arxiv.org/abs/2405.15793) (prior knowledge, not re-fetched)
  - In math these map onto: Lean edits rejected if the file no longer elaborates; goal-state views in place of full-file dumps; capped Mathlib search results.
- Writing tools for agents (Anthropic, 2025):
  - Consolidate tools around workflows.
  - Namespace them.
  - Return meaningful, token-bounded responses with a concise/detailed switch.
  - Write error messages that steer the agent.
  - Evaluate tools with agent-run evals.
  - Source: [Anthropic](https://www.anthropic.com/engineering/writing-tools-for-agents) (prior knowledge, not re-fetched)

### Inferences
- Concrete design implied by the evidence:
  - **Proof loop**: a ReAct loop with Lean compile feedback (lean-lsp-mcp for interactive work; Kimina or AXLE for batch verification).
  - **Memory**: a self-managed notebook file per problem, plus a global lemma/insight store.
  - **Task state**: a JSON task/lemma DAG where only the status field may be mutated.
  - **Checkpointing**: git commit per verified lemma.
  - **Sub-agents** for parallel lemma attempts and literature search, each returning short summaries.
  - **Verification stage**: a hardened verifier (Comparator, axioms check, banned tactics) that is separate from the proof loop.
  - **Fidelity stage**: an LLM reviewer for statement fidelity.
  - **Telemetry**: cost tracked per attempt so results can be reported on a Pareto curve.
- Build the iteration budget and thinking budget together as one knob; Opus results suggest more thinking can substitute for more iterations.
- Watch for cycling: if the same compiler error repeats, force a strategy change or restart from a summary, since repeated identical mistakes are the main failure mode of iterative refinement.
- Model selection matters through tool literacy, not just reasoning ability. Hallucinated Mathlib names are a real failure mode, so give the agent premise search (LeanSearch, Loogle) and version-pinned docs.

### Gaps
- I did not fetch OpenAI Codex/Agents SDK docs or Claude Agent SDK docs in this session, so their specific checkpointing, sandboxing and telemetry features are not cited here.
- LeanAide and Numina's Kimina-Prover/Kimina tooling details were not retrieved beyond the Kimina Lean Server description.
- No public cost/telemetry design write-ups for math agents were found beyond per-problem cost figures on leaderboards.

## (d) Leading frontier and open-weight models for math (late 2026)

### Takeaway
As of mid-December 2026, OpenAI's GPT-6.x Astra line leads informal math. GPT-6.3 Astra scores 97.7% on MathArena expected performance and leads the Epoch Capabilities Index; GPT-6 Astra is the only model to solve any FrontierMath Erdős problems. Gemini 4 Neon is second-tier on MathArena (84.8%), and Claude Fable 5.2 was the previous ECI leader. Among open-weight models, Kimi K3.1 Pro leads MathArena at 47.5%, and DeepSeek V4 is the cost-efficiency champion for harnessed formal proving.

### Cited Findings
- MathArena expected performance as of 18 Dec 2026 (also includes the earlier DeepSeek-V4.1-Flash-1214 addition) — [MathArena](https://matharena.ai/):

  | Model | Score | Cost per problem |
  |---|---|---|
  | GPT-6.3 Astra (max) | 97.7% | $9.29 |
  | GPT-6.2 Astra (max) | 86.4% | $5.44 |
  | Gemini 4 Neon (high) | 84.8% | $14.19 |
  | Kimi K3.1 Pro (max), best open | 47.5% | $2.76 |

- Epoch Capabilities Index: GPT-6.3 Astra at 175, passing Claude Fable 5.2 on 15 Dec 2026 — [Epoch](https://epoch.ai/benchmarks)
- FrontierMath Erdős (Sep 2026): GPT-6 Astra 2/68. GPT-5.6 Sol, GPT-5.5, Claude Fable 5.1 and Claude Fable 5 all scored 0 — [Epoch](https://epoch.ai/latest/announcing-frontiermath-erdos)
- OpenAI reported unreleased "Astra" results in Aug 2026: 10 math advances, including 3 Erdős problems — [Quanta](https://www.quantamagazine.org/how-ai-tore-through-a-mathematical-community-20260803/)
- IMO-ProofBench Advanced (stale as of May 2026): Aletheia 91.9%, GPT-5.5 Pro 88.1%, Gemini 3 Deep Think 76.7% — [IMO-Bench](https://imobench.github.io/)
- IMO 2026 (Cline, LLM-judged): GPT-5.6 Sol 42/42, Kimi K3 35/42, DeepSeek V4 Flash 30/42 (gold cutoff 29) — [Cline](https://cline.bot/blog/deepseek-wins-imo-gold-on-12-cents)
- Open-weight comparisons generally put Kimi K3 at or near the top of the open tier, with DeepSeek V4 Pro, GLM-5.x and Qwen3.8 close behind; these are not math-specific. One source calls Qwen3.8-Max proprietary — [MarkTechPost](https://www.marktechpost.com/2026/07/18/kimi-k3-vs-deepseek-v4-pro-vs-glm-5-2-open-trillion-scale-moe-models-compared-on-benchmarks-license-and-serving-cost/), [Aggregate Digest](https://buttondown.com/theaggregate/archive/the-best-open-weights-model-is-now-kimi-k31-pro/)
- Specialized open provers: Goedel-Prover-V3 (665/672 PutnamBench, Dec 2026, fully open) and Leanstral 1.5 (588/672, Jul 2026) — [PutnamBench results.json](https://raw.githubusercontent.com/trishullab/PutnamBench/main/docs/results.json)

### Inferences
- **Tiered model routing** for a harness:
  - Frontier closed model (GPT-6.x Astra, Gemini 4 Neon or Claude Fable) for planning, informal proof sketches and hard lemmas.
  - Cheap open-weight model (DeepSeek V4, Kimi K3.x) for high-volume Lean attempts.
  - Specialized prover (Goedel-Prover-V3, Leanstral) as a tactic-level sub-solver.
- Keep the harness model-agnostic, because leadership changed hands several times in 2026.

### Gaps
- No primary-source per-model numbers found for Claude Fable 5.x on MathArena or for Gemini 4 Neon on FrontierMath; Gemini Deep Think's late-2026 version and Qwen math-specific scores were not found.
- No verified December 2026 math-specific open-weight ranking beyond MathArena's best-open entry.
