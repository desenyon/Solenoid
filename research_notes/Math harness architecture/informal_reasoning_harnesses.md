# Agentic harnesses for informal (natural-language) mathematical reasoning: state of the art as of December 2026

Scope: scaffolding around LLMs for natural-language math, from competition problems to research level. Formal/Lean provers are mentioned only where they interact with informal loops.

Legend: items marked **[prior knowledge, not re-fetched]** come from the researcher's background knowledge of well-known papers. The URLs are believed correct but were not re-opened in this session, so the report writer should treat them as lower-confidence than the fetched items. Everything else was fetched or searched in December 2026.

---

## 1. IMO 2025 gold pipelines: loop structure, verification passes, how bugs are reported and fixed

### Takeaway
The winning open recipe is a **generate → self-improve → independent verify (structured bug report) → optionally review the bug report → correct → re-verify** loop. A proof is accepted only after **5 consecutive clean verification passes** and dropped if major issues persist about 10 times. With this loop, the same base model went from roughly 21–38% (best-of-32) to 5/6 IMO 2025 problems, for Gemini 2.5 Pro, Grok-4 and GPT-5 alike. DeepSeekMath-V2 moves the same idea into training: a trained verifier, plus a **meta-verifier** that checks the verifier's claimed issues, plus a generator rewarded for finding and fixing its own issues. That reached gold-level IMO/CMO results and 118/120 on Putnam 2024.

