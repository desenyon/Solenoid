# Formal (Lean 4) Theorem Proving Systems and Agentic Proving Pipelines (state as of Dec 2026)

Notes for builders of a new math harness. Every claim carries a source URL. Items marked **[recall, not re-verified this session]** come from well-known papers whose URLs are given. Their numbers should be checked before they are quoted as final. Dates and arXiv IDs from late 2026 search hits were sometimes inconsistent. Where that happened, it is flagged.

---

## 1. System-by-system: architecture, techniques, benchmark numbers

### Takeaway
By late 2026 the field has split into three tiers:
- **(a) Fine-tuned open whole-proof provers (7B–671B).** DeepSeek-Prover-V2, Goedel-Prover-V2, Kimina, BFS-Prover-V2. These reach about 85–95% on miniF2F, but only about 10% on PutnamBench.
- **(b) Hierarchical, agentic systems.** These run decomposition, Lean-in-the-loop repair and retrieval, either around specialized provers (Seed-Prover 1.5, Hilbert, Aristotle, AlphaProof) or around frontier general LLMs (Delta Prover, Numina-Lean-Agent, Aleph, Humanfia). They reach 70–99% on PutnamBench.
- **(c) Large-scale autoformalization systems** (Gauss, Aristotle) applied to research mathematics.

The PutnamBench frontier moved from about 10% (mid-2025 open models) to 88% (Seed-Prover 1.5, Dec 2025), then 99.4% (Aleph + GPT-5.2), then a claimed 670/672 (Humanfia + GPT-5.5, Aug 2026).

### Cited Findings

