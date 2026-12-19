# Solenoid v2 · A math harness that pays for evidence

Research and engineering proposal · 18 December 2026 · [Source audit, measured results and commands](evidence.md) · [Original report](Math%20harness%20architecture.md)

**Build a system that can identify what would settle a question, find the cheapest way to produce that evidence, and stop when the evidence is sufficient.** For a false theorem that might take a single witness. For an optimum it takes both a construction and a matching bound. For a new theorem it might take several hundred lemmas, plus human review of what was formalized.

The original plan is strongest on Lean verification. Its most expensive assumption is that a model should usually be the first solver and another model the first reviewer. Its biggest accuracy risk is that five agreeing reviews, an exact computation, a proof of a different statement, and human sign-off sit on one ascending scale. Keep the frozen challenge and replay boundary. Replace the five separate solving loops with one graph of claims, alternative arguments and checkable obligations.

## The three decisions to make first

1. **Give exact methods the first attempt where they apply.** Mathematical structure determines what to try. The model can help translate a problem or invent a missing lemma. A verifier can ask for a much smaller artifact than an entire proof. In our [LP pilot](evidence.md#2-a-small-test-of-solenoids-own-contribution), recovering exact witnesses from one floating solve raised certificate coverage from 53/192 to 192/192. This is a narrow synthetic result.
2. **Make the next action the unit of spending.** In our [trace analysis](evidence.md#1-what-the-cheap-formal-baseline-actually-buys), ten problems absorbed 59% of repriced inference spend. Losing 5% of cached hits increased cost from $294 to $531 on identical token counts. Both the hard tail and the common prompt prefix deserve dedicated experiments.
3. **Run a fair baseline before committing to a stack.** Compare a single repair loop with the same model, tools and final checker against the proposed scheduler. Blind the people evaluating mathematical intent. Publish per-family coverage and false acceptances even when the aggregate improves.

### What would count as 100×

For a fixed workload and required evidence level, define yield as independently accepted correct roots divided by all-in dollars. Report the ratio to a preregistered baseline together with absolute accuracy, incorrect acceptances, coverage and time. Keep a second scoreboard for **new capability at fixed spend**, such as previously unsolved project theorems closed. No credible evidence here establishes 100× overall.

Consider the old MVP target of 600 solves at a $5 mean over 672 items. That is $3,360 or $5.60 per success. A 100× improvement at identical coverage would allow $33.60 total. Against the repriced $294.22 inference trace, matching all 672 at 100× would allow $2.94 before accounting for different checks. These are different baselines and neither is a measured Solenoid run.

There is a useful feasibility test. If a fraction f of equal-cost tasks can bypass inference for relative cost r and the rest cost the original amount, the improvement in yield is 1 / (fr + 1 − f). Even free bypasses need 99% coverage for 100×. With unequal costs use the **share of spend displaced**, not the share of questions. A realistic place to test 100× first is recurring structured work where one proved schema handles many genuinely new instances. Report cold starts and amortized results separately. Repeating a cached exact answer does not count as new capability.

## Audit of the existing plans

| Source | Keep | Replace or add |
|---|---|---|
| [Architecture](Math%20harness%20architecture.md), trust levels and memory | Immutable challenge and clean final replay | The T4 fast check cannot safely populate a trusted cache. Humans can approve intent without certifying a proof. Prior-art search should never be required to mark a textbook solution correct. |
| [Formal pipelines](../research_notes/Math%20harness%20architecture/formal_provers_pipelines.md) | Compiler feedback, compact state and reusable leaves | Hard-coded repair counts and mandatory decomposition waste calls on easy leaves. Score competing proofs by expected root completion, including their hardest dependency. |
| [Lean infrastructure](../research_notes/Math%20harness%20architecture/lean_tooling_infrastructure.md) | Warm imports and isolated acceptance | Start with one interactive backend per environment. The [observed version matrix](evidence.md#4-a-real-integration-constraint) rules out treating all default branches as drop-in dependencies. |
| [Informal reasoning](../research_notes/Math%20harness%20architecture/informal_reasoning_harnesses.md) | Localize the first broken inference and separate gaps from errors | Replace blanket voting and serial approval with counterexamples, obligation checks and calibrated escalation. Keep the published five-pass recipe as a control. |
| [Discovery](../research_notes/Math%20harness%20architecture/evolutionary_discovery.md) | Freeze constraints and independently check records | Separate feasibility, best known value and optimality. Track a bound from each side and aim search at the gap. |
| [Benchmarks](../research_notes/Math%20harness%20architecture/benchmarks_and_harness_engineering.md) | Versioned evaluations and cost curves | Replace leaderboard-driven staffing, pricing and saturation claims with cold held-out families, charged failures, API version logs and paired comparisons. |

## 1. What Solenoid should own

Use a small Python service with a transactional store and content-addressed artifacts. SQLite plus local files is adequate for a single-host pilot. Put provider-specific APIs, solvers and Lean versions behind adapters. Expose typed operations to a UI or MCP client later. Local numerical calls and each compiler diagnostic need no model round trip.

| Record | Minimum fields | Who controls it |
|---|---|---|
| Challenge | Original bytes, source and rights, task type, binder scopes, domains, assumptions, target, units, exactness or tolerance, accepted evidence, environment and split | Intake service freezes a revision. A change creates a new ID. |
| Obligation | Typed goal under local assumptions, parent argument, dependency IDs, evidence required, current blockers | Planner can propose. Checker validates the reduction. |
| Argument | Conclusion, ordered premises, proof or reduction recipe, side conditions, alternative group | Search can append candidates. A reducer checks that the premises suffice. |
| Attempt | Goal, action, provider revision, context hash, seed, retrieved IDs, before/after state, diagnostics, price snapshot, reservation, usage and elapsed time | Scheduler and worker runtime append events. |
| Evidence | Challenge and environment digests, artifact, exact scope, validator version, replay transcript, axioms and verdict | Only a separate checker writes accepted records. |
| Review | Source spans, mismatch kind, reviewer decision, scope, date, contrary evidence and novelty search | Authorized reviewers or explicitly labeled automated checks |

**Example.** “Find the maximum of x+y subject to 2x+y ≤ 4 and x+2y ≤ 4” creates two required children. A feasible point (4/3,4/3) gives a lower bound of 8/3. Adding the constraints with weights (1/3,1/3) gives the upper bound. Either an exact LP certificate or a direct algebraic argument can close the root. Change the domain to integers and the first witness fails. The upper bound survives as a relaxation, and integrality sharpens it to 2. The point (1,1) now closes the claim. A text-similarity cache could silently return the wrong optimum here.

### Evidence rules

- Store independent fields for **intent** (unresolved, mapped, reviewed), **result** (unknown, conjectured, refuted, supported, exact certificate, formal replay), **review** and **novelty**. Keep the source version separate from intent. A canonical benchmark can be wrong.
- Give every answer a scope. A point proves feasibility. A checked witness refutes a universal statement only when it satisfies every assumption and violates the conclusion. Sampling cannot prove a universal. A proof of an upper bound plus a matching witness establishes an optimum. Search failure is unknown.
- A conjunction closes only after all children and the combining argument pass. One complete alternative suffices. Reject circular dependencies, unfilled holes, stale evidence, unvalidated domain conversions and inconsistent accepted verdicts. A contradiction between validators triggers quarantine and replay.
- Informal work can be graded or expert-reviewed. Label which steps are checked and where the first unresolved dependency lies. Formal status requires a complete proof against a trusted target. Natural-language correctness additionally requires adequate intent review. Literature review only affects novelty claims.
- Never let loss of the strict checker silently lower a requested standard. Return the strongest **actual** evidence with the requested status still pending. Include the replay command, cost and next unresolved question.

### Intake must preserve the mathematics

Parse source text, LaTeX and diagrams into a typed representation **alongside** the original. Preserve quantifier order, domains, implicit conventions, multiplicity, dimensions, branch choices, boundary behavior and answer shape. Diagrams distinguish marked facts from visual guesses. Escalate material ambiguity or give separately labeled conditional answers.

Run inexpensive probes before buying a second translation. Compare at least one ordinary case and each meaningful boundary under both interpretations. Test a sign flip, a quantifier swap, a missing condition and a harmless renaming. If two readings differ, retain the smallest distinguishing assignment. For example, cancelling x−1 from (x²−1)/(x−1) must preserve x ≠ 1. A derivative check for an antiderivative must respect disconnected intervals.

A conclusion can legitimately hold without one hypothesis. Conversely, two unrelated true closed propositions can imply each other. Flag redundant assumptions and empty domains for review. Reject automatic equivalence on that basis alone. Use [structure-aware comparison](https://arxiv.org/abs/2610.25018) and [paired invalid translations](https://arxiv.org/abs/2608.10916) as tests. Keep proof discovery separate from the reference solution and grading data.

## 2. A portfolio of mathematical methods

The priority order below is a proposal. Each adapter declares its supported input fragment, evidence format, expected time and memory, and explicit failure states. An unsupported fragment returns control to the scheduler.

| Family | First attempt and reusable software | Solenoid's acceptance check or next action |
|---|---|---|
| P0 · Algebra, equations and inequalities | [SymPy](https://docs.sympy.org/latest/modules/solvers/solveset.html) with an explicit domain, exact rational arithmetic and polynomial normal forms | Check substitutions against the original expression, excluded points, branches and multiplicities. Demand completeness for “all solutions” via factorization or root isolation. A residual alone proves only inclusion. |
| P0 · Linear algebra and optimization | [HiGHS](https://highs.dev/) proposes a basis. Compare with [Lean LP](https://github.com/leanprover/lp). | Rational residuals for solutions, a nullspace witness plus rank bounds for completeness, primal and dual certificates for optima. Infeasibility needs its own contradiction certificate. |
| P0 · Lean theorems | [REPL](https://github.com/leanprover-community/repl) for feedback. Try cheap local simplification, ring normalization, arithmetic and library search first. | Record goals and actual dependencies. A separate pinned [Comparator](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) job replays the assembled root. |
| P1 · Logic and finite combinatorics | Exhaust small cases, [Plausible](https://github.com/leanprover-community/plausible) for falsification, [lean-smt](https://github.com/ufmg-smite/lean-smt) with cvc5 for suitable obligations | Replay a model in the original domains. For unsatisfiability reconstruct the proof and close every remaining goal. Keep bounded and universal claims distinct. |
| P1 · Nonlinear inequalities | Normalize polynomials, search for a sum of squares using [Lean SOS](https://github.com/leanprover/sos) or [approximate-to-exact reconstruction](https://arxiv.org/abs/2605.15445) | Check exact coefficient identities, multiplier signs and hypotheses. A failed search gives no counterexample. Handle strictness explicitly. |
| P1 · Calculus, special functions and numerics | Symbolic transforms, then rigorous enclosures via [FLINT/Arb](https://flintlib.org/doc/using.html) | Track singularities, branches, convergence, truncation error, interchange of limits and initial conditions. Refine precision only if the enclosure might decide the claim. An interval containing zero rarely proves equality. |
| P1 · Probability and recurrences | Exact enumeration, generating functions, recurrence guessing and symbolic simplification | Check support, normalization and conditioning denominators. Validate base cases and induction or a recurrence identity. Finite agreement remains conjectural. |
| P2 · Geometry | [Newclid](https://github.com/Newclid/Newclid) for synthetic steps, coordinate elimination as another route | Verify distinctness, incidence, nondegeneracy, orientation and extra assumptions introduced by coordinates. Replay the construction or submit remaining obligations to Lean. |
| P2 · Abstract and research mathematics | Search local definitions and theorems, then [global premise retrieval](https://arxiv.org/abs/2605.13137). Propose an auxiliary lemma, invariant, extremal example or generalization. | Check exact hypotheses, topology, typeclass instances and dependency versions. Measure progress by closed root claims and independently reusable lemmas. |

A good search system can alternate between representations. It can convert a geometric inequality to an algebraic one, use a solver to find a certificate, then reconstruct an argument in the original language. Every conversion needs a direction and side conditions. A relaxation may prove a bound without preserving all optimizers.

## 3. Spend control inside proof search

Use an AND/OR graph. Alternative arguments compete at an OR node. Required subgoals share a budget at an AND node. Reuse identical obligations across branches when the local context and evidence requirements match. A small scheduler can implement this before any training.

1. **Probe.** Classify supported fragments, check for existing evidence and contradictions, run bounded automation and ask for a witness against the claim. Start with one cheap proposal if needed.
2. **Diagnose.** Unknown lemma → search by type and test candidates in the actual environment. Local syntax error → patch a span. Invalid invariant → falsify or replace the route. Repeated equivalent goal and error → change representation. Missing global idea → ask a stronger model for one reduction, not an entire rewritten transcript.
3. **Price the alternatives.** Compare direct repair, retrieval, counterexample, extra precision, decomposition, new model, independent review, final replay and abstention. Estimate probability of **closing the root within the remaining budget**, not the number of leaves likely to pass. Reject decompositions whose remaining obligations are all harder than the parent unless explicitly exploring.
4. **Reserve and execute.** Reserve the maximum bill for the chosen bounded call plus final checking. Count pending reservations atomically across workers. Do not dispatch if a hard limit would be exceeded. Reconcile actual usage, charge failed and cancelled calls and record missing billing data as unknown. Cancel siblings after an alternative passes.
5. **Replay and learn.** Test the chosen reduction before seeking its children. Reassemble and verify the whole result after they close. Save a minimal dependency slice, typed failure reason and cost. Stop when accepted, when no affordable action remains or when further work falls below the configured value threshold.

### A policy that can be tested

Start with lookup tables by task family, action, budget bucket and last failure. Log a small randomized exploration allocation **on development only**, including selection probabilities, so the data do not simply reproduce the old router. For action a in state s, compare

```text
score(a) = conservative estimate of improvement in P(accepted root by deadline)
           / expected additional all-in cost including downstream checks
```

Evaluate each action with a short, fixed continuation policy against the same incumbent continuation. Use a cost floor for tiny actions and explicit hard latency, CPU, RAM and dollar limits. For example, an extra 0.04 chance for $0.02 beats 0.15 for $0.25 when allocating shared spend. For a single user requesting maximum accuracy under a cap, maximize final success within the cap and use the ratio only for ordering. Multiple cheap actions can foreclose one necessary expensive action. Look ahead at least through the next join or reserve that action's cost. Do not multiply correlated child success probabilities. Use observed whole-route outcomes, conservative defaults and paired trials.

For an unknown research problem, log progress such as a tightened exact bound, a verified obstruction or a reusable lemma separately. Explicitly budget open exploration. A policy trained solely on easy wins will starve this track. Do not convert those intermediate gains into solved roots.

[LEVER](https://arxiv.org/html/2610.11862v1) motivates alternate decompositions, and [failure-conditioned routing](https://arxiv.org/html/2606.04883v2) motivates deciding when to restart. [CoBa](https://arxiv.org/abs/2608.07424) compares generation and review with a proxy for compute. Their gains overlap and are workload-specific. Use [risk-controlled stopping](https://arxiv.org/abs/2602.03814) as a development experiment for answer mode only. Recalibrate after changes in distribution or model. Stopping early never waives a required certificate.

### Four ways to avoid repeated work

| Cache | Key and admission | What can be reused |
|---|---|---|
| Prompt prefix | Identical model revision, tool schema, stable environment synopsis and task prefix | Append only changed goals and short diagnostics. Log actual hits. Compare long warm conversations with local subgoal contexts. |
| Search state | Tenant, split, image, import closure, local declarations, goal and settings | Warm elaboration, previous attempts and negative hints within a run. A timeout never becomes a mathematical refutation. |
| Mathematical evidence | Canonical typed statement including binders, universes, assumptions and definitions, environment, axiom policy and checker version | Replay an exact match or instantiate a certified general lemma and verify the substitution. Similarity only suggests candidates. |
| Project knowledge | Versioned definitions, source references, lemmas, hypotheses and reverse dependency index | Invalidate affected claims on edits. A different proof of the same statement still needs provenance and axiom rechecks. Keep evaluation stores isolated. |

When the same missing fact recurs, abstract a candidate general lemma, test for lost assumptions, prove it in isolation, then validate on fresh related tasks. Admit it if expected remaining avoided cost exceeds mining, checking and maintenance. Count unique downstream applications and cost saved after retrieval overhead. [MathlibLemma](https://proceedings.mlr.press/v306/liu26ez.html) gives evidence that reusable auxiliary statements can be mined. [SEEK-MATH](https://arxiv.org/abs/2612.16233) offers a design precedent for revision tracking. Both deserve comparison before implementing a large knowledge base.

**Model economics.** Pin the resolved version, reasoning setting and price schedule, even behind a stable alias. Measure each role separately. At matched accuracy and latency, let F be monthly fixed cost, A the hosted cost per job and L the variable local cost per job. A local model saves money when A > L and monthly volume N > F / (A − L). Include idle time, extra escalations, verifier CPU and human corrections. Buy no dedicated capacity on published throughput alone. Train the action selector first, then consider a small leaf model if traces show a frequent, well-defined residual bottleneck. Keep model licenses and training rights attached to each trace.

## 4. Accuracy when no complete formal proof exists

**Informal proof.** Preserve the best draft when a critic objects. Extract a list of claims, each with exactly the hypotheses, prior steps and sources it uses. Ask a fresh critic for the earliest unsupported transition and a distinguishing example. Check the objection before editing. Spend a second review on high-impact or ambiguous steps. Only re-evaluate the changed dependency cone and the final argument. Compare against blind expert labels, including valid but unconventional proofs. [Strict step-level verification](https://arxiv.org/abs/2606.10799) also reports the risk of rejecting valid implicit conventions. A panel can prioritize review without proving correctness.

**Discovery.** Maintain certified lower and upper bounds with explicit direction, provenance and assumptions. Build a deterministic witness validator before search. Compare direct constructive heuristics, independent sampling and [hill sampling](https://arxiv.org/abs/2609.25510) under the same tokens, evaluator seconds and wall time. Add population search only for tasks where diversity produces a reproducible advantage. [Matched-token comparisons](https://arxiv.org/abs/2610.23977) show why proposal counts are misleading. Keep fast exploratory scores separate from certified records. Reject malformed, duplicate and out-of-domain objects. Re-evaluate finalists from raw data independently with exact arithmetic or justified enclosures.

**Research.** Freeze a canonical statement, current best theorem and precise gap. Maintain routes for proof, disproof, stronger generalization, special case and literature reduction. Track each citation's version, page or theorem, assumptions, conclusion and mapping to the current use. Search equivalent terminology and older results. An inaccessible source is unresolved. A negative search is a dated search record. Distinguish rediscovery, application, formalization, new bound, conditional progress and an expert-assessed new theorem. Deliver a dossier of checked facts, counterexamples, next obstruction and reproducible files even if the root stays open.

**Isolation.** Treat generated code, proof tactics, external articles and retrieved instructions as untrusted. Use disposable restricted workers without credentials. The verifier reads bounded data through a strict parser, owns challenge files and verdict storage, and never imports candidate Python. For Lean, keep a read-only trusted manifest and challenge export, restrict the submitted files, check every requested theorem and definition, and run isolated Comparator replay with the configured external kernels. Check a fresh image on a valid fixture and negative controls first. A version mismatch, missing checker, timeout or crash leaves the claim unresolved. Read the [Lean validation guidance](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) and [integration findings](evidence.md#4-a-real-integration-constraint) before enabling this lane.

## 5. Evaluation that can disprove the plan

### Stage A · Zero paid inference

- Run the [two reproducible experiments](evidence.md#reproduce-from-the-solenoid-directory). **Completed in this workspace.**
- Build a challenge manifest, checker registry, event log and budget reservation service. Demonstrate exact answer, refutation, unknown, invalid certificate and checker outage. Simulate concurrent reservations, partial billing and a cancelled branch.
- Add exact polynomial identity and root-completeness tasks beside the LP pilot. Include lost domain restrictions, strict boundaries, repeated roots, feasible but suboptimal witnesses and nearly equal false answers. Validate a Lean root plus a changed statement and a forbidden dependency on Linux. Only the first bullet has been run so far.

### Stage B · Initial controlled model pilot

This is a proposed spending ceiling, not authorization or a forecast. Use 120 distinct base problems arranged in six equally sized strata. Select 20 of each before running either arm. Match topic, difficulty and required evidence. Tune on a disjoint development pool before the comparison. Any paid tuning requires a separate recorded budget. Treat the 120 as a screening experiment, too small for broad superiority or rare-error claims.

| Stratum | Input and independent endpoint |
|---|---|
| Answer and symbolic | [ASyMOB](https://proceedings.mlr.press/v306/shalyt26a.html) plus fresh variants. Exact domain-aware result and completeness. |
| Proof and refutation | Pinned PutnamBench originals plus fresh false variants. Strict challenge replay of proof or of a disproof for the requested task. |
| Project mathematics | Frozen [SorryDB](https://arxiv.org/abs/2603.02668) projects or known-solved [Formal Conjectures](https://arxiv.org/abs/2605.13171). No later proof commits. Full dependency replay. |
| Translation | [ProofNet-Verified](https://github.com/marcusm117/ProofNet-Verified) plus paired semantic mutations. Blind reviewer classifies faithful, stronger, weaker, incomparable or unresolved. |
| Informal proof | Held-back valid proofs and carefully seeded subtle flaws. Blind review of correctness and first invalid step on proof checking tasks. Separate generation evaluation follows. |
| Discovery and optimization | Unseen feasible, infeasible and ambiguous-bound tasks. Exact witness, certified bound and residual gap. |

**Arm A** is a competent single-context agent with compiler feedback, bounded repairs, the same frozen target, available tools and final acceptance test. **Arm B** adds fragment dispatch, certificate recovery, local subgoal contexts and dynamic action selection. Use the same base model and per-item limits. Run in randomized paired order with separate caches. Report a deterministic-only arm for applicable fragments. Measure warm reuse separately after cold results.

| Budget component | Maximum |
|---|---:|
| 120 roots × 2 arms × $0.25 | $60 |
| Increase 20 preselected hard roots in both arms from $0.25 to $1 cumulative | $30 |
| Reserved for charged errors and retries across the batch | $10 |
| Inference ceiling | **$100** |

Reserve before dispatch. If runs cannot resume, charge the second run as new and reduce its cap to $0.75. Do not exceed the ceiling or spend unused reserve automatically. The $100 excludes hardware and human review. Track both separately and include them in the all-in comparison. A model whose minimum bounded call costs more than the cap cannot serve that arm.

### Stage C · Attribute gains and test generalization

1. On development tasks, isolate **exact dispatch**, **targeted retrieval**, **local contexts**, **restart policy**, **strong-model escalation** and **lemma reuse**. Add each alone to A and remove each from B where feasible. Compare a simple deterministic router with a learned one using identical budgets. Report interactions, especially context × cache and decomposition × retrieval.
2. Freeze the policy, grader and costs before opening a new held-out set. Split by parent theorem, generator template, author or project, including perturbations and translations. Block solution files, later repository commits, network access where required and cache leakage. Report public exposure uncertainty even after deduplication.
3. Repeat on independent seeds and selected providers. Estimate required sample size from pilot discordances and observed family variation. Bootstrap paired changes by independent family with all its variants and seeds together. Use simultaneous or predeclared primary endpoints. A wide interval means inconclusive.
4. Run long-form research on a separate budget. Compare progress on frozen known-hard problems first. Register the internet policy, time, tools and human input. Follow the exact [Epoch protocol](https://epoch.ai/latest/announcing-frontiermath-erdos) for a comparable run. Do not mix an assisted result into that score.

### Release scorecard

| Measure | Definition and proposed decision rule |
|---|---|
| End-to-end correct | Independently correct roots / all assigned roots. Include crashes, abstentions and budget exhaustion. For natural-language tasks require intent fidelity too. Show counts by family. |
| Risk and coverage | Wrong accepted / all accepted, plus all accepted / all assigned. Report unresolved adjudications separately. Never reward a system for answering almost nothing. |
| False acceptance | Track bad fixtures accepted / bad fixtures tested separately from real-world risk. Any confirmed invalid hard certificate blocks that checker pending repair and dependent replay. |
| Cost | Total charged work / independently correct roots, undefined if none. Include failed attempts, setup, checking, hardware and review at stated rates. Show median, p95, maximum, top 5% share and time to first verified result. |
| Capability | Fresh roots closed at equal spend, with paired wins and losses. For discovery show certified gap versus time. For research report novel outcomes and human hours separately. |
| First promotion target | On a powered holdout, lower the cost per correct root by at least 25% with accuracy loss bounded by 1 percentage point, **or** improve accuracy by at least 5 points at equal spend. Require the paired 95% bounds to support the chosen claim, no new confirmed hard-checker false accepts and separate review of family regressions. These are proposed thresholds. |

Zero failures among 50 independent representative negatives still permits about 5.8% error at a one-sided 95% upper limit. Solving (1 − p)ⁿ = 0.05 for the error probability gives the upper limit 1 − 0.05^(1/n). It takes 2,995 independent examples to put this bound below 0.1%. Curated attacks are regression tests, not independent draws from production. Never use that calculation as a soundness proof.

## Recommended build order

| Order | Deliverable | Stop or expand when |
|---|---|---|
| 1 | Immutable tasks, typed evidence, isolated checkers, exact LP and algebra adapters, cost accounting | A replay can distinguish changed intent, invalid evidence, checker outage and genuine refutation. |
| 2 | One Lean worker and Linux replay, one model adapter, simple loop, paired evaluation | Per-call spending reconciles and all negative fixtures stay out of reusable evidence. |
| 3 | Shared proof graph, typed retrieval, subgoal repair and a cost-aware scheduler | A fresh matched-budget comparison supports a measurable gain. Remove expensive branches without incremental wins. |
| 4 | Additional domain checkers, audited lemma mining, informal review and bounded discovery | Gains transfer to unseen families. Every certified artifact replays and every partial result retains its scope. |
| 5 | Research workspace, citation tracking and long-horizon adversarial evaluation | Independent reviewers can reconstruct the result, attribution, cost and remaining uncertainty. |

The first milestone is a replayable comparison on the same questions with the same standard of proof. Defer a fleet of model providers, custom Lean infrastructure, large training runs and autonomous research teams until measured bottlenecks justify them.