### Cited Findings
**Huang & Yang, "Gemini 2.5 Pro Capable of Winning Gold at IMO 2025" (arXiv 2507.15855, v4 30 Sep 2025; code https://github.com/lyang36/IMO25)**
- The pipeline is model-agnostic and works with Gemini 2.5 Pro, Grok-4 and GPT-5. Each solved 5/6 IMO 2025 problems (about 85.7%). Best-of-32 baselines without the pipeline scored 31.6% (Gemini 2.5 Pro), 21.4% (Grok-4) and 38.1% (GPT-5). — [arXiv abs](https://arxiv.org/abs/2507.15855)
- Steps: (1) initial generation with a solver prompt that puts rigor above getting the answer; (2) self-improvement, where the model reviews and continues its own work with a second reasoning budget; (3) the verifier produces a bug report; (4) an optional review of the bug report removes items the verifier got wrong; (5) the model corrects the proof from the bug report and returns to step 3; (6) accept or reject. The whole procedure is run several times in parallel or in series. — [arXiv HTML v4](https://arxiv.org/html/2507.15855v4)
- Acceptance requires the solution to pass verification **5 consecutive times**, accepted "only if it passes every time". Figure 1 labels the reject path as major issues persisting for 10 steps. — [arXiv HTML v4](https://arxiv.org/html/2507.15855v4)
- The bug taxonomy has two classes. A **Critical Error** breaks the logical chain (fallacy, false fact or calculation error), and checking stops on steps that depend on it. A **Justification Gap** has a possibly correct conclusion but an incomplete or hand-wavy argument; the verifier assumes the conclusion and keeps checking. The verifier is told to act as a verifier, not a solver, and to "Do NOT attempt to correct the errors or fill the gaps". It outputs a summary with a final verdict, a list of findings, and a step-by-step verification log. — [arXiv HTML v4](https://arxiv.org/html/2507.15855v4)
- Settings: Gemini 2.5 Pro with a 32,768-token thinking budget at temperature 0.1; GPT-5 at high reasoning effort. Web search, code execution and other tools were disabled, so this is a pure natural-language loop. — [arXiv HTML v4](https://arxiv.org/html/2507.15855v4)
- Hints caveat: early Gemini runs used hints (induction for P1, analytic geometry for P2). Hint-free solutions were later obtained by removing the hints, and the authors say the hints mainly improved efficiency. No model solved P6. — [arXiv HTML v4](https://arxiv.org/html/2507.15855v4)
- External replication: MathArena ran the pipeline with Gemini 2.5 Pro on IMC 2025 (the university competition). It scored 94.5% (rank 3 of 434), against 57.7% (rank 92) for the bare model. — reported in [arXiv HTML v4](https://arxiv.org/html/2507.15855v4)

**DeepSeekMath-V2 (arXiv 2511.22570, Nov 2025; open weights, Apache-2.0, 685B, built on DeepSeek-V3.2-Exp-Base)**
- The aim is an accurate and faithful LLM verifier for theorem proving. The authors report gold-level scores on IMO 2025 and CMO 2024 and 118/120 on Putnam 2024 with scaled test-time compute. — [arXiv](https://arxiv.org/abs/2511.22570v1); [HF model card](https://huggingface.co/deepseek-ai/DeepSeek-Math-V2)
- **Meta-verification**: a second process, with its own RL-trained model, checks whether the issues the verifier reports actually exist and whether they justify the score it gave. The paper says this largely reduces hallucinated issues. The verifier serves as the generator's reward model, and the generator is rewarded for finding and fixing issues in its own proofs before finalizing. Scaled verification compute auto-labels hard proofs, replacing human annotation in later iterations. — [arXiv PDF](https://arxiv.org/pdf/2511.22570)
- The released inference code runs a multi-round loop of generation, verification, meta-verification and refinement. It defaults to **4 verification samples per proof**, and meta-verification can be switched off with a flag. One secondary summary says the verifier scores on a 0 / 0.5 / 1 scale against rubrics; this was not checked in the primary text. — [repo docs mirror](https://docsearch.algolia.com/mcp/docs/repo/deepseek-ai/deepseek-math-v2)

**Lab gold results (July 2025)** **[prior knowledge, not re-fetched]**
- Google DeepMind's Gemini Deep Think scored 35/42 at IMO 2025 entirely in natural language within the time limit. It used parallel thinking (exploring several solution paths at once) and an RL-trained model, and the results were officially certified by IMO coordinators. — [DeepMind blog](https://deepmind.google/discover/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/)
- OpenAI's experimental reasoning model also scored 35/42 (P1–P5) in natural language with no tools, graded by three former medalists. OpenAI described it as general-purpose RL plus test-time compute scaling, not a math-specific harness, and published few scaffold details. — [OpenAI solutions repo](https://github.com/aw31/openai-imo-2025-proofs)

**Aletheia (Google DeepMind, arXiv 2602.10177, Feb 2026), the research-scale successor**
- Generator, Verifier and Reviser subagents built on Gemini Deep Think loop until the Verifier approves or an attempt limit is hit. It scored 93% on IMO-ProofBench Advanced without tools, and 95% with a February 2026 base model. — [arXiv HTML](https://arxiv.org/html/2602.10177)

### Inferences
- The minimal, well-evidenced recipe has five parts: rigor-first solver prompt, self-critique pass, independent verifier with a two-class bug taxonomy, correction loop, and acceptance only after k consecutive passes (k=5). Majority voting does not suit proofs. "All k verifiers agree" is a conservative AND-gate that trades compute for precision.
- The "review the bug report" step (Huang & Yang step 4) and DeepSeek's meta-verifier address the same problem: verifiers produce false positives (invented bugs), and the generator then "fixes" correct steps into wrong ones. A harness should treat verifier output as a claim to be checked, not as ground truth.
- The 2.5–4x gain over best-of-32 with the same base model is the strongest single piece of evidence that scaffolding matters for proof-style problems.

### Gaps
- The exact iteration cap: the Huang & Yang body text does not state the 10-iteration rejection number, which comes from the figure. The number of parallel runs needed per problem was not extracted.
- OpenAI's and DeepMind's internal gold scaffolds are not public beyond high-level descriptions such as "parallel thinking".
- Independent reproduction of DeepSeekMath-V2's Putnam 118/120 was not found.

---

## 2. Self-verification, proof grading and LLM-as-judge: reliability and failure modes

### Takeaway
LLM proof grading is now usable when it is **rubric- and reference-anchored** (IMO-ProofBench's ProofAutoGrader, MathArena's rubric prompts). It is still systematically biased toward accepting fluent but flawed proofs, and toward inventing issues. Mitigations with evidence: reference solutions or rubrics, meta-verification, multiple independent verifier samples combined with AND or minimum, and in research settings human expert verification or Lean formalization.

### Cited Findings
- IMO-Bench (Google DeepMind, arXiv 2511.01846) has IMO-AnswerBench (400 problems), IMO-ProofBench (60 proof problems, with an Advanced split of 30) and IMO-GradingBench (1,000 human-graded proofs), graded in four buckets: Correct, Almost, Partial, Incorrect. ProofAutoGrader is the automatic proof grader. Its rubric prompt is sourced from MathArena, and its scores are reported to correlate highly with human expert grades across many models. The exact correlation figure could not be extracted. — [IMO-Bench PDF mirror](https://www.rivista.ai/wp-content/uploads/2025/11/2511.01846v1.pdf); search summary of [Nemotron-Cascade 2](https://arxiv.org/pdf/2603.19220)
- One 2026 study of cheap judges on IMO-GradingBench found that cheap judges trail frontier judges by about 10% in accuracy, but "in our reference-based setting the accuracy gap closes entirely". — [Cost-Effective Automated Judging of Natural-Language Mathematical Proofs, arXiv 2608.00004](https://arxiv.org/pdf/2608.00004)
- RefGrader (arXiv 2510.09021) grades competition proofs with an agentic workflow that uses reference solutions and auto-generated rubrics. — [arXiv](https://arxiv.org/pdf/2510.09021)
- Verifier hallucination of issues is real enough that DeepSeek trained a dedicated meta-verifier, which reportedly largely reduces hallucinated issues. — [DeepSeekMath-V2](https://arxiv.org/pdf/2511.22570)
- Aletheia's verifier narrowed 700 open Erdős problems to 212 "potentially correct" responses. Of 200 that experts could grade, **137 (68.5%) were fundamentally flawed**, 63 (31.5%) were technically correct (many answering an unintended reading of the problem), and only **13 (6.5%) were meaningfully correct**. So the in-loop informal verifier passed far more flawed proofs than correct ones. — [Aletheia arXiv HTML](https://arxiv.org/html/2602.10177)
- OSVerify (Liu, Nov 2026) has one agent propose errors and another validate them, framed as a "strict referee". On the Manin-constant review, three base models over 12 rounds found no error, while OSVerify (GPT-5.6 Sol) found one and suggested fixes. Across 11 OpenAI preprints, the base model overlooked mistakes and OSVerify (GPT-6-Astra) found mistakes in each. These are model names and results as reported in a single-author preprint. — [Notes on Generative AI for Mathematical Research, arXiv 2611.29811](https://arxiv.org/abs/2611.29811)
- **[prior knowledge, not re-fetched]** "Proof or Bluff" (Petrov et al., MathArena, USAMO 2025): frontier reasoning models scored under 5% on average when experts graded full proofs, even though answer-only benchmarks suggested strong ability. Common failures were flawed logic, unjustified assumptions, and claiming success on broken proofs. — [arXiv 2503.21934](https://arxiv.org/abs/2503.21934)
- **[prior knowledge, not re-fetched]** MathArena publishes expert-graded model proofs (0–7) with judge rationales for USAMO, IMO and similar competitions. It is the standard human-graded reference set. — [matharena.ai](https://matharena.ai)

### Inferences
- Design rule: never let the generator's own model, in the same context, be the final judge. Use a fresh-context verifier, ideally with a different prompt persona or a different model. Use a reference or rubric when one exists, and accept only when every one of k verifiers passes.
- Specification gaming, meaning solving an easier reading of the problem, is a verifier blind spot that needs a separate check. A dedicated "restate the problem and compare with the original statement" pass before grading would catch Aletheia's "technically correct, wrong problem" category.
- For research claims, the evidence (68.5% flawed among verifier-approved Erdős outputs) says the informal verifier is a filter, not a certifier. Lean formalization or human expert review must close the loop.

### Gaps
- Exact ProofAutoGrader–human correlation numbers, and the false-accept rate of the best LLM judges on adversarial flawed proofs, could not be confirmed from primary text in this session.
- The NeurIPS'26 "LLM-as-a-Judge" paper (arXiv 2610.36767) appeared in search, but its content was not extracted.

---

## 3. Tool-integrated reasoning (Python/SymPy/solvers): when computation helps

### Takeaway
For **answer-based** competition math (AIMO, FrontierMath), tool-integrated reasoning with a Python sandbox plus parallel sampling and weighted voting is the dominant winning pattern. For **proof-based** problems, the top pipelines (Huang & Yang, IMO gold runs) used no tools. In research settings, search tools mattered a lot (fewer fabricated citations) while Python gave only marginal gains on computational errors (Aletheia). Computation is most valuable for counterexample search, numerics and checking small cases, where Pharos-style "numerical tools" helped find counterexamples.

### Cited Findings
- AIMO Progress Prize 3 (2026, Kaggle): the 1st-place solution is an inference-time system around GPT-OSS-120B, not a fine-tune. Its listed components are memory optimization, prefix caching, KV-cache quantization, **entropy-weighted self-consistency**, **verification-assisted reasoning** and adaptive runtime scheduling. Only fragments were retrievable, because the Kaggle page did not render for the fetcher. — [Kaggle 1st place writeup](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3/writeups/1st-place-solution-for-the-aimo3-competition) (via search snippet)
- Common AIMO3 pattern: up to 8 parallel GPT-OSS-120B attempts served by vLLM on one H100, Harmony format at high reasoning effort, a Python tool backed by **persistent Jupyter kernels**, and entropy-weighted majority voting. The loop is: the model writes code, runs it in a real Jupyter kernel, reads the output, and continues reasoning. — [AIMO3 bronze writeup (GitHub)](https://github.com/tanishmohokar/AIMO-Progress-Prize-3); [Entropy-weighted SC writeup](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3/writeups/entropy-weighted-self-consistency-for-olympiad-lev); [GPT-OSS-120B with tools writeup](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3/writeups/gpt-oss-120b-with-tools-technical-writeup)
- AIMO2's top team combined large-scale SFT, TIR fine-tuning, model merging and TensorRT-LLM/FP8/ReDrafter. — search summary of AIMO writeups ([toolify summary](https://www.toolify.ai/ai-news/aimo-kaggle-competition-winning-strategies-explored-3360058); secondary)
- **[prior knowledge, not re-fetched]** NVIDIA NemoSkills (AIMO-2 winner), "OpenMathReasoning": 540K problems and 3.2M CoT plus 1.7M TIR solutions, with an iterative pipeline that trains models to interleave code execution. **GenSelect** has the model pick the best of N candidate solutions, and it beat majority voting. — [arXiv 2504.16891](https://arxiv.org/abs/2504.16891); [NeMo-Skills GitHub](https://github.com/NVIDIA/NeMo-Skills)
- **[prior knowledge, not re-fetched]** NuminaMath (AIMO-1 winner): a fine-tuned DeepSeekMath-7B with ToRA-style TIR, self-consistency with tool-integrated reasoning (SC-TIR), and code executed in a sandbox. — [project-numina/aimo-progress-prize](https://github.com/project-numina/aimo-progress-prize); ToRA: [arXiv 2309.17452](https://arxiv.org/abs/2309.17452)
- Epoch's FrontierMath harness gives models a **stateless Python tool** (30 s per call) with the standard library plus galois, gmpy2, mpmath, networkx, numpy, pyadic, scipy and sympy, and a `submit_answer` tool. The answer must be a no-argument `answer()` function with a 30 s limit. There is a 1M-token hard cap, forced submission at 660K tokens, and binary scoring. — [Epoch FrontierMath Tier 4](https://epoch.ai/benchmarks/frontiermath-tier-4)
- Aletheia: search and browsing sharply reduced fabricated citations, though subtler misquoting of real references persisted. **Python gave only marginal gains** on computational errors. — [Aletheia arXiv HTML](https://arxiv.org/html/2602.10177)
- Pharos (Liu 2026) adds a "route board", numerical tools and deeper thinking to Danus. Rethlas found a counterexample on matroid Kazhdan–Lusztig polynomials in 5 h, where the base model was incomplete. — [arXiv 2611.29811](https://arxiv.org/abs/2611.29811)

### Inferences
- Use TIR selectively. For problems with a numeric or closed-form answer, use a persistent sandboxed kernel (SymPy/mpmath/networkx; Sage or PARI optional), N parallel samples, and confidence- or entropy-weighted voting or GenSelect. For proofs, use computation for small-case checks, counterexample search and conjecture testing, and keep the proof itself in natural language under a verifier.
- Stateless versus persistent kernels: competition winners used persistent Jupyter kernels for iterative exploration, while Epoch uses stateless calls for reproducibility. A harness can offer persistent kernels during exploration and require a stateless, re-runnable script for any computation cited in a final proof.

### Gaps
- No primary-source evidence was found in this session for SageMath, PARI/GP, Mathematica, Z3 or SAT solvers inside LLM informal-math loops with measured gains. SAT and computer-algebra use appears in individual research case studies but was not quantified.
- Full details of the AIMO3 1st-place solution (team, score, sample counts) were not retrievable.

---

## 4. Research-math agent use: Erdős problems, Tao, DeepMind, OpenAI, FrontierMath

### Takeaway
By late 2026, AI agents produce real but mostly "low-hanging" research results. Dozens of Erdős problems now carry AI-standalone contributions, tracked by Tao's wiki up to 30 June 2026. DeepMind's Aletheia solved 4 open Erdős problems autonomously, and open harnesses (Rethlas, Danus, Pharos) report multi-hour to multi-day autonomous research proofs. The October 2025 episode established that much of what looked like "solving" was literature search. Literature search, including negative search as a "soft certificate" of novelty, is itself one of the most valuable agent functions.

### Cited Findings
- **The October 2025 overclaim**: Kevin Weil's claim that GPT-5 had "solved" 10 Erdős problems was walked back. Thomas Bloom, who maintains erdosproblems.com, clarified that the model had located existing papers; it had done literature search, not discovery. — [the-decoder](https://the-decoder.com/terence-tao-says-gpt-5-2-pro-cracked-an-erdos-problem-but-warns-the-win-says-more-about-speed-than-difficulty/); [note.com analysis](https://note.com/moriya_gekko/n/n3696a1fed6cc?hl=en)
- Negative literature search as a tool: researchers including Bloom and Tao post when GPT-5 and other models fail to find an existing solution, which acts as a crowd-sourceable "soft certificate" that a result is probably new. — [the-decoder](https://the-decoder.com/terence-tao-says-gpt-5-2-pro-cracked-an-erdos-problem-but-warns-the-win-says-more-about-speed-than-difficulty/)
- January 2026: GPT-5.2 Pro's solution to Erdős #728 is described as the first largely autonomous solution, and it was formalized in Lean. Erdős #397 turned out to be Problem 3 from the 2012 Chinese IMO TST, an example of obscurity rather than difficulty. Tao cautions that AI succeeds on the low-hanging fruit, exactly where solutions are most likely to exist already in the literature. — [the-decoder](https://the-decoder.com/terence-tao-says-gpt-5-2-pro-cracked-an-erdos-problem-but-warns-the-win-says-more-about-speed-than-difficulty/)
- Tao's "AI contributions to Erdős problems" wiki was frozen with data as of 30 June 2026. It has categories 1(a) AI standalone (about 55–60 rows), 1(b) alongside literature, 1(c) building on literature, 1(d) with humans; and 2(a) literature search, 2(b) formalization, 2(c) rewriting, 2(d) computation. Statuses are full, partial, incorrect and unverified. Named systems include GPT-5.x Pro, Codex, ChatGPT Deep Research, AlphaProof, AlphaEvolve, Gemini Deep Think, Claude Opus 4.x and Claude Code, Aristotle, Aletheia, Seed Prover, AxiomProver, Aleph Prover, Gauss and others. Disclaimers include "This page is not a benchmark" and "Keep selection bias in mind…". Late-June 2026 entries are mostly GPT-5.5 Pro candidate solutions. — [teorth/erdosproblems wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems)
- Aletheia (DeepMind): four autonomous Erdős resolutions (652, 654, 1040, 1051); #1051 generalized into a paper. On FirstProof it produced candidates for 6 of 10 research problems, all judged correct under best-of-2 (P8 not unanimous, 5 of 7 experts), and only P7 was judged publication-grade. An ablation with plain Deep Think at about 2x compute solved 8 of the 13 Erdős items. The paper proposes Autonomy levels (Primarily Human / Human-AI Collaboration / Essentially Autonomous), Significance levels 0–4, and "Human-AI Interaction Cards". Final papers were written by humans. — [arXiv 2602.10177](https://arxiv.org/html/2602.10177)
- Open research harnesses (Liu, "Notes on Generative AI for Mathematical Research", arXiv 2611.29811, Nov 2026): **Rethlas** is a generator–verifier loop (mathematician and referee) that gave a correct cocharacters proof in 44 min where base GPT-5.5 Pro was wrong. **Danus** is a group of agents sharing a **DAG of verified facts** (junior students plus an administrator plus an external consultant) and solved matroid tangent classes in about 5 days. **Pharos** is Danus plus a route board and numerical tools (top PhD students plus a PI) and produced a new jets-based proof of a Hartshorne conjecture result in 20 h. The paper says all four tools are open source, but no repository URL was extracted. — [arXiv abs](https://arxiv.org/abs/2611.29811)
- Tao (March 2026): AI now saves more time than it wastes, used for literature search, code, plots, calculations and triaging approaches. Best practice is to have humans generate or carefully review formal *statements* and delegate *proofs* to automated tools. — [Tao blog, 29 Mar 2026](https://terrytao.wordpress.com/2026/03/29/mathematical-methods-and-human-thought-in-the-age-of-ai/); [OpenAI Academy summary](https://academy.openai.com/public/blogs/terence-tao-ai-is-ready-for-primetime-in-math-and-theoretical-physics-2026-03-06); further: [Tao "New mathematical workflows" May 2026 PDF](https://terrytao.wordpress.com/wp-content/uploads/2026/06/new-workflows.pdf), [Tao on AI living summary](https://teorth.github.io/tao-web/ai-views.html), [Math 2.0 slides](https://teorth.github.io/tao-web/slides/math-2-0-caltech-2026.pdf)
- A Sept 2026 guest post on Tao's blog (Rachel Webb) argues AI changes the execution of research more than its direction. A commenter criticizes unpublished prompts behind OpenAI results as making research a "black box". — [terrytao.wordpress.com](https://terrytao.wordpress.com/2026/09/29/how-ai-does-and-does-not-change-the-way-i-do-math/)
- FrontierMath Tier 4: v2 was released 12 June 2026 (errors fixed in 42% of problems; Tier 4 has 43 problems, 12 corrected and 7 removed, 2 public). Tier 4 launched in July 2025 with top models at about 5%. News outlets report that OpenAI's "GPT-6 Astra" solved the last unsolved Tier 4 problem and that OpenAI cites 97.6%. That claim was not confirmed on Epoch's site; Epoch's "all solved" counts any model solving a problem once. Epoch notes that lab-reported numbers may use stronger internal scaffolds or more compute. — [Epoch Tier 4](https://epoch.ai/benchmarks/frontiermath-tier-4); [Epoch Tier 4 v1](https://epoch.ai/benchmarks/frontiermath-tier-4-v1/); [cryptobriefing](https://cryptobriefing.com/epoch-frontiermath-major-advance-gpt6-astra/); [kucoin](https://www.kucoin.com/news/flash/gpt-6-astra-solves-final-frontiermath-tier-4-problem) (low-quality sources)

### Inferences
- The research-agent architecture that is converging looks like this: (a) literature search first, both positive and negative; (b) an iterated generator–verifier–reviser core; (c) for long problems, a shared persistent store of *verified* intermediate facts or lemmas (Danus's DAG) and a "route board" of attack strategies (Pharos); (d) numerical and computational tools for conjectures and counterexamples; (e) Lean formalization or expert review before any public claim; (f) provenance logging such as Interaction Cards.
- Since FrontierMath Tier 4 is near saturation, a harness evaluation in 2027 should lean on proof-graded and research-style sets (IMO-ProofBench Advanced, FirstProof, open Erdős problems with expert review) rather than answer-only benchmarks.

### Gaps
- The DeepMind "AI co-mathematician" and "AlphaProof Nexus" were not found under those names in this session. Aletheia and its follow-up "Automated Conjecture Resolution with Formal Verification" ([arXiv 2604.03789](https://arxiv.org/pdf/2604.03789)) and LeanMarathon ([arXiv 2606.05400](https://arxiv.org/pdf/2606.05400)) appeared in search but were not read.
- The OpenAI GPT-5 science paper ("early science acceleration experiments") was not fetched. arXiv 2511.16072 appeared in search and is possibly that paper; unverified.
- GitHub URLs for Rethlas, Danus, Pharos and OSVerify were not found. Their model names (GPT-5.6 Sol, GPT-6-Astra) come from that preprint and from crypto-news sources only.
- No zbMATH or MathSciNet retrieval-agent evaluations were found.

---

## 5. Multi-agent patterns, test-time scaling, memory and decomposition

### Takeaway
Patterns with measured gains: (1) parallel sampling plus selection, using weighted voting or GenSelect for answers and verifier-gated selection for proofs; (2) iterated verify–refine (2.5–4x over best-of-32 on IMO); (3) role-separated verifier and reviser with meta-verification; (4) for research problems, multi-agent teams around a shared verified-facts DAG and route board, which turned "no solution" into solutions over hours to days. Plain extra compute is weaker than structure: Aletheia got 13 versus 8 for Deep Think at half the compute.

### Cited Findings
- Verify–refine beats best-of-32 by large margins with the same models (Gemini 85.7% vs 31.6%). — [arXiv 2507.15855](https://arxiv.org/abs/2507.15855)
- Aletheia's structured agent beat plain Deep Think, which used about 2x per-problem compute, on Erdős (13 vs 8). — [arXiv 2602.10177](https://arxiv.org/html/2602.10177)
- Danus: agents share a DAG of verified facts, with an administrator and an external consultant. Pharos adds a route board, numerical tools and a PI role. Times to solution ranged from 44 min (Rethlas) to about 5 days (Danus). — [arXiv 2611.29811](https://arxiv.org/abs/2611.29811)
- Entropy-weighted self-consistency and adaptive time scheduling across problems won AIMO3. — [Kaggle writeups](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3/writeups/entropy-weighted-self-consistency-for-olympiad-lev)
- "Escaping the Cognitive Well: Efficient Competition Math with Off-the-Shelf Models" (arXiv 2602.16793) targets efficient scaffolds for off-the-shelf models. It was not read in detail. — [arXiv](https://arxiv.org/pdf/2602.16793)
- **[prior knowledge, not re-fetched]** GenSelect (NemoSkills) has an LLM compare N candidate solutions and choose the best; it outperformed majority voting on AIME/HMMT. — [arXiv 2504.16891](https://arxiv.org/abs/2504.16891)
- **[prior knowledge, not re-fetched]** AlphaEvolve (DeepMind, May 2025) uses an evolutionary loop with LLM-generated code and automatic evaluators for constructions and bounds, for example improved bounds on several combinatorial and analytic problems. Tao co-authored a follow-up applying it to 67 problems. It fits counterexample and construction search where an objective can be scored. — [DeepMind AlphaEvolve blog](https://deepmind.google/discover/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/); [arXiv 2511.02864](https://arxiv.org/abs/2511.02864)

### Inferences
- A tiered compute policy fits the evidence. Cheap tier: N parallel samples with TIR plus voting or GenSelect, for answer problems. Medium tier: a Huang & Yang loop with k=5 verifier passes for proofs. Expensive tier: a Danus/Pharos-style team with a persistent verified-lemma DAG, route board, literature agent and counterexample engine (AlphaEvolve-style for scorable constructions) for open problems.
- Memory across long sessions should store only *verified* facts, each with provenance and the verifier log, plus a separate graveyard of failed routes and refuted claims. This keeps the agent from re-deriving or re-trusting broken lemmas.

### Gaps
- No controlled ablation was found that isolates the gain from the shared-DAG memory or route board in Danus or Pharos. The evidence is case studies only.

---

## 6. Known failure modes and mitigations

### Takeaway
The main failure modes are: hallucinated or misquoted citations and lemmas; fluent fake proofs that pass LLM verifiers; specification gaming, meaning solving an easier reading of the problem; verifiers hallucinating bugs; rediscovery mistaken for novelty; and public overclaiming. Each has a documented mitigation.

### Cited Findings
- Hallucinated citations are sharply reduced by search and browsing tools, but subtler misquoting of real references persists, and hallucination or misrepresentation of references "remain common". — [Aletheia](https://arxiv.org/html/2602.10177)
- Specification gaming: on ambiguous problems the model tends to pick the easiest interpretation. Many "technically correct" Erdős outputs addressed an unintended reading. — [Aletheia](https://arxiv.org/html/2602.10177)
- Verifier false accepts: 68.5% of verifier-approved Erdős outputs were fundamentally flawed. — [Aletheia](https://arxiv.org/html/2602.10177)
- Verifier false rejects and hallucinated issues are addressed by meta-verification. — [DeepSeekMath-V2](https://arxiv.org/pdf/2511.22570)
- Overclaiming: the October 2025 GPT-5 Erdős claim was retracted as literature search. — [the-decoder](https://the-decoder.com/terence-tao-says-gpt-5-2-pro-cracked-an-erdos-problem-but-warns-the-win-says-more-about-speed-than-difficulty/)
- Obscurity versus difficulty: #397 was an old TST problem. Wiki disclaimers warn about misstated problems, weak literature reviews and selection bias. — [teorth wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems)
- Liu's notes caution against scooping others, hyping unverified results, and presenting weak variants of famous conjectures as major progress. — [arXiv 2611.29811v2](https://arxiv.org/html/2611.29811v2)
- Human-written formal statements with machine-checked proofs is the recommended trust boundary. — [Tao, March 2026](https://terrytao.wordpress.com/2026/03/29/mathematical-methods-and-human-thought-in-the-age-of-ai/)
- Benchmark errors: FrontierMath v2 corrected errors in 42% of problems, so answer keys themselves can be wrong. — [Epoch](https://epoch.ai/benchmarks/frontiermath-tier-4)

### Inferences
- Guardrails a harness should build in:
  1. A problem-restatement check against the canonical statement, against specification gaming.
  2. A citation verifier that fetches each cited source and checks the quoted statement, against misquotes.
  3. A k-pass, fresh-context, rubric-anchored verifier plus a meta-verifier.
  4. A mandatory literature and negative-search step before any novelty claim.
  5. A Lean formalization gate, or a human sign-off, before marking a result "solved".
  6. A provenance log (Interaction Card) attached to every output.
  7. A status vocabulary separating "candidate", "verified-informal", "formalized" and "expert-reviewed".

### Gaps
- No quantitative study of reward hacking against LLM proof verifiers (adversarially optimized fake proofs) was retrieved this session. This deserves a targeted follow-up search, for example on adversarial attacks on LLM proof graders.