**AlphaProof (Google DeepMind, Nature, Nov 2025)**
- AlphaZero-inspired agent that learns to find formal Lean proofs by RL. It was trained on millions of auto-formalized problems. For the hardest problems it uses **Test-Time RL (TTRL)**: it generates and learns from many problem variants at inference time — [Google Research pub page](https://research.google/pubs/olympiad-level-formal-mathematical-reasoning-with-reinforcement-learning/); paper: [Nature s41586-025-09833-y](https://www.nature.com/articles/s41586-025-09833-y)
- Per-problem compute figures in Table 1 cover inference only and exclude the amortized main RL training cost — [Nature Table 1](https://www.nature.com/articles/s41586-025-09833-y/tables/1) (behind a paywall redirect; seen via search snippet)
- Secondary reports: about 80,000 TPU-days for main training, a 3B-parameter encoder-decoder, and TTRL taking about 2–3 days of compute per problem. These are **secondary and unverified** — [36kr](https://eu.36kr.com/en/p/3551243830589575)
- The supplementary material gives the SFT fraction (10% main RL, 25% TTRL) and training steps (1M vs 2.5M) — [Nature SI PDF](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41586-025-09833-y/MediaObjects/41586_2025_9833_MOESM1_ESM.pdf)
- Mathematicians reportedly found it strong on concepts already in Mathlib but weak on brand-new definitions (secondary) — [36kr](https://eu.36kr.com/en/p/3551243830589575)
- A 2026 paper uses AlphaProof as a focused proof tool inside a broader agentic system — [arXiv 2605.22763](https://arxiv.org/pdf/2605.22763)
- Not open source (no weights or code). IMO 2024: 4/6 combined with AlphaGeometry 2, silver level **[recall]** — [DeepMind blog](https://deepmind.google/discover/blog/ai-solves-imo-problems-at-silver-medal-level/)

**DeepSeek-Prover V1.5 / V2 (DeepSeek)**
- V1.5: RL from proof-assistant feedback plus RMaxTS (an MCTS variant over whole-proof generation with truncate-and-resume). miniF2F about 63.5%, ProofNet about 25.3% **[recall]** — [arXiv 2408.08152](https://arxiv.org/abs/2408.08152)
- V2: DeepSeek-V3 writes a natural-language proof sketch and at the same time formalizes it into Lean with `sorry` placeholders. A 7B prover then recursively solves the subgoals. The solved subgoals plus the CoT become cold-start data, followed by RL — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801); [GitHub](https://github.com/deepseek-ai/DeepSeek-Prover-V2)
- miniF2F-test: 82.4% at pass@32 and 88.9% at pass@8192. PutnamBench: 49/658. ProverBench (325 problems): on the AIME 24–25 subset, the formal prover solved 6/15 vs 8/15 for informal DeepSeek-V3 — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801)
- Open weights (7B and 671B) — [GitHub](https://github.com/deepseek-ai/DeepSeek-Prover-V2)

**Goedel-Prover V2 (Princeton et al., ICLR 2026)**
- Three techniques:
  - **Scaffolded data synthesis**: generates synthetic tasks of increasing difficulty.
  - **Verifier-guided self-correction**: the model revises its proof using Lean compiler feedback.
  - **Model averaging**: merges checkpoints to recover the diversity lost in RL.
  - [arXiv 2508.03613](https://arxiv.org/abs/2508.03613); [ICLR 2026](https://iclr.cc/virtual/2026/poster/10007912)
- 32B: miniF2F 88.1% at pass@32, 90.4% with 2 rounds of self-correction. PutnamBench: 43 at pass@32, 57 with self-correction, 86 at pass@184 with self-correction. 8B: 84.6% miniF2F at pass@32, beating DeepSeek-Prover-V2-671B — [arXiv 2508.03613](https://arxiv.org/abs/2508.03613)
- The HF card's figures differ slightly (8B at 83.0%; PutnamBench 64 at pass@64 with self-correction) — [HF Goedel-Prover-V2-32B](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-32B)
- Open weights for 8B and 32B — [HF 8B](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-8B)
- 2026 follow-up: **Goedel-Architect**, blueprint generation and refinement — [arXiv 2606.06468](https://arxiv.org/pdf/2606.06468) (abstract not read; numbers unknown)

**Kimina-Prover (Numina + Moonshot/Kimi)**
- Preview: large-scale RL from Qwen2.5-72B using a "formal reasoning pattern" (think-then-Lean). miniF2F 80.7% at pass@8192 — [arXiv 2504.11354](https://arxiv.org/html/2504.11354v1)
- The later Kimina-Prover 72B release reported about 92% miniF2F using test-time RL and error-fixing **[recall, not re-verified]** — [HF org AI-MO](https://huggingface.co/AI-MO)
- Weights are open (distilled 1.5B/7B and 72B). The Kimina Lean Server, a fast batched REPL verifier, is open — [GitHub kimina-lean-server](https://github.com/project-numina/kimina-lean-server) **[recall]**

**Numina-Lean-Agent (Project Numina, Jan 2026; ICML 2026)**
- Claude Code running Claude Opus 4.5, plus a custom MCP server (Numina-Lean-MCP) for Lean interaction, theorem retrieval and informal proving. There is no domain-specific fine-tuning — [arXiv 2601.14027](https://arxiv.org/abs/2601.14027v1)
- Solved **12/12 Putnam 2025**. That matches AxiomProver and beats Aristotle by 2 problems. On the hardest problem (A5) a subagent mechanism decomposed the proof into subgoals — [arXiv 2601.14027](https://arxiv.org/html/2601.14027v1); [Zulip](https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/Numina-Lean-Agent.20solves.2012.20problems.20on.20Putnam2025.html)
- Code open: github.com/project-numina/numina-lean-agent — [arXiv 2601.14027](https://arxiv.org/abs/2601.14027v1); [PMLR v306](https://proceedings.mlr.press/v306/liu26gp.html)
- Later Numina work: **Numina Fuse**, interactive autoformalization in Lean 4 — [arXiv 2610.33860](https://arxiv.org/pdf/2610.33860) (not read)

**ByteDance Seed-Prover 1.0 → 1.5; BFS-Prover V1/V2**
- Seed-Prover 1.0 (Jul 2025): lemma-style whole-proof generation, iterative refinement with Lean feedback, and test-time scaling. Its IMO 2025 entry fully solved 4/6 and partially solved a fifth over 3 days, an officially recognized silver — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture); [arXiv 2507.23726](https://www.arxiv.org/abs/2507.23726)
- Seed-Prover 1.5 (Dec 2025) has three layers:
  - **Agentic Prover**: Lean is a core tool, alongside Mathlib search, Python execution for checking conjectures, and incremental lemma verification with a store of proven lemmas.
  - **Sketch Model**: turns a natural-language proof into a lemma-style Lean sketch.
  - **Natural Language Prover**: gives high-level intuition.

  Lemmas are proved in parallel, and lemmas that are too hard are decomposed recursively — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
- Training: large-scale agentic RL with a binary Lean-compiler reward; training-set success rose from about 50% to about 90%. The Sketch Model is rewarded only if three checks pass: Lean structural verification, an NL-prover check of each lemma, and a long-CoT rubric score — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
- Results: PutnamBench 88% (87.9% in Table 2), Fate-H 80%, Fate-X 33%. Putnam 2025: 11/12 in 9 hours. IMO 2025: P1–P5 in 16.5 hours (35/42). Compute is about 0.4 GPU-days per problem at pass@8×8 (blog), but the report's table says about 10 H20-days per problem. **The two sources conflict** — [arXiv 2512.17260](https://arxiv.org/abs/2512.17260v1); [Zulip](https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/Seed.20Prover.201.2E5.20proves.2011.20.2F.2012.20Putnam.202025.20in.209.20hours.html)
- Weights are not released. Putnam 2025 proofs are on GitHub (ByteDance-Seed/Seed-Prover); an API is "planned" — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
- BFS-Prover (V1): a step-level tactic prover using best-first search, with expert iteration and DPO from compiler feedback — [arXiv 2502.03438](https://arxiv.org/html/2502.03438v3)
- BFS-Prover-V2 (NeurIPS 2025): multi-turn off-policy RL plus a multi-agent tree search with a planner. miniF2F 95.08% and ProofNet 41.4% *with* the planner; the 32B scores 86.1% without it and the 7B 82.4%. Open weights — [arXiv 2509.06493](https://arxiv.org/abs/2509.06493v2); [HF BFS-Prover-V2-7B](https://huggingface.co/ByteDance-Seed/BFS-Prover-V2-7B); [project page](https://bfs-prover.github.io/V2)

**Apple Hilbert (Sep 2025; ICLR 2026)**
- Four components:
  - an informal reasoning LLM;
  - a specialized Lean prover LLM;
  - the Lean verifier;
  - a semantic theorem retriever.

  The control flow:
  1. Try the prover directly.
  2. On failure, decompose into subgoals and try prover-then-reasoner ("shallow solve").
  3. Recurse until every subgoal is closed.

  [arXiv 2509.22819](https://arxiv.org/html/2509.22819v1); [Apple ML](https://machinelearning.apple.com/research/hilbert)
- PutnamBench 462/660 (70.0%), vs SeedProver 1.0 at 50.4%, a 422% improvement over the best public baseline. miniF2F 99.2% — [arXiv 2509.22819](https://arxiv.org/html/2509.22819v1); [ICLR 2026](https://iclr.cc/virtual/2026/poster/10010497)
- Code is said to be available (link in the arXiv abstract) — [arXiv 2509.22819](https://arxiv.org/abs/2509.22819?context=cs)

**Harmonic Aristotle**
- Three parts:
  - Lean proof search;
  - an informal reasoning system that generates and formalizes lemmas;
  - a dedicated geometry solver.

  It achieved gold-medal-equivalent formal performance at IMO 2025 (5/6) — [arXiv 2510.01346](https://arxiv.org/abs/2510.01346); [HTML](https://arxiv.org/html/2510.01346v1)
- Putnam 2025: 10/12, two fewer than AxiomProver and Numina-Lean-Agent — [arXiv 2601.14027](https://arxiv.org/html/2601.14027v1)
- Erdős problems:
  - Nov 2025: Aristotle proved Erdős #124 by itself. Commenters called it short and competition-like — [Zulip](https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/Erdos.20124.20AI.20Solution.html)
  - Jan 2026: Erdős #728 was resolved with GPT-5.2 Pro supplying the strategy and Aristotle producing the Lean proof. It was described as the first autonomous AI resolution of an open Erdős problem — [arXiv 2601.07421](https://arxiv.org/abs/2601.07421v5)
- A public API/app exists (aristotle.harmonic.fun; Python SDK `aristotlelib`) **[recall, not re-verified]** — [Harmonic](https://harmonic.fun)

**Axiom Math AxiomProver**
- Putnam 2025: **12/12 in Lean 4.21.0**. Eight were solved during the competition window; the other four came in the following days. Proofs are on Lean Reservoir. Different copies of the repo **disagree** about which four were late — [Reservoir AxiomMath/Putnam2025](https://reservoir.lean-lang.org/@AxiomMath/Putnam2025); [Zulip](https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/AxiomProver.20solves.20Putnam.202025.html)
- The architecture is not public (closed).
- **Do not confuse it with "Ax-Prover"** (arXiv 2510.12787). That is a different multi-agent, MCP-based Lean system (authors include Del Tredici and Englund), and **arXiv withdrew the paper** as not meeting research-quality standards — [arXiv 2510.12787](https://arxiv.org/abs/2510.12787). One PutnamBench-related listing gives an "AxProverBase" at 54.7% pass@1 — [search summary of arXiv 2602.24273 related listings](https://arxiv.org/pdf/2602.24273) (weak source)

**Math Inc Gauss (autoformalization agent)**
- Strong PNT formalized in about 3 weeks (Sep 2025), roughly 25k lines **[recall, not re-verified]** — [math.inc/gauss](https://www.math.inc/gauss)
- Sphere packing, dimension 8:
  - Gauss proved all remaining results in about 5 days, where the team had estimated about 6 more months. Formal verification was completed in Feb 2026 — [arXiv 2604.23468](https://arxiv.org/html/2604.23468v3); [Lean community blog](https://leanprover-community.github.io/blog/posts/SpherePacking-1)
  - Dimension 24 was autoformalized from the paper alone in about 2 weeks. The project grew from 70k to about 200k lines — [gwern mirror of Math Inc post](https://gwern.net/doc/math/2026-03-mathinc-completingtheformalproofofhigherdimensionalspherepacking.html)
- Caveats:
  - Maintainers say not all results were PRed, and that "at some point, we stopped hearing from them."
  - The code was hard to read, and parts are being re-formalized by hand.

  [arXiv 2604.23468](https://arxiv.org/pdf/2604.23468); [CMU](https://www.cmu.edu/mcs/news-events/2026/0908-hariharan-fields-formalizing-proofs); [Sci Am](https://www.scientificamerican.com/article/what-happens-when-ai-starts-checking-mathematicians-work); [IEEE Spectrum](https://spectrum.ieee.org/ai-proof-verification)

**Delta Prover (Jul 2025)**
- Uses stock Gemini 2.5 Pro with no fine-tuning. It combines iterative proof repair with **reflective decomposition** (when repair fails, split into sub-problems), followed by automatic proof consolidation — [arXiv 2507.15225](https://arxiv.org/html/2507.15225v1)
- miniF2F-test 95.9% at a budget of 16,384 API calls; 85% on the miniF2F IMO subset. On IMO 2019 P1, pure repair failed after 1024 calls, while decomposition created 83 sub-problems — [arXiv 2507.15225](https://arxiv.org/html/2507.15225v1)
- A Zulip comment suggests Seed-Prover's test-time strategy extends Delta's approach (informal, unverified) — [Zulip](https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/Delta.20Prover.html)

**APOLLO (compiler-guided repair)**
- A modular pipeline:
  - an LLM proof goes to Lean;
  - agents fix syntax, isolate failing sub-lemmas and call automated solvers;
  - the LLM re-proves only the failing parts.

  Reported results:
  - 84.9% miniF2F among sub-8B models, with a sampling budget under 100;
  - Goedel-Prover-SFT lifted to 65.6% with far fewer samples;
  - o3-mini/o4-mini lifted from single digits to over 40% (samples cut from 25,600 to a few hundred).

  [arXiv 2505.05758](https://arxiv.org/abs/2505.05758v5); [HTML v4](https://arxiv.org/html/2505.05758v4)

**DSP / Lean-STaR / InternLM-StepProver / StepFun** **[recall, not re-verified]**
- DSP (Draft, Sketch, Prove): an informal proof draft becomes a formal sketch with open conjectures, which automated provers (Sledgehammer, Isabelle) then close. It is the ancestor of every `have … := by sorry` sketch pipeline — [arXiv 2210.12283](https://arxiv.org/abs/2210.12283)
- Lean-STaR: interleaves informal "thoughts" before each tactic and trains with expert iteration — [arXiv 2407.10040](https://arxiv.org/abs/2407.10040)
- InternLM2.5-StepProver: step-level prover plus critic model, with large-scale expert iteration on Lean-Workbook — [arXiv 2410.15700](https://arxiv.org/abs/2410.15700)
- StepFun-Prover Preview: tool-integrated reasoning (interleaved Lean REPL calls inside CoT) trained by RL — [arXiv 2507.20199](https://arxiv.org/abs/2507.20199)

**2026 newcomers (frontier general LLMs plus thin harnesses)**
- **Aleph** (Logical Intelligence): an agentic orchestration layer over standard LLMs that decomposes into sub-problems, proves them in Lean, refines the plan from which sub-problems succeed, and runs highly parallel Lean verification. Paired with GPT-5.2 it scored **668/672 (99.4%) on PutnamBench**, and it found counterexamples to 15 flawed formal statements (about 2%). Cost per problem is not disclosed. The post's date is inconsistent (header Jan 21, 2026; metadata Dec 2, 2026) — [Logical Intelligence blog](https://logicalintelligence.com/blog/aleph-solves-putnambench)
- **Humanfia**: a GPT-5.5-based agent reported at **670/672** and #1 on the official leaderboard (Aug 2026). It is self-reported, only 12 proofs are previewed, and it is not open — [X article](https://x.com/LigengZhu/article/2086357664183849243) (not fetched; search snippet only)
- **"A Minimal Agent for Automated Theorem Proving"** (Requena et al., ICML 2026): a minimal open baseline with iterative refinement, library search and context management over frontier LLMs. It reports competitive results at "a fraction of the cost". Key lesson: **iterative refinement beats many independent single-shot generations** in sample efficiency and cost — [arXiv 2602.24273](https://arxiv.org/abs/2602.24273)
- Other 2026 harness papers (titles only, not read):
  - MerLean-Prover, a recursive looping harness — [arXiv 2605.26959](https://arxiv.org/pdf/2605.26959)
  - Theorem-proving agent over AST — [arXiv 2607.16372](https://arxiv.org/pdf/2607.16372)
  - FORALL-LEAN-AGENT — [arXiv 2610.00885](https://arxiv.org/pdf/2610.00885)
  - Eureka, Lean proofs as a public service — [arXiv 2611.41292](https://arxiv.org/pdf/2611.41292)
- One arXiv paper notes that, as of Jan 2026, the open-source Hilbert entry led the open models on PutnamBench at about 45.9% pass@1 (search snippet) — [arXiv 2602.24273](https://arxiv.org/pdf/2602.24273)

### Inferences
- The decisive 2025→2026 shift: **frontier general LLMs with a thin Lean-tool harness** (Numina-Lean-Agent, Aleph, Humanfia, Delta) now match or beat specialized RL-trained provers on competition benchmarks. For a new harness, the highest-leverage choice is the orchestration and tooling layer, not training a prover.
- Specialized open provers (Goedel-V2, DeepSeek-V2, Kimina, BFS-V2) remain useful as **cheap leaf-level closers** for subgoals inside a decomposition tree. This is the role Hilbert and DeepSeek-V2 give them.

### Gaps
- PutnamBench's official leaderboard rows could not be extracted (the page is rendered by JS). Verify Humanfia/Aleph standings directly in [results.json on GitHub](https://github.com/trishullab/PutnamBench).
- Aristotle's training details (RL, test-time training) and its 2026 API state were not verified this session.
- AxiomProver's architecture is undisclosed.
- Kimina-Prover 72B final numbers, Lean-STaR, InternLM-StepProver and StepFun numbers were not re-verified.

---

## 2. Whole-proof generation vs tactic-level tree search vs agentic iterative repair (by compute budget)

### Takeaway
Agentic iterative repair with compiler feedback, plus recursive decomposition, dominates at every budget beyond a handful of samples. Pure whole-proof sampling scales poorly: pass@8192 is needed for about 89% miniF2F, and the success rate on PutnamBench stays low. Tactic-level tree search (BFS-Prover-V2) is competitive on miniF2F with small models, but it is not the approach behind any frontier PutnamBench result.

### Cited Findings
- **Whole-proof sampling**:
  - DeepSeek-Prover-V2 rises from 82.4% at pass@32 to 88.9% at pass@8192 on miniF2F, but gets only 49/658 on PutnamBench — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801)
  - Kimina Preview reaches 80.7% at pass@8192 — [arXiv 2504.11354](https://arxiv.org/html/2504.11354v1)
- **Self-correction is cheaper than resampling**: Goedel-V2 goes from 43 to 57 on PutnamBench at the same pass@32 when error correction is added — [arXiv 2508.03613](https://arxiv.org/abs/2508.03613)
- **Repair beats sampling**:
  - APOLLO gets 84.9% with fewer than 100 samples, and cuts o4-mini's sample needs from 25,600 to a few hundred — [arXiv 2505.05758](https://arxiv.org/abs/2505.05758v5)
  - The Minimal Agent finds iterative refinement more sample- and cost-efficient than independent shots — [arXiv 2602.24273](https://arxiv.org/abs/2602.24273)
- **Tree search**: BFS-Prover-V2 reaches 95.08% miniF2F with a planner plus multi-agent tree search, and 82–86% without the planner — [arXiv 2509.06493](https://arxiv.org/abs/2509.06493v2)
- **Decomposition when repair stalls**: Delta Prover's repair-only setup failed IMO 2019 P1 after 1024 calls; decomposition solved it — [arXiv 2507.15225](https://arxiv.org/html/2507.15225v1)
- **Compute at the top**:
  - Seed-Prover 1.5 uses about 0.4 GPU-days per problem (blog) or about 10 H20-days (table) — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture); [arXiv 2512.17260](https://arxiv.org/abs/2512.17260v1)
  - AlphaProof's TTRL runs days per problem (secondary) — [36kr](https://eu.36kr.com/en/p/3551243830589575)
  - Delta uses up to 16,384 API calls — [arXiv 2507.15225](https://arxiv.org/html/2507.15225v1)

### Inferences
- Suggested budget ladder for a harness:
  1. A cheap single shot from an open prover.
  2. Compiler-error repair loops (3–8 rounds).
  3. A `have`/`sorry` sketch with parallel leaf proving.
  4. Recursive re-decomposition of failed leaves.
  5. Only then, wide resampling or test-time training.
- Tree search is best kept as a leaf tactic: a fast step-prover or `aesop`/`grind`-style automation for closing small goals.

### Gaps
- No controlled head-to-head study under equal FLOPs across all three paradigms on PutnamBench was found.

---

## 3. Role of decomposition, informal-first drafting, retrieval, error feedback, RL with Lean rewards, expert iteration

### Takeaway
Every top system shares four components:
- an **informal-first plan**;
- a **lemma-style Lean sketch with `sorry`s**;
- **parallel, recursive leaf proving with compiler feedback**;
- **Mathlib retrieval**.

RL with a binary Lean reward is how specialized models get there. Frontier LLMs get most of the same benefit through harness design alone.

### Cited Findings
- **Informal → sketch → leaves** is the core pattern in:
  - DSP — [arXiv 2210.12283](https://arxiv.org/abs/2210.12283)
  - DeepSeek-V2 — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801)
  - Hilbert — [arXiv 2509.22819](https://arxiv.org/html/2509.22819v1)
  - Seed-Prover 1.5's Sketch Model — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
  - Aristotle's lemma generation — [arXiv 2510.01346](https://arxiv.org/abs/2510.01346)
  - Aleph — [Logical Intelligence](https://logicalintelligence.com/blog/aleph-solves-putnambench)
- **Retrieval** is a named component in:
  - Hilbert (semantic theorem retriever) — [arXiv 2509.22819](https://arxiv.org/html/2509.22819v1)
  - Seed 1.5 (Mathlib search) — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
  - Numina-Lean-MCP (theorem retrieval) — [arXiv 2601.14027](https://arxiv.org/abs/2601.14027v1)
  - Minimal Agent (library search) — [arXiv 2602.24273](https://arxiv.org/abs/2602.24273)
- **Lemma caching/reuse**: Seed 1.5 does incremental lemma verification with stored proven lemmas — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
- **Python as a conjecture checker** (Seed 1.5) — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
- **Statement auditing**: Aleph found 15 flawed PutnamBench statements via counterexamples — [Logical Intelligence](https://logicalintelligence.com/blog/aleph-solves-putnambench)
- **RL with a Lean reward**:
  - Seed 1.5 agentic RL raised training success from 50% to 90% — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
  - AlphaProof RL plus TTRL on variants — [Google Research](https://research.google/pubs/olympiad-level-formal-mathematical-reasoning-with-reinforcement-learning/)
  - Goedel-V2 scaffolded curricula plus model averaging — [arXiv 2508.03613](https://arxiv.org/abs/2508.03613)
  - BFS-V2 multi-turn off-policy RL — [arXiv 2509.06493](https://arxiv.org/abs/2509.06493v2)
- **Multi-signal rewards for sketches** (Lean structure + NL check + rubric) prevent reward hacking on vacuous sketches — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
- **Informal and formal are complementary**: on ProverBench AIME, informal DeepSeek-V3 solved 8/15 vs 6/15 for the formal prover — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801)
- **Division of labor**: in Erdős #728 the informal model (GPT-5.2 Pro) supplied the strategy and the formal system (Aristotle) the proof — [arXiv 2601.07421](https://arxiv.org/abs/2601.07421v5)

### Inferences
- A harness should treat "informal reasoner", "sketcher", "leaf prover" and "verifier" as separate, swappable roles.
- Proven lemmas should be stored in a persistent, verified cache that later attempts can retrieve.
- A statement-sanity stage (counterexample search, negation attempts) is cheap and catches misformalizations.

### Gaps
- No published ablation was found that cleanly isolates the gain from retrieval alone on PutnamBench.

---

## 4. Results on benchmarks and real research formalizations

### Takeaway
miniF2F is saturated (95–99%). PutnamBench went from about 10% to about 99% in 18 months and is close to saturated. Harder signal now comes from FATE-H/X, FormalMATH, CombiBench and research projects (sphere packing, PNT+, Erdős, FLT), where autoformalization quality and maintainability, not just proof success, are the bottleneck.

### Cited Findings
- **miniF2F**:
  - Hilbert 99.2% — [arXiv 2509.22819](https://arxiv.org/html/2509.22819v1)
  - Delta 95.9% — [arXiv 2507.15225](https://arxiv.org/html/2507.15225v1)
  - BFS-V2 95.08% — [arXiv 2509.06493](https://arxiv.org/abs/2509.06493v2)
  - Goedel-V2 90.4% — [arXiv 2508.03613](https://arxiv.org/abs/2508.03613)
  - DeepSeek-V2 88.9% — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801)
- **PutnamBench** (672 Lean problems in the current version; 346 need an inferred answer) — [leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html)
  - Humanfia 670/672 (claimed) — [X](https://x.com/LigengZhu/article/2086357664183849243)
  - Aleph 668/672 — [Logical Intelligence](https://logicalintelligence.com/blog/aleph-solves-putnambench)
  - Seed 1.5 at 87.9% — [arXiv 2512.17260](https://arxiv.org/abs/2512.17260v1)
  - Hilbert 462/660 — [arXiv 2509.22819](https://arxiv.org/html/2509.22819v1)
  - Seed 1.0 at 50.4% (as cited by Hilbert)
  - Goedel-V2 86 — [arXiv 2508.03613](https://arxiv.org/abs/2508.03613)
  - DeepSeek-V2 49/658 — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801)
- **ProofNet**: BFS-V2 41.4% — [arXiv 2509.06493](https://arxiv.org/abs/2509.06493v2)
- **FATE-H 80% / FATE-X 33%** (Seed 1.5) — [arXiv 2512.17260](https://arxiv.org/abs/2512.17260v1)
- **FormalMATH** (about 5.5k problems): the best provers were at about 16% under practical budgets at release **[recall]** — [arXiv 2505.02735](https://arxiv.org/abs/2505.02735)
- **CombiBench** (100 combinatorics problems): very low solve rates at release, e.g. Kimina Preview 7/100 **[recall]** — [arXiv 2505.03171](https://arxiv.org/abs/2505.03171)
- **Putnam 2025 (live)**:
  - AxiomProver 12/12 (8 during the window) — [Reservoir](https://reservoir.lean-lang.org/@AxiomMath/Putnam2025)
  - Numina-Lean-Agent 12/12 — [arXiv 2601.14027](https://arxiv.org/abs/2601.14027v1)
  - Seed 1.5 11/12 in 9 hours — [Zulip](https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/Seed.20Prover.201.2E5.20proves.2011.20.2F.2012.20Putnam.202025.20in.209.20hours.html)
  - Aristotle 10/12 — [arXiv 2601.14027](https://arxiv.org/html/2601.14027v1)
- **IMO 2025 formal**:
  - Aristotle 5/6 gold — [arXiv 2510.01346](https://arxiv.org/abs/2510.01346)
  - Seed 1.5 P1–P5 (35/42) — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
  - Seed 1.0 silver
- **Research mathematics**:
  - Sphere packing dimensions 8 and 24 via Gauss — [arXiv 2604.23468](https://arxiv.org/html/2604.23468v3); [gwern mirror](https://gwern.net/doc/math/2026-03-mathinc-completingtheformalproofofhigherdimensionalspherepacking.html)
  - Strong PNT via Gauss **[recall]** — [math.inc/gauss](https://www.math.inc/gauss)
  - Erdős #124 and #728 via Aristotle — [Zulip](https://leanprover-community.github.io/archive/stream/219941-Machine-Learning-for-Theorem-Proving/topic/Erdos.20124.20AI.20Solution.html); [arXiv 2601.07421](https://arxiv.org/abs/2601.07421v5)
  - DeepMind notes on Erdős-problem pitfalls: little of the literature is in Lean, and statements are easy to misread — [arXiv 2601.22401](https://arxiv.org/pdf/2601.22401v2)
  - The FLT project (Buzzard) is still a human-led, ongoing effort; no AI-completion claim was found — [FLT project](https://imperialcollegelondon.github.io/FLT/) **[recall]**

### Inferences
- A new harness should evaluate on PutnamBench (where repeating the near-saturated scores is mainly a regression check), FATE-H/X, CombiBench and FormalMATH, plus a held-out "research-style" set.
- It should also track **proof readability/maintainability**, given the sphere-packing upstreaming friction.

### Gaps
- Current 2026 SOTA on FormalMATH, CombiBench and ProofNet for the top agentic systems was not found.

---

## 5. What is open-source and usable in a harness today

### Takeaway
Weights for strong leaf provers are open: Goedel-Prover-V2 (8B/32B), DeepSeek-Prover-V2 (7B/671B), Kimina-Prover, BFS-Prover-V2. Agent harness code is open for Numina-Lean-Agent, the Minimal Agent and Hilbert. The top systems (Seed 1.5, AlphaProof, AxiomProver, Aleph, Humanfia, Gauss) are closed. Aristotle is accessible by API.

### Cited Findings
- Open weights:
  - DeepSeek-Prover-V2 — [GitHub](https://github.com/deepseek-ai/DeepSeek-Prover-V2)
  - Goedel-Prover-V2 8B/32B — [HF](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-32B)
  - BFS-Prover-V2 7B/32B — [HF](https://huggingface.co/ByteDance-Seed/BFS-Prover-V2-7B)
  - Kimina-Prover — [HF AI-MO](https://huggingface.co/AI-MO) **[recall]**
- Open agent code:
  - Numina-Lean-Agent plus Numina-Lean-MCP (Claude Code based) — [arXiv 2601.14027](https://arxiv.org/abs/2601.14027v1)
  - Minimal Agent, offered as a "reference" — [arXiv 2602.24273](https://arxiv.org/abs/2602.24273)
  - Hilbert — [arXiv 2509.22819](https://arxiv.org/abs/2509.22819?context=cs)
- Open infrastructure **[recall, not re-verified]**:
  - Kimina Lean Server (batched REPL) — [GitHub](https://github.com/project-numina/kimina-lean-server)
  - Lean REPL — [GitHub leanprover-community/repl](https://github.com/leanprover-community/repl)
  - LeanDojo — [GitHub](https://github.com/lean-dojo/LeanDojo)
  - lean-lsp-mcp (an MCP server exposing goals, diagnostics and search to agents) — [GitHub](https://github.com/oOo0oOo/lean-lsp-mcp)
- Closed systems:
  - Seed 1.5 (proofs only; API planned) — [Seed blog](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
  - Aleph (orchestrator closed) — [Logical Intelligence](https://logicalintelligence.com/blog/aleph-solves-putnambench)
  - AxiomProver (proofs only) — [Reservoir](https://reservoir.lean-lang.org/@AxiomMath/Putnam2025)
  - Humanfia (12-proof preview) — [X](https://x.com/LigengZhu/article/2086357664183849243)

### Inferences
- A pragmatic build today:
  - a frontier LLM (Claude/GPT/Gemini) as the orchestrator, informal reasoner and sketcher;
  - Lean tools via MCP (lean-lsp-mcp or Numina-Lean-MCP);
  - batched verification (Kimina Lean Server or REPL pool);
  - a Mathlib semantic search;
  - an open 8–32B prover (Goedel-V2 / DeepSeek-V2-7B) as a cheap parallel leaf closer;
  - optionally, the Aristotle API as an external "hard lemma" oracle.

### Gaps
- Exact current licensing and terms for the Aristotle API and Seed API were not verified.

---

## Cross-cutting lessons (what matters most, what failed)

### Takeaway
What matters most, in order:
1. A tight Lean feedback loop (repair beats resampling).
2. Hierarchical lemma decomposition with recursion on failures.
3. Informal-first planning by the strongest available reasoner.
4. Retrieval plus a verified lemma cache.
5. Massive parallelism.
6. Statement auditing.

What failed or plateaued:
- pure pass@k scaling;
- monolithic whole-proof models on hard benchmarks;
- autoformalization output that humans cannot maintain.

### Cited Findings
- Repair beats sampling — [APOLLO](https://arxiv.org/abs/2505.05758v5); [Minimal Agent](https://arxiv.org/abs/2602.24273); [Goedel-V2](https://arxiv.org/abs/2508.03613)
- Recursion on failed subgoals is essential for hard problems — [Hilbert](https://arxiv.org/html/2509.22819v1); [Delta](https://arxiv.org/html/2507.15225v1); [Seed 1.5](https://seed.bytedance.com/en/blog/seed-prover-1-5-advanced-mathematical-reasoning-through-a-novel-agentic-architecture)
- Generic frontier models with harnesses match specialized systems — [Numina-Lean-Agent](https://arxiv.org/abs/2601.14027v1); [Aleph](https://logicalintelligence.com/blog/aleph-solves-putnambench)
- Pass@k plateau: DeepSeek-V2 gains about 6.5 points going from pass@32 to pass@8192 — [arXiv 2504.21801](https://arxiv.org/abs/2504.21801)
- Formal statements in benchmarks can be wrong (about 2% of PutnamBench) — [Aleph](https://logicalintelligence.com/blog/aleph-solves-putnambench)
- Maintainability failure in research autoformalization — [arXiv 2604.23468](https://arxiv.org/pdf/2604.23468); [CMU](https://www.cmu.edu/mcs/news-events/2026/0908-hariharan-fields-formalizing-proofs)
- Weakness on novel definitions outside Mathlib (AlphaProof, secondary) — [36kr](https://eu.36kr.com/en/p/3551243830589575)

### Inferences
- The moat has moved from "prover model" to **orchestration, verification throughput, and autoformalization fidelity**.
- A new harness should add proof-golf/cleanup passes and style linting, so its output can be upstreamed to Mathlib-style projects.

### Gaps
- Independent verification of the Humanfia 670/672 claim and its cost was not obtained.
- No reliable per-problem dollar costs were found for Aleph, Numina-Lean-Agent or AxiomProver.
