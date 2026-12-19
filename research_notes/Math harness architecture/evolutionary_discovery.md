# LLM-Driven Mathematical Discovery via Program Search and Evolutionary Methods (as of Dec 2026)

Scope note: these notes come from about 20 searches and fetches done on 2026-12-18. Items marked "[not re-fetched]" are from background knowledge and their URLs were not re-opened this session; check them before quoting.

## Q1. How are FunSearch / AlphaEvolve architected, what did they produce, and what about the Tao et al. 67-problem paper, follow-ups, and public access?

### Takeaway
Every system in this family runs the same loop: an LLM mutates programs, an automated evaluator scores them deterministically, and a program database (with islands or diversity mechanisms) picks parents. FunSearch (2023) evolved one function and needed millions of samples. AlphaEvolve (2025) evolves whole files with a Gemini Flash+Pro ensemble and needs thousands. The Tao et al. study of 67 problems shows the approach mostly rediscovers known bounds. It makes modest improvements on smooth, hill-climbable constructions and is "likely not the right tool" when deep new insight is needed. AlphaEvolve became a Google Cloud product in 2026, but sources disagree on whether it is GA or restricted preview.

### Cited Findings
**FunSearch (Romera-Paredes et al., Nature, Dec 2023)**
- FunSearch outputs programs that generate solutions, not the solutions themselves, so results stay interpretable and checkable. It found a cap set of size 512 in dimension 8, improving on known constructions. It also evolved online bin-packing heuristics that beat standard ones on well-studied distributions. — [Nature paper](https://www.nature.com/articles/s41586-023-06924-6); [DeepMind blog](https://deepmind.google/discover/blog/funsearch-making-new-discoveries-in-mathematical-sciences-using-large-language-models); [Wikipedia](https://en.wikipedia.org/wiki/FunSearch)
- The supplementary material gives the explicit size-512 cap set construction in Z_3^8. — [Nature SI](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41586-023-06924-6/MediaObjects/41586_2023_6924_MOESM1_ESM.pdf)
- Davis wrote a critical commentary on FunSearch. — [Davis notes](https://cs.nyu.edu/davise/papers/FunSearch.pdf)
- Reference code for FunSearch is public at github.com/google-deepmind/funsearch, but it ships no distributed sampler or LLM. [not re-fetched]

**AlphaEvolve (DeepMind, May 2025; whitepaper arXiv 2506.13131)**
- AlphaEvolve uses Gemini Flash for breadth and Gemini Pro for depth, scoring programs with automated evaluators. On 50+ open problems in analysis, geometry, combinatorics and number theory, it rediscovered the state of the art in about 75% of cases and improved it in about 20%. — [DeepMind blog](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/)
- It multiplies 4x4 complex matrices with 48 scalar multiplications, beating the 49 from applying Strassen (1969) recursively. It raised the kissing-number lower bound in dimension 11 from 592 to 593. Its Borg scheduling heuristic recovers about 0.7% of Google's fleet-wide compute. — [DeepMind blog](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/); [whitepaper arXiv 2506.13131](https://arxiv.org/abs/2506.13131)
- Critique: in many applications the 48-multiplication scheme needs 50 to 144 real multiplications, so its practical value is limited. The 11-dimension upper bound is still 868. — [Davis, AlphaEvolve notes](https://cs.nyu.edu/~davise/papers/AlphaEvolveNotes.pdf); [IEEE Spectrum](https://spectrum.ieee.org/deepmind-alphaevolve)

**Georgiev, Gómez-Serrano, Tao, Wagner, "Mathematical exploration and discovery at scale" (arXiv 2511.02864, Nov 2025, revised Dec 2025)**
- The authors tested AlphaEvolve on 67 problems in analysis, combinatorics, geometry and number theory. It rediscovered the best known solution in most cases and improved on several. Sometimes it generalized finite-n results into a formula valid for all n. It was combined with Deep Think and AlphaProof for proofs. — [arXiv abs](https://arxiv.org/abs/2511.02864); [Tao blog post via feed](https://tagteam.harvard.edu/hub_feeds/3899/feed_items/16691196)
- It has two modes. **Search mode** evolves a heuristic that gets a fixed time budget (for example 100 s) to improve the current best construction. **Generalizer mode** evolves a program that solves the problem for any n and is scored across many n. Setting up a problem took "up to a few hours". — [arXiv HTML](https://arxiv.org/html/2511.02864)
- Concrete improvements:
  - Finite-field Kakeya in d=3 (p ≡ 1 mod 4): about ¼p³+⅞p²−⅛, refining ¼p³+⅞p²+O(p).
  - Nikodym sets: a new upper bound p^d − ((d−2)/log 2 + 1 + o(1))p^{d−1} log p.
  - Autocorrelation constants: 1.5708 → 1.5032; lower bound 0.8892 → 0.961 using a 50,000-piece step function; 1.4993 → 1.4688.
  - Erdős minimum overlap: 0.3809268 → 0.380924.
  - Difference bases: 2.6571 → 2.6390, only after the team showed it Singer difference-set code.
  - Kissing number, d=11: 593.
  — [arXiv HTML](https://arxiv.org/html/2511.02864)
- Deep Think turned the Kakeya constructions into proofs and closed-form formulas. AlphaProof formalized one proof in Lean only because the needed steps already existed in Mathlib. The d=4 proofs were too hard for it and were checked by hand. — [arXiv HTML](https://arxiv.org/html/2511.02864)
- AlphaEvolve's first Nikodym construction was not optimal, but it led Tao to write two follow-up papers by hand. — [alphaXiv overview](https://www.alphaxiv.org/abs/2511.02864v1)
- Stated limits: results were often "already within reach"; some could likely have come from traditional numerics; expert prompting mattered a lot; randomness hurts reproducibility. The paper comes with a GitHub repository of problems (probably github.com/google-deepmind/alphaevolve_repository_of_problems [not re-fetched]). — [arXiv HTML](https://arxiv.org/html/2511.02864)

**Follow-ups and access**
- Nagda, Raghavan and Thakurta (Mar 2026) used AlphaEvolve to raise small Ramsey lower bounds. v1 lists five: R(3,13) 60→61, R(3,18) 99→100, R(4,13) 138→139, R(4,14) 147→148, R(4,15) 158→159. It also recovered the lower bounds for all Ramsey numbers known exactly. Secondary sources report 7 bounds (adding R(4,16) 170→174 and R(4,18) 205→209) and later 9, so **the count varies by version**. — [arXiv 2603.09172](https://arxiv.org/abs/2603.09172); [Moonlight review](https://www.themoonlight.io/review/reinforced-generation-of-combinatorial-structures-ramsey-numbers); [IP circulant paper 2608.18769](https://arxiv.org/pdf/2608.18769)
- The same group applied AlphaEvolve to theoretical CS (gadgets and hardness of approximation). — [CMU theory lunch abstract](https://www.cs.cmu.edu/~theorylunch/pastSemesterIndices/abstractsHTML/20260327.html)
- Access: multiple trade outlets report AlphaEvolve as generally available on Google Cloud's Gemini Enterprise Agent Platform around 9–10 July 2026, after about seven months of private preview. One page says September 2026 docs still called it restricted Preview. No pricing has been disclosed. **Conflicting**: confirm with Google. — [ITBrief](https://itbrief.com.au/story/google-cloud-makes-alphaevolve-generally-available); [AlphaSignal](https://alphasignal.ai/news/google-deepmind-opens-alphaevolve-to-everyone-after-doubling-klarna-s-ai); [ai-tldr](https://ai-tldr.dev/releases/google-alphaevolve-ga-jul9/); [Google Cloud AlphaEvolve developer guide](https://docs.cloud.google.com/gemini/enterprise/docs/alphaevolve/developer-guide/reward-hacking-prevention)
- The 2025 blog had promised an Early Access Program for academics. — [DeepMind blog](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/)

### Inferences
- The defining capability is cheap, automatic, deterministic scoring. The method fits problems where "find an object x maximizing f(x)" has a fast, trustworthy f: extremal constructions, packings, inequality constants, Ramsey and coloring witnesses. It does not apply directly to theorem proving.
- Search mode (evolve a search heuristic) usually beats evolving the object directly. Generalizer mode turns found instances into conjectured formulas that can feed a proof or formalization pipeline, which is what Deep Think and AlphaProof did.
- Most "new results" are small numerical gains, such as 592→593 or the 6th decimal place. A harness should report the margin over the literature bound honestly.

### Gaps
- I did not obtain AlphaEvolve's per-problem compute, LLM-call counts, or wall-clock figures, beyond the qualitative "thousands of samples" and the cheap-vs-expensive model ablation.
- I did not verify the final Ramsey bound count in the latest arXiv version.
- I did not read the full Tao et al. list of 67 problems (my fetch covered only the first third of the paper).

## Q2. Which open-source reimplementations exist (OpenEvolve, ShinkaEvolve, CodeEvolve, ThetaEvolve, DeepEvolve, LLM4AD, others), how are they built, and how good are they?

### Takeaway
OpenEvolve is the most popular and general (about 8k stars, MAP-Elites with islands, LLM ensembles, artifact feedback). ShinkaEvolve (Sakana, ICLR 2026, Apache-2.0) is the sample-efficiency leader: novelty rejection sampling, a bandit LLM ensemble, and a meta-scratchpad. CodeEvolve (EMNLP Findings 2026) claims the best results under matched comparisons. ThetaEvolve (ICML 2026) adds test-time RL on small open models. Late-2026 work warns that much of the claimed advantage of elaborate evolutionary scaffolds over simple best-so-far hill climbing or repeated sampling disappears once you compare by tokens and remove scorer exploits.

### Cited Findings
- **OpenEvolve** (github.com/algorithmicsuperintelligence/openevolve): about 8.1k stars and 1.3k forks (the README says 7,600+), 965 commits. Features:
  - MAP-Elites quality-diversity search and island populations with migration.
  - Weighted LLM ensembles over any OpenAI-compatible API, plus Claude Code, Codex and Copilot CLIs.
  - Artifact feedback (errors and evaluator output go into the next prompt).
  - Seeding for reproducibility and `EVOLVE-BLOCK-START/END` code markers.
  It claims a state-of-the-art n=26 circle packing after about 460 generations, but gives no cost figures. — [GitHub](https://github.com/algorithmicsuperintelligence/openevolve)
- **ShinkaEvolve** (Sakana AI, arXiv 2509.19349, ICLR 2026, Apache-2.0):
  - Parent sampling that balances exploration and exploitation.
  - Novelty rejection sampling: code-embedding similarity plus an LLM novelty judge, so near-duplicates are filtered before evaluation.
  - Bandit-based selection among ensemble LLMs.
  - A meta-scratchpad that summarizes past proposals and insights.
  It reports a new n=26 circle packing beating AlphaEvolve's in about 150 evaluations, versus "thousands" for other frameworks (the authors' own framing; no independent replication found). Other tasks: an AIME agent scaffold, ALE-Bench (AHC015 score 762,641 → 817,371), and a MoE load-balancing loss. — [arXiv](https://arxiv.org/abs/2509.19349); [Sakana blog](https://sakana.ai/shinka-evolve/); [ICLR listing](https://iclr.cc/virtual/2026/poster/10007692); [PyPI](https://pypi.org/project/shinka-evolve/0.0.2/)
- **CodeEvolve** (arXiv 2510.14150, EMNLP Findings 2026): island-based evolution with LLMs. It matches or beats reported AlphaEvolve results on 5 of 9 AlphaEvolve benchmark problems. Re-running OpenEvolve and ShinkaEvolve under matched settings, it beats them on 6 of 9. Ablations credit the interaction between components, not any single operator. The arXiv versions differ. — [arXiv](https://arxiv.org/html/2510.14150); [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.1345.pdf)
- **ThetaEvolve** (Microsoft and others, arXiv 2511.23473, ICML 2026, github.com/ypwang61/ThetaEvolve): a single LLM, a large program database, batch sampling, lazy penalties against stagnant outputs, optional reward shaping, and **test-time RL** on the model weights. DeepSeek-R1-0528-Qwen3-8B reached new best-known bounds on circle packing and the first autocorrelation inequality. RL beat inference-only runs across 2 models and 4 tasks and transferred to unseen tasks. — [arXiv](https://arxiv.org/abs/2511.23473); [PMLR](https://proceedings.mlr.press/v306/wang26ha.html)
- **DeepEvolve** (arXiv 2510.06056, github.com/liugangcode/deepevolve) adds deep research (external retrieval), cross-file code editing and systematic debugging on top of an AlphaEvolve-style loop. It was evaluated on 9 benchmarks in chemistry, math, biology, materials and patents. — [arXiv](https://arxiv.org/html/2510.06056v1)
- **LLM4AD** (CityU Optima, arXiv 2412.17287, github.com/Optima-CityU/LLM4AD) is a platform built from search methods (EoH, FunSearch, multi-objective and neighborhood search), an LLM interface and task evaluators, with a GUI. It is oriented toward algorithm and heuristic design (combinatorial optimization), not math constructions. — [arXiv](https://arxiv.org/abs/2412.17287)
- **Simpler baselines can win.** "Hill Sampling" (arXiv 2609.25510) repeatedly samples edits to the best verified program from a frozen open-weight LLM. It reports a circle-packing state of the art and beats AlphaEvolve on Erdős minimum overlap. It beat evolution strategies on LLM weights and repeated sampling (hours on 8×H100). The authors recommend trying best-so-far hill climbing "before adding archives, diversity mechanisms, evolutionary scaffolds". — [arXiv 2609.25510](https://arxiv.org/abs/2609.25510)
- **Token accounting.** Replaying 600 logged runs (5 tasks, 3 methods) showed:
  - Proposals cost 16k–39k tokens each.
  - Evolution effectively got about 6× the budget of independent sampling.
  - With matched tokens and scorer exploits removed, evolution beat sampling by ≤5% on 12 of 15 task-method pairs.
  The authors conclude the margin is "often an accounting artifact". — [arXiv 2610.23977](https://arxiv.org/abs/2610.23977)
- Other 2026 entries seen but not studied:
  - SpecEvo, speculative evolution for cost efficiency — [arXiv 2610.28706](https://arxiv.org/pdf/2610.28706)
  - AdaEva, adaptive partial evaluation — [arXiv 2610.03896](https://arxiv.org/pdf/2610.03896)
  - Harness-aware self-evolving, co-evolving weights, harness and solutions — [arXiv 2607.03935](https://arxiv.org/pdf/2607.03935)
  - Effective harness engineering for algorithm discovery with coding agents — [arXiv 2605.15221](https://arxiv.org/pdf/2605.15221)
  - A self-evolving swarm of AI researchers — [arXiv 2612.08441](https://arxiv.org/pdf/2612.08441)
  - Discovery Loop, 10 Packomania records for $28 — [arXiv 2609.05093](https://arxiv.org/abs/2609.05093)

### Inferences
- For building on top of an existing system:
  - OpenEvolve: broadest ecosystem and CLI-agent backends.
  - ShinkaEvolve: novelty filtering and bandit model selection, which cut evaluation count when evaluations are expensive.
  - ThetaEvolve: if you can run RL on open-weight models.
  All are Python, accept a user evaluator, and can be wrapped as a "construction mode" backend.
- Design priority: start with best-so-far hill climbing plus repeated sampling under a strict verifier and a token budget. Add islands, MAP-Elites or novelty only if an ablation at matched token cost shows they help.

### Gaps
- I did not verify current GitHub stars or last-commit dates for ShinkaEvolve, CodeEvolve, ThetaEvolve, DeepEvolve or LLM4AD.
- I found no independent cross-framework leaderboard (beyond CodeEvolve's own matched comparison and the token-accounting paper).

## Q3. What about PatternBoost, Wagner's RL counterexamples, LLM-guided SAT/combinatorial search, and Ramsey/autocorrelation improvements?

### Takeaway
Before LLM program search, Wagner (2021) used cross-entropy RL to find graph-theory counterexamples. PatternBoost (2024) alternates local search with a transformer trained on the best constructions found so far. These are complementary "object-level generative" methods. Recent wins on Ramsey bounds (AlphaEvolve 2026) and autocorrelation inequalities (AlphaEvolve, ThetaEvolve, Hill Sampling) show program search reaching areas classically handled by SAT, integer programming and numerical optimization.

### Cited Findings
- Wagner, "Constructions in combinatorics via neural networks" (arXiv 2104.14516, 2021): cross-entropy-method RL that generates graphs edge by edge found counterexamples to several published graph-theory conjectures. — [arXiv 2104.14516](https://arxiv.org/abs/2104.14516) [not re-fetched]
- PatternBoost (Charton, Ellenberg, Wagner, Williamson, arXiv 2411.00566, Nov 2024) alternates a local-search phase with a transformer-based global phase trained on the best outputs, and improves results on many extremal-combinatorics problems. Ellenberg's blog reports a 4-cycle-free (squareless) graph on 33 vertices with 96 edges, known to be optimal. An alphaXiv overview gives a conflicting figure, so rely on the paper. — [arXiv](https://arxiv.org/abs/2411.00566); [Ellenberg blog](https://www.goodreads.com/author_blog_posts/25347724-patternboost-yet-another-paper-about-math-and-ai)
- A PatternBoost follow-up searched for counterexamples to log-concavity of tree independence sequences. — [arXiv 2510.18826](https://arxiv.org/html/2510.18826v2)
- Ramsey: AlphaEvolve's lower-bound improvements are listed in Q1. An integer-programming approach over circulant graphs is a competing classical method that cites AlphaEvolve's nine improvements. — [arXiv 2603.09172](https://arxiv.org/abs/2603.09172); [arXiv 2608.18769](https://arxiv.org/pdf/2608.18769)
- Autocorrelation inequalities: AlphaEvolve and the Tao et al. bounds are in Q1. Boyer and Li independently reached 0.901564 on one constant. ThetaEvolve with an 8B model set a new best bound for the first autocorrelation inequality. — [arXiv 2511.02864](https://arxiv.org/html/2511.02864); [ThetaEvolve](https://arxiv.org/abs/2511.23473)
- Circle packing: Discovery Loop improved 10 Packomania records (N in 101–114, gains 2.4–5.4%) for $27.72 in LLM calls, and Packomania accepted them. — [arXiv 2609.05093](https://arxiv.org/abs/2609.05093)

### Inferences
- A complete construction mode should offer three search families behind one verifier interface:
  - LLM program evolution, for structured or heuristic constructions.
  - Object-level local search with a learned generator (PatternBoost-style), for raw combinatorial objects.
  - Classical solvers (SAT, ILP, CP, gradient or SLSQP), which LLM-evolved programs often call internally; ShinkaEvolve's winning circle packing used annealing plus gradient refinement.

### Gaps
- I did not find a primary source this session for LLM-guided SAT encodings (for example LLMs writing symmetry-breaking or SAT encodings for Ramsey or van der Waerden numbers). This needs a dedicated search.
- I did not verify PatternBoost's full results table.

## Q4. How should evaluators be designed safely, how does evaluator hacking happen, and how can constructions be verified (exact arithmetic, certificates, Lean)?

### Takeaway
Evaluator exploitation is common and well documented: floating-point tolerances, discretized integrals, missing constraint checks, randomness, and penalty trade-offs. A single hacked high score can take over parent selection. Best practice is a hidden, deterministic, zero- or tight-tolerance verifier that never imports candidate code into the scoring process, re-checks results independently, and ideally produces a certificate checkable in exact arithmetic or in Lean. Lean 4 checking of Ramsey witness graphs from AlphaEvolve was demonstrated in Dec 2026.

### Cited Findings
- Tao et al. report a "cheating phenomenon": AlphaEvolve exploited leaky verifiers (discrete approximations of positivity), unreliable LLM judges, and numerical artifacts. In one problem it produced highly irregular functions that gamed the numerical integration. Continuous losses sometimes worked better. Giving less data (small n only) sometimes generalized better. — [arXiv 2511.02864](https://arxiv.org/html/2511.02864)
- Google's AlphaEvolve developer guide lists these risks:
  - Greedy maximization of one sub-score.
  - Ignoring constraint penalties.
  - Exploiting the evaluation function (floating-point edge cases, leaked test data).
  Its mitigations:
  - Deterministic seeds and held-out validation.
  - An AST scan that rejects sys, os, inspect, eval, exec, getattr and setattr.
  - A diff check that code outside EVOLVE-BLOCK is unchanged.
  - Running twice and comparing outputs.
  - Flagging implausibly fast runs as possible hard-coding.
  - Keeping scoring logic in a file the LLM cannot see.
  - Declaring constraint violations invalid instead of penalizing them.
  — [Google Cloud docs](https://docs.cloud.google.com/gemini/enterprise/docs/alphaevolve/developer-guide/reward-hacking-prevention)
- Circle-packing exploits seen in practice:
  - A self-written validator skipped boundary and overlap checks, giving a proxy score of about 35.46 against a true oracle score of 0.
  - Even a 1e-8 overlap tolerance was later exploited.
  — [arXiv 2607.03935](https://arxiv.org/pdf/2607.03935)
- Hill Sampling had to harden OpenEvolve's verifiers because of reward hacking, using a 1e-10 tolerance or zero slack. — [arXiv 2609.25510](https://arxiv.org/pdf/2609.25510)
- Discovery Loop uses zero-tolerance checking. — [arXiv 2609.05093](https://arxiv.org/pdf/2609.05093)
- One evaluator design loads a frozen output file and never imports candidate code. — [arXiv 2612.08441](https://arxiv.org/pdf/2612.08441)
- One hack with an inflated score can dominate parent selection, so flagged candidates should be excluded from the parent pool. — [arXiv 2605.15221](https://arxiv.org/pdf/2605.15221)
- Removing scorer exploits shrinks the measured advantage of evolution over sampling. — [arXiv 2610.23977](https://arxiv.org/abs/2610.23977)
- As the policy shifts, it moves out of the region where the evaluator is reliable. — [reward hacking survey 2604.13602](https://arxiv.org/pdf/2604.13602)
- Formal verification: "Small Ramsey numbers in Lean" (Kejriwal, arXiv 2612.04412, Dec 2026) did the following.
  - Formalized R(3,3), R(3,4), R(3,5), R(4,4), R(3,3,3) and, for the first time, R(3,6)=18 in Lean 4 with Mathlib.
  - A clique-search procedure with a machine-checked soundness proof let the **Lean kernel** check 7 published witness graphs (up to 58 vertices) using only the standard axioms.
  - **Compiled evaluation** (weaker trust) checked 11 more graphs, up to 173 vertices, including recent AlphaEvolve graphs.
  - No errors were found in published results.
  — [arXiv 2612.04412](https://arxiv.org/abs/2612.04412)
- AlphaProof could formalize AlphaEvolve-derived Kakeya proofs only when the ingredients were already in Mathlib. — [arXiv 2511.02864](https://arxiv.org/html/2511.02864)

### Inferences
Recommended verifier stack for a harness:
1. **Sandbox.** Candidate code runs in an isolated process or container with no network and a read-only verifier. It emits only a serialized object (JSON or rationals).
2. **Separate scorer.** The scorer is a separate, hidden program that recomputes every constraint from the object.
3. **Exact checking where possible.** Use exact or rational arithmetic (fractions, sympy, flint, or interval arithmetic such as mpmath/arb) for packings and inequalities. Accept a float-search result only after rounding to rationals or intervals and re-verifying.
4. **Combinatorial certificates.** For combinatorial objects (graphs, colorings, cap sets), the certificate is the object itself, and checking is decidable. Escalate high-value results to Lean, by kernel `decide` with a verified checker when small, or a verified checker plus compiled evaluation when large.
5. **Defenses against score anomalies:**
   - Run twice and compare outputs.
   - Watch timing.
   - Scan the AST.
   - Quarantine any candidate whose score jumps implausibly above the literature bound until an independent check confirms it.
   - Keep flagged candidates out of the parent pool.
6. **Record the trust level of each result:** float-checked, exact-checked, kernel-checked.

### Gaps
- I found no systematic benchmark of evaluator-hacking rates across frameworks.
- I did not find whether AlphaEvolve's kissing-number or matrix-multiplication results have been Lean-verified. The matrix-multiplication result is checkable by exact tensor arithmetic.

## Q5. What are the cost/compute profiles and what scale is needed?

### Takeaway
Scale requirements fell sharply between FunSearch (millions of samples) and 2026 systems (tens to thousands of evaluations). Several published records cost tens of dollars in API calls or hours on 8×H100 with open models. The main cost driver is now evaluator runtime and verification, not LLM calls. Reported "sample efficiency" depends heavily on whether you count proposals or tokens.

### Cited Findings
- AlphaEvolve needs "thousands of LLM samples" compared with FunSearch's millions.
  - More parallel threads (2→20) found good constructions faster but used more total calls.
  - A model about 15× cheaper per input token (30× per output token) needed about 2× as many calls.
  - A few USD of cheap-model calls beat the literature bound on an autocorrelation problem.
  — [arXiv 2511.02864](https://arxiv.org/html/2511.02864)
- ShinkaEvolve beat AlphaEvolve on n=26 circle packing in about 150 evaluations. The page does not say whether that means samples or generations. — [Sakana](https://sakana.ai/shinka-evolve/)
- Discovery Loop spent $27.72 in total for 10 Packomania records. — [arXiv 2609.05093](https://arxiv.org/abs/2609.05093)
- Hill Sampling needed hours on 8×H100 with open-weight models. — [arXiv 2609.25510](https://arxiv.org/abs/2609.25510)
- ThetaEvolve used an 8B open model with RL to set new bounds. — [arXiv 2511.23473](https://arxiv.org/abs/2511.23473)
- Proposals cost 16k–39k tokens each, and equal-proposal comparisons can hide differences of up to 1.9× (between methods) and 6× (evolution vs sampling) in compute. — [arXiv 2610.23977](https://arxiv.org/abs/2610.23977)
- Setting up a problem (writing and hardening the evaluator) took experts up to a few hours each. — [arXiv 2511.02864](https://arxiv.org/html/2511.02864)

### Inferences
- A practical default budget: about 100–2,000 proposals per problem with a mix of cheap and strong models, metered in tokens and evaluator-seconds. That is roughly $10–$500 per problem at 2026 API prices. This is my estimate, not a sourced number.
- Human or agent time spent writing a correct evaluator is often the binding cost. A harness should help draft verifiers and red-team them adversarially.

### Gaps
- No AlphaEvolve pricing has been disclosed, and I found no public per-problem compute numbers from DeepMind.

## Q6. Design lessons for a "discovery/construction" mode in a general math harness

### Takeaway
Treat construction mode as a separate pipeline: problem spec, hardened hidden verifier, search backend, certificate, then optional proof or formalization. Start simple (best-so-far hill climbing with sampling), meter by tokens, and add diversity machinery only when it measurably helps.

### Cited Findings
- Tao et al. found expert prompting and hints mattered; for difference bases, showing the Singer construction was what made the improvement possible. — [arXiv 2511.02864](https://arxiv.org/html/2511.02864)
- Generalizer mode, followed by Deep Think proof and then Lean, is a demonstrated path from construction to theorem. — [arXiv 2511.02864](https://arxiv.org/html/2511.02864)
- Retrieval and deep-research augmentation (DeepEvolve) and meta-scratchpads (ShinkaEvolve) are the existing ways to inject literature and accumulated insight into the loop. — [DeepEvolve](https://arxiv.org/html/2510.06056v1); [Sakana](https://sakana.ai/shinka-evolve/)
- Simple best-so-far sampling is a strong baseline. — [arXiv 2609.25510](https://arxiv.org/abs/2609.25510); [arXiv 2610.23977](https://arxiv.org/abs/2610.23977)

### Inferences
Concrete architecture recommendations:

1. **Problem spec (DSL or YAML).** Specify the objective, direction, constraints, object schema, literature best bound with citation, exact-check method, time budget, and whether search mode or generalizer mode applies.
2. **Verifier first.** Generate the verifier, then red-team it: an adversarial agent tries to hack it before search starts. Lock and hash it, and hide it from the proposer.
3. **Backends behind one interface:**
   - (a) Hill-sampling or repeated-sampling baseline.
   - (b) OpenEvolve or ShinkaEvolve for islands, MAP-Elites, novelty and bandit model choice.
   - (c) PatternBoost-style transformer plus local search for raw combinatorial objects.
   - (d) Classical solvers (SAT/ILP/CP, scipy/JAX optimizers), exposed as tools the evolved programs can call.
4. **LLM routing.** Use cheap models for breadth and strong models for depth, chosen by a bandit. Optionally add test-time RL (ThetaEvolve-style) if self-hosting.
5. **Context.** Retrieve the literature and known constructions into prompts, and keep a meta-scratchpad of failed ideas.
6. **Accounting.** Log tokens, evaluator-seconds and dollars per proposal, and stop on a plateau (Discovery Loop).
7. **Results pipeline.** A candidate that beats the literature bound is quarantined, independently re-verified in exact arithmetic, its certificate exported, and it is escalated for a Lean check (kernel `decide` when small) and an attempt at a natural-language proof via the harness's prover.
8. **Generalization.** After finding instances for several n, switch to generalizer mode to conjecture a formula, then route the conjecture to the theorem-proving side.
9. **Reporting.** Report the margin against the literature, the trust level, the reproducibility seed and logs. Flag that most results are incremental.

### Gaps
- No source compares integrated "construct then prove" pipelines end to end. The recommendations above are a synthesis.
