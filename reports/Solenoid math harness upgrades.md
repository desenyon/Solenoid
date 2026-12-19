# Engineer Verified Compounding for Mathematical Discovery

Solenoid should pursue 100× improvement by **compounding exact solving, checked reuse, and root-aware routing**, not by adding model votes or weakening evidence. The immediate priority is to repair the storage, accounting, evaluation, arithmetic-bound, and language defects identified in the current tree; then build domain-aware algebra, exact linear algebra, and generalized LP as the first new solver slices; then introduce an explicit AND/OR proof graph and learn only from final root outcomes. This report consolidates **293 deduplicated, prioritized proposals**, including 48 current-code corrections, 86 certificate-backed solver expansions, and 159 adaptive, evaluation, performance, security, language, and UX upgrades. The first credible 100× target is recurring structured work where one checked schema or verified lemma eliminates most downstream inference, with cold and amortized results reported separately. **No current Solenoid measurement demonstrates 100× overall**, and no speedup should be promoted unless independently accepted accuracy, coverage, evidence grade, and false-acceptance gates hold. The first 25 changes below are deliberately small, testable code changes that establish the substrate on which every later optimization depends.

## Verification-first compounding is the only credible 100× path

The current prototype already has a valuable trust boundary: exact certificates are replayed, evidence is content-addressed, reservations are atomic, and checked, interpreted, local-only, and unknown outcomes are distinguished. The read-only audit found **47 passing tests and one opt-in Lean skip**, clean Ruff output, and differential agreement on **500 random LPs and 150 random root/multiplicity families**. It did not demonstrate a false checked mathematical certificate. It did, however, reproduce failures in concurrent migration, fallback budgeting, calculus canonicalization, benchmark validation, cache recovery, scope mutation, and English quantity selection, alongside code-confirmed arithmetic and process-isolation risks ([code audit](../research_notes/Solenoid%20math%20harness%20upgrades/code_audit.md)).

| Measured fact, not a forecast | What it justifies |
|---|---|
| The LP pilot’s exact witness recovery increased certificate coverage from **53/192 to 192/192** on a narrow synthetic workload. | Exact reconstruction is a high-priority vertical slice, not evidence of general 100× capability ([Solenoid v2](solenoid-v2.md)). |
| In one repriced trace, the ten most expensive problem IDs consumed **59.05%** of spend; a 5% cached-hit loss changed the estimate from **$294 to $531** on identical token counts. | Optimize whole routes, hard-tail actions, and actual cache hits rather than average leaf success ([Solenoid v2](solenoid-v2.md)). |
| A 20-task implementation experiment reported **12.2% fewer heuristic credits** for the adaptive policy, with worker startup dominating many tiny tasks. | Retain the adaptive control, but profile process startup before claiming dollars or capability gains ([platform research](../research_notes/Solenoid%20math%20harness%20upgrades/platform_evaluation.md)). |
| There is no powered holdout, independent production-like sample, strict Linux replay result, or measured all-in dollar comparison supporting 100×. | Every 100× statement remains “not demonstrated” until the preregistered gate below passes ([platform research](../research_notes/Solenoid%20math%20harness%20upgrades/platform_evaluation.md)). |

For a fixed workload and requested evidence grade, define **yield = independently accepted correct roots / all-in cost**. All-in cost includes failed and cancelled generation, retrieval, checker CPU, final replay, setup, hardware, and human review at stated rates. Report accuracy, wrong accepted/accepted, coverage, unknowns, wall time, p95/max cost, and fresh roots at equal spend beside the ratio. A 100× claim requires the **lower bound of a preregistered paired interval** to exceed 100 at the same evidence standard, with no unreviewed accuracy or coverage collapse and zero confirmed invalid hard-certificate acceptances. Exact repeats are replay economics, not new capability ([Solenoid v2](solenoid-v2.md)).

The arithmetic explains the strategy. If a fraction `f` of equal-cost tasks bypasses inference at relative cost `r`, yield improves by `1 / (fr + 1 − f)`; even free bypasses require **99% coverage** for 100×. Consequently, the realistic route is not a slightly better prompt. It is a portfolio in which exact adapters decide supported fragments, a checked AND/OR graph shares obligations, generalized lemmas instantiate only after side conditions and replay, and a conservative policy spends model calls only on the remaining bottleneck. Similarity, model reviews, evolutionary fitness, and informal verification can propose or prioritize work; none can satisfy a hard evidence requirement ([adaptive research](../research_notes/Solenoid%20math%20harness%20upgrades/adaptive_search.md)).

**Backlog conventions.** P0 means release-blocking or the next dependency-enabling increment; P1 means the next measured expansion; P2 means later or research-scale work. Dependencies are item IDs, and row order is not a substitute for priority. In the correctness table, **M** means locally reproduced/measured, **C** means code-confirmed without a destructive exploit, and **R** means a concrete risk/refactor. Every other backlog entry is a **proposal**, even when its design is motivated by published external evidence. Effort and gains must be measured on Solenoid rather than imported from paper headlines.

## Correct the substrate, then add certificates before adapters

### Immediate correctness fixes establish a trustworthy baseline

These 48 items come from the current-tree audit. They should land before broad solver or learning expansion because later traces, benchmarks, and caches otherwise inherit ambiguous data and accounting ([code audit](../research_notes/Solenoid%20math%20harness%20upgrades/code_audit.md)).

| ID | Pri | Basis | Concrete change | Depends |
|---|---|---|---|---|
| C01 | P0 | M | Replace ad hoc SQLite alteration with `user_version`-ordered, `BEGIN IMMEDIATE` migrations that recheck columns after acquiring the lock. | — |
| C02 | P0 | M | Add atomic interruption, cancellation, and reservation recovery with terminal run states and conservative accounting. | C01 |
| C03 | P0 | M | Validate settlement status, detail shape, and nonnegative bounded integer milliseconds; roll back invalid telemetry. | C01 |
| C04 | P0 | M | Enforce scope on reserve, settle, finish, and every attempt-to-run join, not only snapshots. | C01 |
| C05 | P0 | M | Use strict canonical JSON or typed encoding; reject non-string keys, tuples, sets, custom objects, and floats before hashing or insertion. | — |
| C06 | P0 | C | Make SQLite busy waits deadline-aware and surface a structured storage diagnostic instead of exceeding root deadlines. | C01 |
| C07 | P1 | R | Enforce object-size/storage quotas and garbage-collect unreferenced failed candidates without deleting retained evidence. | C05 |
| C08 | P0 | M | Open stats, trace, and report stores read-only; missing paths must not create or migrate databases. | C01 |
| C09 | P0 | M | Separate malformed-task command errors from valid-but-unresolved search with explicit subprocess exit codes. | U01 |
| C10 | P0 | M | Share one time-limit validator across solve, check, replay, and library entry points. | U01 |
| C11 | P0 | M | Define a versioned replay envelope, distinguishing required mathematical fields from optional execution provenance. | U01 |
| C12 | P0 | M | Validate the full status/verdict matrix; reject `unknown + pass` and every impossible combination. | U01 |
| C13 | P0 | M | Require current report status and gate defaults behind an explicit legacy schema converter. | C12 |
| C14 | P0 | C | Include challenge and expected-value digests in benchmark rows and require both to match in paired comparisons. | C05, E03 |
| C15 | P0 | C | Recompute and reconcile top-level and family aggregates, or omit untrusted aggregates from comparison inputs. | C12–C14 |
| C16 | P0 | C | Report checked and interpreted yields separately; never let a grade substitution improve a checked headline. | C12, C13 |
| C17 | P1 | C | Expose local-only, invalid, timeout, unknown, and budget-exhausted counts rather than one opaque unresolved bucket. | C12 |
| C18 | P0 | M | Correct fallback affordability to subtract the probe’s full `cost+1` reservation before preserving a complete route. | — |
| C19 | P0 | C | Move deadline, run ID, memo, issues, and stats into per-run context so one Engine can safely overlap solves. | C04 |
| C20 | P1 | C | Refresh or increment global statistics after each settlement so later sibling routes see current root-local history. | C19 |
| C21 | P1 | M | Derive expression degree from parsed structure rather than the largest literal exponent suffix. | C29 |
| C22 | P1 | C | Route LP basis reuse through contextual scoring and a failure circuit breaker instead of forcing it first. | C20 |
| C23 | P0 | C | Rename interpreted “success” to completion and exclude semantic label agreement from proof-route rewards. | C12, C13 |
| C24 | P0 | M | Quarantine or evict a cache artifact immediately when verification fails; do not repeatedly charge low-budget retries. | C05 |
| C25 | P1 | C | Replace global source/Python cache invalidation with per-kind proposer, checker, schema, and environment versions. | C05, U17 |
| C26 | P0 | M | Handle numerator/denominator degree products correctly in nonnegativity, or make a combined limit explicit without rejecting valid documented inputs. | C28, C30 |
| C27 | P0 | M | Enforce numerator and denominator bit limits after parsing both integer and decimal-string rationals. | C05 |
| C28 | P0 | C | Bound point size, exponentiation work, term count, and coefficient bits on every polynomial substitution iteration. | C27 |
| C29 | P0 | M | Normalize polynomial syntax and recursion failures to the documented validation exception. | — |
| C30 | P0 | C | Add coefficient-bit and operation budgets to polynomial division, gcd, and Sturm construction; return structured arithmetic limits. | C27, C28 |
| C31 | P0 | C | Preflight exponentiation size before computing powers, then enforce the actual result bound. | C27 |
| C32 | P0 | C | Add fraction-free elimination or per-pivot bit/operation budgets to exact Gaussian elimination. | C27 |
| C33 | P0 | C | Track simplex tableau numerator/denominator growth and abort with an arithmetic-limit diagnostic. | C27 |
| C34 | P1 | C | Validate every generated calculus coefficient and total output size during differentiation, integration, and summation. | C27 |
| C35 | P0 | M | Canonicalize derivative and sum certificate values after rational parsing so equivalent spellings produce one result. | C25 |
| C36 | P0 | M | Require zero constant only for unique sum representations; permit primitive constants in definite integrals. | C35 |
| C37 | P1 | C | Expose simplex `pivot_limit` and `pivots_used`, with a precise limit diagnostic and no cached partial result. | C33 |
| C38 | P1 | C | Replace index-biased product-search truncation with diverse, active-constraint-aware, budgeted candidate coverage. | C28 |
| C39 | P0 | C | Enforce clique proof node, depth, and serialized-size limits in the checker, preferably with iterative traversal. | C05 |
| C40 | P0 | C | Enforce a total wall deadline around every model socket phase or in a killable worker. | C19 |
| C41 | P0 | C | Run MLX in a process group with streamed bounded stdout/stderr, resource limits, and group termination. | C40 |
| C42 | P0 | C | Add an explicit Comparator timeout and streamed/capped combined output. | C40 |
| C43 | P0 | C | Derive worker CPU limits from the documented remaining budget or publish the independent 30-second cap. | C40 |
| C44 | P0 | C | Add macOS memory enforcement or external job limits; document and fail closed when strict isolation is unavailable. | C41 |
| C45 | P1 | C | Whitelist usage fields and require bounded, nonnegative, non-Boolean integers. | C03 |
| C46 | P1 | C | Return an empty MLX batch without invoking the backend. | C41 |
| C47 | P1 | C | Charge cached-experiment prefix setup only when a real batch occurs and expose setup tokens separately. | C45 |
| C48 | P1 | C | Apply the same zero-call and shared-prefix accounting correction to confirmation experiments. | C47 |

### Eighty-six solver slices turn answers into reusable evidence

The solver backlog below preserves one rule: **a witness proves existence; completeness requires a coverage object**. “All solutions,” “optimal,” “inconsistent,” “irreducible,” and “global” therefore carry root counts, duals, elimination cofactors, branch trees, cell partitions, or exhaustive replay. External solvers propose bounded artifacts; Solenoid replays the mathematics against the frozen task. The ordering follows certificate reuse, not library popularity ([exact-solver research](../research_notes/Solenoid%20math%20harness%20upgrades/exact_solvers.md)).

| ID | Pri | Concrete solver/certificate addition | Depends |
|---|---|---|---|
| V01 | P0 | Domain-aware univariate rational equations with original definedness, Sturm isolation, multiplicities, endpoint rules, and identically-zero handling. | C26–C30, V79 |
| V02 | P0 | Rational-function inequalities using sorted sign cells, exact samples, root/pole inventories, endpoint bits, and global counts. | V01, V79 |
| V03 | P0 | Squarefree factorization with exact product, multiplicity, pairwise-gcd, and squarefree-factor checks. | C30 |
| V04 | P0 | Polynomial gcdex/lcm with Bézout cofactors, divisibility, monic normalization, and zero-pair conventions. | C30 |
| V05 | P0 | Complete rational roots via bounded divisor candidates, exact evaluation, deflation, and content/zero-root handling. | V03, V04 |
| V06 | P1 | Partial fractions checked by clearing the original denominator and replaying one exact identity with domain retained. | V03, V05 |
| V07 | P1 | Polynomial factorization with product evidence and separately replayed irreducibility; otherwise label only “a factorization.” | V03, V05 |
| V08 | P1 | Resultants and discriminants through replayed Sylvester/Bareiss elimination with degree and sign conventions. | V17, V19 |
| V09 | P2 | Certified complex roots as disjoint rational rectangles with multiplicities and a degree-total count. | V79, V80 |
| V10 | P0 | Complex polynomial-system inconsistency through an exact Nullstellensatz identity `1=Σqᵢfᵢ`. | C28, V08 |
| V11 | P0 | Positive ideal membership through exact cofactors `g=Σqᵢfᵢ`; never infer nonmembership from an arbitrary remainder. | V10 |
| V12 | P1 | Negative ideal membership with a two-way certified Gröbner basis, S-polynomial reductions, and nonzero normal form. | V11 |
| V13 | P1 | All rational solutions of zero-dimensional systems using certified coordinate eliminants and a filtered finite candidate grid. | V05, V11 |
| V14 | P2 | All real algebraic solutions using validated triangular bases, Sturm branches, algebraic arithmetic, and dimension/count evidence. | V13, V80 |
| V15 | P2 | Parametric polynomial solving with an exhaustive, mutually exclusive case tree and branch-local ideal certificates. | V14 |
| V16 | P2 | Quantifier-free real unsat through exact CAD coverage or a defined Stengle/SOS identity, never a bare SMT status. | V02, V79, V80 |
| V17 | P0 | Rectangular rational matrix solve with reversible row transform, RREF, inconsistency row, particular solution, and nullspace. | C32 |
| V18 | P0 | Rank, nullspace, and column space with nonzero-minor lower bound and certified elimination upper bound. | V17 |
| V19 | P0 | Exact determinant via Bareiss pivots, swaps, exact divisions, and diagonal product. | C32 |
| V20 | P0 | Inverse/adjugate via two-sided identities, with a nonzero null vector for singular non-invertibility. | V17, V19 |
| V21 | P1 | Characteristic and minimal polynomials with recurrence replay, Cayley–Hamilton, divisibility, and proper-factor non-annihilation. | V07, V19 |
| V22 | P1 | Algebraic eigenvalues/eigenvectors with defining polynomials, isolation, exact `Av=λv`, and complete charpoly coverage. | V18, V21, V80 |
| V23 | P2 | Jordan form with `AP=PJ`, nonsingular `P`, block structure, and oriented generalized-eigenvector chains. | V22 |
| V24 | P1 | Hermite normal form and lattice membership with unimodular transforms and explicit pivot conventions. | C32 |
| V25 | P1 | Smith normal form with two unimodular transforms, diagonal divisibility, and exact product replay. | V24 |
| V26 | P0 | General exact LP normalization for equalities, two-sided rows, bounds, free variables, and min/max with primal/dual/Farkas/ray evidence. | C33, C37 |
| V27 | P1 | Mixed strict/weak linear feasibility using an exact margin LP and a strict-aware dual contradiction. | V26 |
| V28 | P1 | Bounded rational MILP with an exact incumbent and complete branch-and-bound tree; never accept `mip_gap`. | V26 |
| V29 | P1 | Convex QP through exact KKT reconstruction, complementarity, and a singular-aware exact PSD certificate. | V18, V26 |
| V30 | P2 | Small exact SDP with rational/algebraic primal-dual points, exact PSD evidence, zero gap, and valid infeasibility rays. | V29, V80 |
| V31 | P1 | Global univariate polynomial optimization with complete critical-point isolation, endpoints, asymptotics, and attainment status. | V01, V80 |
| V32 | P1 | Multivariate polynomial box bounds using a gap-free Bernstein subdivision tree plus an exactly evaluated incumbent. | V79 |
| V33 | P2 | Nonlinear optimization that labels local KKT results as local and requires global coverage before claiming a global optimum. | V32, V82 |
| V34 | P1 | Exact ordinary/bounded least squares through normal equations or QP KKT, including rank-deficient nonuniqueness. | V17, V29 |
| V35 | P0 | Safe-AST derivatives with canonical rule replay and explicit poles, kinks, piecewise boundaries, and branch conditions. | C34, C36 |
| V36 | P1 | Rational antiderivatives via Hermite proposals, derivative-and-domain certificates, algebraic logs, and pole-free intervals. | V06, V35, V80 |
| V37 | P2 | Elementary antiderivative proposals checked by differentiation; failure remains unknown rather than “non-elementary.” | V36 |
| V38 | P1 | Definite integrals with primitive verification, complete singularity inventory, path-domain proof, and oriented endpoints. | V01, V36 |
| V39 | P2 | Improper integrals split at every singularity with one-sided limits and rigorous convergence/divergence comparisons. | V38, V40 |
| V40 | P1 | Rational/elementary limits with direction, dominant-term or rigorous remainder evidence, and oscillation handling. | V01, V35 |
| V41 | P1 | Taylor/Laurent expansions with coefficient replay and interval-wide derivative/remainder bounds for approximation claims. | V35, V79 |
| V42 | P1 | Finite hypergeometric sums with telescoping identity, denominator-nonzero range proof, and exact endpoints. | V04, V06 |
| V43 | P1 | Linear recurrences checked against recurrence and initials, with independent-solution/Casoratian evidence for general solutions. | V07, V17 |
| V44 | P2 | Constant-coefficient ODEs checked by substitution and initials, with Wronskian and algebraic-root evidence for completeness. | V22, V43 |
| V45 | P1 | Bounded counting DP with replayed base cases, recurrence table, final digest, and explicit ordered/repetition conventions. | C27 |
| V46 | P1 | Shortest paths with path witness and exact distance labels; route negative weights away from Dijkstra and certify negative cycles. | C27 |
| V47 | P1 | Max flow/min cut with conservation, capacities, and equal flow/cut values or saturated-cut evidence. | V17 |
| V48 | P1 | Maximum matching with matching validity plus Kőnig cover or Tutte–Berge optimum evidence, not mere maximality. | V50 |
| V49 | P1 | Exact coloring/chromatic number with coloring upper bound, clique lower bound, and complete gap-closing search. | V50 |
| V50 | P0 | Independent set, vertex cover, and clique cover through checked complement reductions reusing clique certificates. | C39 |
| V51 | P2 | Hamiltonian existence by explicit sequence and nonexistence/count only by complete subset DP or branch coverage. | V45 |
| V52 | P2 | Planarity by verified half-edge embedding/Euler count or explicit Kuratowski subdivision. | V46 |
| V53 | P1 | Minimum spanning forest with acyclicity/coverage and exact cycle or cut optimality evidence. | V46 |
| V54 | P2 | Graph isomorphism by explicit bijection; non-isomorphism only by complete canonization/search or finite formal proof. | C05 |
| V55 | P0 | Complete signed integer factorization with product replay and a primality certificate for every factor. | V56 |
| V56 | P0 | Pocklington/Pratt primality with recursive factor tree and modular conditions; composites get explicit divisors. | C27, C31 |
| V57 | P2 | Independent ECPP chain replay for large primes, including exceptional projective-coordinate cases. | V56 |
| V58 | P0 | Modular inverse/generalized CRT with Bézout, gcd consistency, all congruences, and uniqueness modulo lcm. | C27 |
| V59 | P1 | Modular square roots with root replay and prime, small-composite, or certified-lifting completeness. | V56 |
| V60 | P1 | Discrete logs with existence replay, verified element order, and subgroup/complete-search evidence for nonexistence. | V55, V56 |
| V61 | P1 | All integer solutions of `Ax=b` using Smith transforms, divisibility, particular solution, and integer kernel. | V25 |
| V62 | P2 | Pell equations with exact periodic continued fractions, fundamental convergent, generation, and minimality transcript. | V64 |
| V63 | P0 | Euler phi, sigma, Möbius, and divisor lists from verified prime powers with formula and closure/count replay. | V55 |
| V64 | P1 | Continued fractions and best approximations with convergent determinants and bounded semiconvergent comparison. | C27 |
| V65 | P0 | Finite probability spaces with nonnegative normalized weights and exact event enumeration. | C27 |
| V66 | P0 | Conditional probability/Bayes with positive conditioning mass and exact intersection/condition sums. | V65 |
| V67 | P0 | Finite expectation, variance, covariance, and moments by full weighted sums with explicit dependence. | V65 |
| V68 | P1 | Finite Markov stationary/absorbing distributions with stochastic equations and irreducibility/absorption evidence for uniqueness. | V17 |
| V69 | P1 | Common discrete distributions with support/parameter checks and exact finite sums or rigorous infinite geometric tails. | V45, V65 |
| V70 | P2 | Small Bayesian-network queries with normalized CPTs and replayed variable elimination and normalizer. | V66, V68 |
| V71 | P2 | Piecewise-polynomial densities with nonnegativity, partition coverage, total mass, and exact event/moment integrals. | V38, V65 |
| V72 | P1 | Exact rational geometric predicates for incidence, orientation, betweenness, and distance comparisons with degeneracy outcomes. | C27 |
| V73 | P1 | Line/circle intersections and tangency with original-equation substitution and complete real-root counts. | V01, V72 |
| V74 | P1 | Simple polygon area, centroid, perimeter, and polynomial integrals with simplicity and signed simplex decomposition. | V72 |
| V75 | P1 | Convex hulls with ordered turns and every input point certified inside/on every hull edge. | V72 |
| V76 | P1 | Point-in-polygon with boundary-first exact edge tests and a non-vertex rational ray. | V72 |
| V77 | P2 | Polynomial geometry theorems with ideal cofactors and explicit nondegeneracy side conditions. | V11, V12 |
| V78 | P2 | Exact packing feasibility with algebraic coordinates and squared-distance checks; infeasibility needs real-algebra coverage. | V16, V80 |
| V79 | P0 | Outward rational interval arithmetic with monotonicity cases and three-valued comparisons; division by a zero-straddling interval is unknown. | C27, C31 |
| V80 | P0 | Real algebraic numbers as defining polynomial plus open isolating interval, with resultant arithmetic and Sturm sign/zero replay. | V01, V08, V79 |
| V81 | P1 | Complete analytic root finding with full cell partition, unresolved flags, and simple-root certificates; endpoint/even roots remain unresolved. | V79, V82 |
| V82 | P1 | Interval Newton/Krawczyk existence, uniqueness, and refinement with derivative and contraction conditions replayed. | V79 |
| V83 | P1 | Rigorous quadrature enclosures with every subinterval, ball evaluation, quadrature degree, and analytic error bound retained. | V79, V82 |
| V84 | P2 | Global non-polynomial extrema through complete box coverage, rigorous pruning ranges, feasible incumbent, and final gap. | V32, V83 |
| V85 | P2 | Verified approximate linear solves using interval residual contraction or exact rational correction. | V17, V79 |
| V86 | P2 | Taylor-model range enclosures with outward coefficients and a rigorous whole-box remainder. | V79, V83 |

Every new kind needs a frozen schema, positive and negative examples, deletion/mutation of each coverage component, fresh-process replay, and an explicit “complete,” “incomplete but sound,” or “enclosure only” label. Build V79/V80 early because algebraic numbers and intervals become output types for algebra, eigenvalues, calculus, optimization, and geometry. Defer large CAD, ECPP, SDP, and general real-algebra claims when certificate size or independent replay exceeds the available assurance budget; unknown is preferable to a trusted solver status.

## Learning and systems optimizations must earn promotion

### Sixty-two adaptive upgrades learn whole routes, not lucky leaves

The current router’s per-attempt `checked/interpreted` rate divided by `cost+1` cannot identify whether an action helped the root. The replacement target is root acceptance at the requested grade before deadline, with all-in remaining cost and a named continuation policy. Begin with hierarchical route tables and deterministic best-first controls; add bandits only after randomized development logs support off-policy evaluation. Verification configuration, challenge text, allowed axioms, evidence thresholds, cache admission, and final replay never enter the learned action space ([adaptive research](../research_notes/Solenoid%20math%20harness%20upgrades/adaptive_search.md); [LinUCB](https://arxiv.org/html/1003.0146); [counterfactual risk minimization](https://jmlr.org/papers/v16/swaminathan15a.html)).

| ID | Pri | Concrete adaptive/search/memory change | Depends |
|---|---|---|---|
| A01 | P0 | Add one root-outcome row per executed route at finalization, linked to verdict, requested grade, deadline, cost, and elapsed time. | C03, C19 |
| A02 | P0 | Give routes persistent IDs and canonical signatures covering action templates, roles, decomposition, retrieval, and continuation. | A01 |
| A03 | P0 | Replace attempt-rate scoring with hierarchical root-outcome estimates from global to family to failure-state context. | A01, A02 |
| A04 | P0 | Log the frozen continuation policy for every candidate-action evaluation and never mix unstated continuations. | A02 |
| A05 | P0 | Charge routes end to end, including abandoned siblings, retrieval, checker work, final replay, and missing usage at reservation. | A01 |
| A06 | P0 | Log selected-action propensity, full eligible set, scores, exploration flag, policy hash, and random draw. | A02 |
| A07 | P0 | Add diagnostic class, first failing span, repeated errors, goal delta, remaining budget, and candidate-similarity features. | A01, C21 |
| A08 | P0 | Maintain separate checked, local-only, and interpreted learning targets; only requested independent evidence sets root `Y=1`. | C23, A01 |
| A09 | P1 | Start with hierarchical Beta/Bernoulli root success and empirical/log-normal route-cost models with conservative sparse-cell priors. | A03, A05 |
| A10 | P1 | Benchmark disjoint/hybrid LinUCB on root reward only if it beats the hierarchical table at equal exploration and budget. | A06, A09 |
| A11 | P1 | Add clipped IPS and doubly robust whole-route evaluation with predeclared clipping and effective-sample-size thresholds. | A06, A09 |
| A12 | P1 | Model repeated attempts as a discrete hazard conditioned on changed diagnostics, censoring timeouts rather than calling them false. | A07 |
| A13 | P1 | Make repair, same-model restart, new decomposition, and representation switch explicit competing post-failure actions. | A07, A12 |
| A14 | P1 | Use a typed escalation ladder from local automation to volume-model leaf to strong-model reduction/diagnosis to full attempt. | A05, A09 |
| A15 | P1 | Diagnose route-segment necessity with leave-one-out deterministic evidence replay, without claiming online causality. | A01, A02 |
| A16 | P0 | Freeze feature schemas and router sweeps per evaluation; retain a deterministic champion until a fresh family holdout supports promotion. | A02, E04 |
| A17 | P2 | Pin active runs to policy snapshots and activate candidate learning only after atomic training, replay, and shadow evaluation. | A16, A40 |
| A18 | P2 | Measure distinct validated reduction schemas and independent failure modes, not cosmetic or embedding-only novelty. | A02 |
| A19 | P0 | Canonicalize typed goal keys with alpha-renaming, binders, universes, hypotheses, domains, definitions, and notation-independent expressions. | C05, C25 |
| A20 | P0 | Admit only independently accepted evidence at the requested trust level; fast-lane output goes to quarantine/dev indexes. | A19, S02 |
| A21 | P0 | Name vector/text results `candidate_lemma_ids` and force typed instantiation before any evidence use. | A19 |
| A22 | P0 | Add bounded typed matching/unification with stored substitution and algorithm version; abstain outside the supported fragment. | A21 |
| A23 | P0 | Turn every instantiated premise, typeclass, nonzero, positivity, domain, and nondegeneracy condition into a fresh AND obligation. | A22, A45 |
| A24 | P1 | Abstract recurring solved leaves into typed candidate schemas while recording source instances and added/removed hypotheses. | A19 |
| A25 | P1 | Prove each generalized lemma in isolation under exactly its exported assumptions, then strict-replay the frozen statement. | A24, S13 |
| A26 | P1 | Run bounded counterexample search on generalized statements and dropped assumptions; no witness leaves truth unknown. | A24, V65 |
| A27 | P0 | Maintain a reverse dependency DAG from definitions, assumptions, lemmas, checker policy, and environment to evidence. | A19, A20 |
| A28 | P1 | Promote mined lemmas by unique downstream avoided cost minus mining, checking, retrieval, and maintenance on fresh tasks. | A25, A05 |
| A29 | P1 | Deduplicate canonical statements and compare subsumption by actual instantiation cost and premise burden; retain robust alternatives. | A19, A28 |
| A30 | P1 | Keep route templates, prompts, preconditions, and outcomes in a strategy library that cannot satisfy mathematical goals. | A03 |
| A31 | P0 | Type the route graveyard as refuted reduction, checked counterexample, invalid candidate, repeated error, unsupported, timeout, budget, or stale environment. | A19 |
| A32 | P1 | Give graveyard entries scope, expiry, and resurrection rules; new models may retry timeouts but not kernel-checked false statements. | A31 |
| A33 | P1 | Use graveyard hints as conservative penalties, hard-pruning only checked false claims or invalid reductions; audit false pruning. | A32 |
| A34 | P0 | Namespace policies, evidence, strategies, prompt caches, and graveyards by tenant, project, and split; deny held-out development reads. | C04, E04 |
| A35 | P0 | Enforce development-only, unsealed, explicitly budgeted exploration inside the dispatcher rather than only the CLI. | A34 |
| A36 | P0 | Freeze a deterministic safe champion and require separate paired accuracy and cost guardrails for every candidate. | A16, E06 |
| A37 | P0 | Filter exploration to supported fragment/evidence actions and atomically reserve worst-case action plus mandatory final verification. | A35, C18 |
| A38 | P1 | Start with seeded top-k softmax or epsilon-greedy over safe eligible actions; tune only on development. | A06, A37 |
| A39 | P0 | Enforce propensity floors, cap importance weights, report ESS/support, and return insufficient-support instead of spectacular estimates. | A06, A11 |
| A40 | P0 | Run candidate policies in shadow mode first; shadow choices cannot mutate cache, learning, or evidence. | A35, A36 |
| A41 | P0 | Record policy/model/tool versions, seed, eligible set, scores, prompt bytes, and environment for exact decision replay. | A06, U17 |
| A42 | P0 | Make verifier configuration, challenge text, axioms, evidence threshold, cache admission, and final replay non-explorable trusted controls. | A35, S02 |
| A43 | P1 | Budget exploration separately per family and reserve capacity for hard/novel tasks so easy wins cannot consume the allocation. | A35 |
| A44 | P1 | Detect model, toolchain, environment, and price regime changes; reset or discount affected routing statistics without invalidating replayable proof. | A41 |
| A45 | P0 | Replace recursive-only control with explicit OR goal and AND reduction nodes; reject cycles and invalid combining rules. | A19 |
| A46 | P0 | Validate each decomposition before buying children, using bounded placeholder assembly only as an internal sufficiency check. | A45, S12 |
| A47 | P0 | Implement min-at-OR/sum-at-AND cost-to-go backups with realized edge costs and sunk cost kept separate. | A45 |
| A48 | P0 | Intern identical local-context obligations and assign in-flight cost to one owner while other branches await verified evidence. | A19, A45 |
| A49 | P0 | Score partial routes by expected root completion within remaining budget, including the hardest dependency and final assembly. | A03, A47 |
| A50 | P0 | Generalize fallback preservation into join-aware `C_need` lookahead including required children, shared work, and final replay. | C18, A47 |
| A51 | P0 | Reserve mandatory AND siblings atomically or maintain a conservative aggregate reserve while executing sequentially. | A50, C02 |
| A52 | P1 | Estimate joint child completion from whole-route outcomes or bounded rollouts; never multiply correlated child probabilities by default. | A09, A48 |
| A53 | P1 | Expand the incumbent best-solution frontier with deterministic AO*/best-first as a control against more complex search. | A47, A49 |
| A54 | P1 | Redraw an interior OR alternative only when predicted improvement clears a margin and remaining budget; retain old alternatives. | A53 |
| A55 | P0 | Detect repeated `(goal, diagnostic, candidate, route state)` cycles and force a different action class. | A07, A45 |
| A56 | P0 | Repair the smallest failing span/subgoal using syntax repair, local automation, retrieval, then model repair while preserving valid siblings. | A46, A55 |
| A57 | P0 | Keep incumbent and challenger proofs immutable; roll back any repair whose independent verdict is weaker. | A56, A27 |
| A58 | P1 | Add counterexample-guided search that minimizes checked witnesses, retires exact false routes, and constrains the next candidate. | A26, A31 |
| A59 | P0 | Generate a compact per-problem notebook from graph state: best route, accepted facts, open goals, first failure, tried diagnostics, next action. | A45, A57 |
| A60 | P0 | Structure stable model/tool/evidence/environment prefixes with append-only goal suffixes and log actual hits, billed savings, and cancellation waste. | A41 |
| A61 | P1 | Key warm Lean/search environments by tenant, split, image, toolchain, imports, local declarations, settings, and adapter version. | A34, S13 |
| A62 | P0 | Build a zero-paid-inference fake-agent tournament with known cost distributions and independent ablations of graph, repair, reuse, and escalation. | A45–A51, E05 |

### Twenty-two evaluation controls make gains falsifiable

The evaluation system must be capable of saying “inconclusive.” Public benchmark results and published agent gains are useful external references, not Solenoid measurements; differing models, budgets, benchmark versions, and verification standards prevent direct attribution. PutnamBench cost curves, harder formal families, semantic mutations, and fresh project tasks belong in a tiered suite, while saturated answer sets serve mainly as regression checks ([benchmark research](../research_notes/Math%20harness%20architecture/benchmarks_and_harness_engineering.md)).

| ID | Pri | Concrete evaluation change | Depends |
|---|---|---|---|
| E01 | P0 | Preregister and hash the protocol: primary endpoint, workload, evidence, baseline, budgets, exclusions, seeds, cache, stopping, and 100× denominator. | U01 |
| E02 | P0 | Implement all-in yield plus absolute accuracy, wrong accepted, coverage, unknown, time, and actual evidence grade; zero correct roots makes cost/success undefined. | C16, C17 |
| E03 | P0 | Freeze task manifests with original bytes, expected outcome, family, parent/generator, rights/source, split, environment, and digest; hide labels from workers. | C05, S02 |
| E04 | P0 | Split by parent theorem, template, author, project, and semantic-mutation cluster with disjoint development, validation, and sealed stores. | A34 |
| E05 | P0 | Maintain a strong simple repair-loop baseline with identical tools, model, limits, final checker, and evidence; add deterministic-only and no-cache controls. | E01 |
| E06 | P0 | Run randomized paired order with matched seeds/resources and independent stores; crashes and missing rows remain assigned. | E03, E05 |
| E07 | P0 | Add exact paired binary analysis using discordant pairs, effect sizes, and intervals rather than p-values alone. | E06 |
| E08 | P0 | Implement paired cluster bootstrap over independent families/projects/templates, carrying both arms and all variants/seeds together. | E06 |
| E09 | P0 | Predeclare one primary and few secondary endpoints, control multiplicity, label post-hoc analyses, and retain family regressions. | E01 |
| E10 | P0 | Estimate sample size from pilot discordance and family variance; underpowered parity is inconclusive. | E07, E08 |
| E11 | P0 | Report C0 cold, C1 learned-policy, C2 warm-runtime, C3 generalized-library, and C4 exact-repeat tracks separately; C4 never counts as fresh capability. | E03, A34 |
| E12 | P0 | Add per-family adversarial certificates for changed challenge, missing premise, wrong domain/binder, false dual, cycles, stale environment, forbidden axiom, truncation, and checker crash. | S10 |
| E13 | P0 | Add stronger/weaker/incomparable translation pairs, quantifier swaps, negation, lost exclusions, reversed events, wrong units, and changed answer shape. | L01, L11 |
| E14 | P0 | Add metamorphic renaming, permutation, scaling, duplicate-constraint, unit-scaling, sign, and domain relations; compare evidence as well as values. | E03 |
| E15 | P0 | Maintain a persistent minimal regression corpus for every bug, attack, crash, timeout, and oracle disagreement. | C12 |
| E16 | P0 | Inject faults around reserve, dispatch, settle, cache, and finalize, including disk full, SQLite locks, truncation, delay, and interrupted writes. | C02, C06 |
| E17 | P0 | Test giant integers, deep expressions, pathological graphs/LPs, huge certificates, output floods, and tiny-task floods under documented resource bounds. | C27–C44 |
| E18 | P1 | Require fresh-process and clean-environment release replay with independent oracles for high-risk families; quarantine disagreement. | S13 |
| E19 | P1 | Record dataset version/date, public solutions, near duplicates, exposure uncertainty, and fresh author-written families without claiming dedup proves non-exposure. | E03 |
| E20 | P1 | Add full-corpus and long-soak lanes with p50/p95/p99/max latency and cost, tail share, throughput, memory, and error mix. | P01, P14 |
| E21 | P0 | Gate 100× language on the preregistered paired lower bound exceeding 100 with absolute counts, fixed evidence, cold/warm status, and exclusions shown. | E02, E08, E12 |
| E22 | P0 | Require strict sandboxed replay for formal claims and independent intent review for natural language; missing infrastructure blocks the corresponding claim. | E18, L18 |

### Fifteen performance changes attack measured structural overhead

Worker startup is the only locally reported dominant systems cost; the exact multiplier from pooling, parallelism, or batching remains unmeasured. Profile first, retain a fresh-process security lane, and compare identical mathematical verdicts and all-in resources. Persistent trusted workers are an optimization, not a sandbox boundary ([platform research](../research_notes/Solenoid%20math%20harness%20upgrades/platform_evaluation.md); [SQLite WAL](https://sqlite.org/wal.html)).

| ID | Pri | Concrete performance change | Depends |
|---|---|---|---|
| P01 | P0 | Attribute intake, canonicalization, proposal, verification, IPC, SQLite, model, and idle time with raw distributions on a 1,000-tiny-task harness. | A41 |
| P02 | P0 | Add bounded long-lived trusted workers with strict framed JSON, per-request deadlines/output caps, clean logical state, and forced replacement. | C40–C44, P01 |
| P03 | P0 | Parallelize independent roots with bounded queues and appropriate connections while preserving deterministic report order and global budgets. | C19, P01 |
| P04 | P0 | Single-flight exact goal/action work within a run; share only after verification and exact key match. | A48, P03 |
| P05 | P0 | Cancel queued/running losing siblings after decisive OR/AND evidence, settle actual work, and never treat timeout as refutation. | A51, P02 |
| P06 | P0 | Batch ledger writes per root or small event batch without weakening atomic reserve/settle or crash accounting. | C01, C02 |
| P07 | P0 | Add measured indexes and policy-generation statistics snapshots; inspect query plans and match uncached results. | C20, P06 |
| P08 | P0 | Cache canonical bytes/digests for immutable internal objects with a bounded memory cache while retaining strict external parsing. | C05 |
| P09 | P1 | Add size-aware LRU caches for parsed ASTs and normalized polynomials keyed by grammar version and source bytes. | P08, C29 |
| P10 | P1 | Add bounded hot-artifact lookup plus durable content storage; replay cached evidence before use and keep scopes isolated. | A20, P08 |
| P11 | P1 | Add CPU/RAM/queue/deadline admission control and backpressure, reserving final-verification capacity. | P02, P03 |
| P12 | P1 | Recycle workers by job count or memory high-water mark using safe spawn/forkserver lifecycle; include warmup in cold metrics. | P02 |
| P13 | P1 | Keep optional local model servers alive across items and record actual prefix hits, generated tokens, repairs, and cancellation waste. | A60, P12 |
| P14 | P1 | Add repeated-baseline performance gates for throughput, p95, RSS, SQLite/WAL size, and credits on tiny, large, duplicate, and tail suites. | P01, E20 |
| P15 | P1 | Schedule idle WAL checkpoints with explicit durability and starvation monitoring; never weaken synchronous durability for a benchmark. | P06, P14 |

### Fifteen security controls keep growth outside the trust boundary

The current process separation is not a hostile-code sandbox. Strict claims require a real OS security context, read-only trusted inputs, separate verdict storage, and no ambient credentials or network. Lean’s fast compile lane remains diagnostic; final formal acceptance uses frozen statements, permitted axioms, export, and independent kernels. Lean itself cautions that proof validity does not establish statement intent ([Lean validation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/); [Lean tooling research](../research_notes/Math%20harness%20architecture/lean_tooling_infrastructure.md)).

| ID | Pri | Concrete security/trust change | Depends |
|---|---|---|---|
| S01 | P0 | Run untrusted solver/Lean/discovery adapters in a locked-down Linux container or VM with read-only root, non-root UID, isolated scratch, and bounded resources. | C41–C44 |
| S02 | P0 | Make challenge files, manifests, allowed axioms, checker policy, and verdict storage read-only and separately controlled. | C04, C05 |
| S03 | P0 | Exchange bounded strict data only; never import candidate Python or execute task-supplied GP, shell, Lean, or dynamic module text. | S01 |
| S04 | P0 | Remove network, credentials, real HOME, and ambient filesystem access by default; explicitly grant any exception and record it in provenance. | S01 |
| S05 | P0 | Enforce wall, CPU, RAM, pids, file size, output, and process-group limits across supported strict platforms. | S01 |
| S06 | P0 | Create a fresh security context per untrusted job or tenant; never assume a reused sandbox erases state. | S01, A34 |
| S07 | P0 | Use version-pinned executables, fixed argument templates, canonical JSON, deterministic seeds where possible, and no shell interpolation or `eval`. | S03 |
| S08 | P0 | Transport checked integers/fractions as strings and exclude binary floats; reconstruct numeric candidates exactly or enclose them. | S07, V79 |
| S09 | P0 | Store mathematical certificates separately from library/version/options/status diagnostics; provenance is not evidence. | S07, A20 |
| S10 | P0 | Require mutated witnesses, dropped coverage, wrong domains, strict boundaries, fabricated statuses, and outage fixtures for every adapter. | S09, E15 |
| S11 | P0 | Expose the actual acceptance backend and trust level; do not silently equate small-Python, Arb/FLINT, local Lean, and Comparator evidence. | S09, U02 |
| S12 | P0 | Lint Lean fast-lane submissions for holes, new axioms, native evaluation, unsafe/extern hooks, kernel overrides, metaprogramming, and redefinitions. | S03 |
| S13 | P0 | Run clean Linux `comparator --paranoid` or equivalent external-kernel replay against a frozen challenge with permitted axioms and transitive definitions. | S01, S12 |
| S14 | P0 | Freeze and hide discovery evaluators, red-team them before search, reject constraint violations, and quarantine anomalous candidates from parent selection. | S01, S03 |
| S15 | P1 | Pin immutable source/dependency revisions and hashes; publish lockfile, SBOM/provenance, and reproducible-build instructions with clean offline replay. | U17 |

## Language and interface make interpretation inspectable

### Twenty-five language and research-reasoning upgrades preserve intent

A checked formal or exact statement does not certify the prose from which it came. Intake must retain original bytes, source spans, domains, quantifier order, units, branches, and unresolved ambiguity. English answers remain interpreted unless a separately defined review standard is met. Informal proof review should localize the earliest unsupported transition and validate objections before editing; literature search affects novelty, not correctness. Published informal pipelines motivate these controls but do not make LLM agreement a certificate ([informal-reasoning research](../research_notes/Math%20harness%20architecture/informal_reasoning_harnesses.md)).

| ID | Pri | Concrete language/intent change | Depends |
|---|---|---|---|
| L01 | P0 | Store original UTF-8 bytes/hash, normalized text, typed task, source spans, conventions, and unresolved ambiguities side by side. | C05, U01 |
| L02 | P0 | Represent materially ambiguous readings as separately typed conditional interpretations, or ask a targeted clarification and remain unknown. | L01 |
| L03 | P0 | Add a bounded non-executing LaTeX subset for rationals, arithmetic, fractions, grouping, variables, powers, and comparisons; reject macros and file commands. | L01 |
| L04 | P0 | Represent exact magnitude plus dimensional exponents and unit scale; distinguish counts, rates, totals, temperatures, and percentages. | L01 |
| L05 | P0 | Track entities, noun phrases, containers, inventory events, time order, and requested unit; never merge equal numbers across entities. | L01 |
| L06 | P0 | Provide pre-solve intent review showing original/normalized math, domains, quantifiers, units, assumptions, answer shape, and evidence grade. | L01, U02 |
| L07 | P0 | Parse comparison subject and anchor, preserve signed order, and abstain on false “how many more” presuppositions rather than returning magnitude. | L05 |
| L08 | P0 | Require every inventory event to match the requested noun/unit and subject; mixed apples/oranges cannot contribute to one expression. | L05 |
| L09 | P0 | Role-tag total, group count, and per-group quantity and solve `total=groups×per_group` without overriding a stated requested role. | L05 |
| L10 | P0 | Give requested-noun matching precedence over division keywords so asking for containers does not trigger unrelated arithmetic. | L09 |
| L11 | P0 | Preserve binders, quantifier order, domains, multiplicity, branch choices, boundary behavior, dimensions, and answer shape in the typed schema. | L01 |
| L12 | P1 | Separate diagram-marked facts from visual guesses and retain nondegeneracy/orientation assumptions as explicit obligations. | L11, V72 |
| L13 | P0 | Probe paired interpretations on ordinary and boundary cases, sign flips, quantifier swaps, missing conditions, and harmless renamings; retain distinguishing assignments. | L02, L11 |
| L14 | P1 | Add an optional frozen Pint adapter using exact `Fraction` magnitudes and explicit contexts; registry changes alter environment keys. | L04, U17 |
| L15 | P1 | Differential-test a reviewed `pylatexenc` adapter against the dependency-free parser; unsupported macros abstain identically. | L03 |
| L16 | P1 | Use SymPy as an optional exact-domain parser/oracle and quarantine disagreements; its absence leaves the core lane unchanged. | L03, S07 |
| L17 | P1 | Generate multiple independent autoformalizations and compare typed candidates rather than treating the first compiling statement as faithful. | L11, S12 |
| L18 | P1 | Back-translate candidate statements and use blind, human-calibrated fidelity review with faithful/stronger/weaker/incomparable/unresolved labels. | L17, E13 |
| L19 | P1 | Check hypothesis satisfiability, non-vacuity, and non-trivial conclusion; mutual implication alone cannot establish intended equivalence. | L17, V65 |
| L20 | P1 | Extract informal proofs into claim graphs with exact hypotheses, prior steps, sources, and dependency cones. | A45, L01 |
| L21 | P1 | Ask a fresh critic for the earliest unsupported transition and a distinguishing counterexample; check the objection before repair. | L20, A58 |
| L22 | P1 | Meta-review claimed defects to prevent hallucinated objections from damaging valid unconventional arguments. | L21, A57 |
| L23 | P1 | Use rubric/reference-anchored fresh-context reviews as prioritized informal evidence, retaining the actual review grade and unresolved steps. | L20, E22 |
| L24 | P1 | Verify every research citation’s version, page/theorem, assumptions, conclusion, and mapping to the current use; inaccessible sources remain unresolved. | L01, S04 |
| L25 | P2 | Keep novelty separate from correctness and label rediscovery, application, formalization, new bound, conditional progress, or expert-assessed new theorem. | L24, E19 |

### Twenty UX upgrades make evidence a daily workflow

The interface should expose the same trust semantics as the engine: requested versus actual grade, first unresolved obligation, replay command, cost, and recovery state. Machine JSON remains stable; text, progress, HTML, MCP, and web views are projections rather than alternate verdict paths. Accessibility, privacy, offline behavior, and read-only replay are product requirements, not polish ([platform research](../research_notes/Solenoid%20math%20harness%20upgrades/platform_evaluation.md); [WCAG 2.2](https://www.w3.org/WAI/WCAG22/quickref/)).

| ID | Pri | Concrete UX/platform change | Depends |
|---|---|---|---|
| U01 | P0 | Add versioned API and schema identifiers plus stable error codes to tasks, results, events, benchmarks, traces, and replay bundles. | C05 |
| U02 | P0 | Display checked mathematical statement, interpreted prose, local-only diagnostic, or unknown with requested/actual grade and first unresolved obligation. | U01, C17 |
| U03 | P0 | Add concise TTY text output with answer, assumptions, time, run ID, and replay command; keep stdout JSON clean and progress on stderr. | U02 |
| U04 | P0 | Add `doctor` for Python/SQLite, state writability, DB integrity, optional model/Lean availability, sandbox capability, and achievable evidence grades. | S01, U17 |
| U05 | P0 | Expose cooperative cancellation and resumable runs without reusing unchecked partial output or losing charged work. | C02, C40 |
| U06 | P0 | Emit bounded queued/action/rejection/verified/unknown progress events with IDs and remaining budget, redacting private prompts by default. | A01, U05 |
| U07 | P0 | Use an OS-appropriate user state directory with user-only permissions and safe symlink/path handling; retain `:memory:` for sealed runs. | C04 |
| U08 | P0 | Add history list/show/export/delete, retention, and prompt/proof redaction; document that hashes are not anonymization. | C07, U07 |
| U09 | P0 | Provide read-only verify/replay that works with unwritable storage and cannot populate evidence or learning caches. | C08, A20 |
| U10 | P1 | Implement defaults < user < project < environment < CLI configuration, unknown-key rejection, secret redaction, and hard offline mode. | U07 |
| U11 | P1 | Publish an in-process typed Python API with immutable requests/responses and context-managed lifecycle, without CLI exits or global run state. | C19, U01 |
| U12 | P1 | Add benchmark family filters, deterministic shards, seeds, and run manifests while retaining the full assigned denominator. | E03 |
| U13 | P1 | Add shell completions, `--version`, concise examples, and an offline idempotent `init` that fetches nothing without consent. | U10 |
| U14 | P1 | Write CI-tested task docs for grades, grammar, units, ambiguity, security, privacy, exits, troubleshooting, and negative replay examples. | U03, U09 |
| U15 | P1 | Generate an offline static HTML explorer for source mapping, obligations, certificates, failures, costs, and replay metadata with escaped content and no-JS access. | A45, U02 |
| U16 | P1 | Support keyboard/screen-reader labels, `NO_COLOR`, non-color statuses, bounded tables, and source-span error suggestions. | U03, U15 |
| U17 | P1 | Record privacy-safe source/package/Python/OS/SQLite/solver/Lean/locale/limits/seeds/lockfile fingerprints in every report. | S15 |
| U18 | P2 | Add dry-run compaction, orphan discovery, integrity checks, and storage statistics without deleting evidence referenced by retained runs. | C07, P15 |
| U19 | P1 | Expose read-only MCP schema/run tools first, then consented solve/check with typed scopes, cancellation, progress, and no ambient privileges. | U11, S04 |
| U20 | P1 | If the static explorer is insufficient, add a local web UI with accessible MathML/source alternatives, no remote assets, and visually distinct evidence grades. | U15, U16 |

## Dependency-aware delivery converts the backlog into measurable gains

The implementation order is a sequence of assurance gates, not a feature checklist. **Do not begin learned routing before route outcomes and propensities are trustworthy; do not begin broad solver adapters before arithmetic bounds and certificate schemas exist; do not pool hostile workers as though warm state were a security boundary.** Each phase retains the simple repair-loop control and promotes an optimization only when paired fresh-family evidence supports it.

| Phase | Deliverables in dependency order | Exit gate and next permitted work |
|---|---|---|
| 0 · Frozen semantics | C05, U01, C01–C04, C08–C17, S02 | Golden schemas and malicious store/report fixtures pass; concurrent migration and cross-scope mutations fail closed. Only then trust new traces. |
| 1 · Route solvability | C18–C25, C40–C48, U05/U09 | Failed probes cannot strand a complete route, overlapping solves remain isolated, corrupt cache entries recover, interrupted runs reconcile, and replay is read-only. |
| 2 · Bounded exact core | C26–C39, E15–E17 | Every reproduced math defect has a regression; hostile arithmetic/proof inputs terminate with structured limits; no resource failure becomes false or checked. |
| 3 · Intent and benchmark integrity | L01–L13, E01–E14, E21/E22 | Original and interpreted forms are inspectable, paired arms use identical tasks/tools/budgets, and no unregistered run can be called confirmatory. |
| 4 · Root telemetry and simulator | A01–A08, A19/A20, A31/A34–A44, A62 | Probe-then-fallback routes receive correct root credit, interpreted work cannot train checked success, seeded exploration replays, and the fake-agent optimum is recovered. |
| 5 · First solver vertical slice | V79, V01–V05, V80, then V17–V20 and V26/V27 | Domain/strictness/completeness mutations reject; rectangular/singular/inconsistent matrices and general LP forms replay exactly; fresh-process negative controls pass. |
| 6 · Checked graph and reuse | A45–A59, A21–A30, P04/P05 | Invalid decompositions are rejected before leaf spend, shared goals launch once, cycles break, local repairs preserve valid siblings, and generalized lemmas discharge every premise. |
| 7 · Measured systems optimization | P01–P03, P06–P08, then P09–P15 | Identical verdicts and accounting hold under parallelism/pooling; cold and warm scoreboards show actual all-in savings rather than assumed token discounts. |
| 8 · Controlled adaptation | A09–A18, A38/A39, A52–A54 | Shadow and randomized development logs have support; hierarchical tables are the champion until LinUCB or escalation wins on fresh paired families. |
| 9 · Broader mathematics | V06–V78 and V81–V86 in certificate-dependency order, L14–L25 | Each slice meets the cross-slice release rule; informal, discovery, and research outcomes retain their distinct correctness, intent, and novelty states. |
| 10 · Daily-use product surface | U02–U20, S01–S15 completed for strict lanes | Read-only bundles replay in clean environments, cancellation/recovery work, accessibility/privacy checks pass, and unavailable strict capabilities block claims. |

### The first 25 code changes each have an acceptance test

These are PR-sized starting points. They intentionally front-load defects and observability rather than new model calls. “Pass” means the existing 47-test suite and differential commands remain green in addition to the new test; strict Lean and hostile-sandbox tests remain explicit release lanes rather than silent skips ([code audit](../research_notes/Solenoid%20math%20harness%20upgrades/code_audit.md)).

| # | Code change and IDs | Acceptance tests |
|---:|---|---|
| 1 | **Strict canonical data and versioned envelopes** — C05, U01 | `{1:"x"}`, tuples, sets, custom objects, and every float fail before insertion; equal valid JSON has one digest; missing/unknown schema versions fail closed; supported golden fixtures replay unchanged. |
| 2 | **Transactional concurrent migrations** — C01 | Eight threads and eight processes repeatedly open one legacy DB without duplicate-column errors; exactly one `context` column results; interruption at each migration rolls back or resumes safely. |
| 3 | **Scope-complete run mutation** — C04 | Cross-scope reserve, settle, and finish all fail without changing the owning run; attempt settlement joins a same-scope run; denial events contain no private artifact body. |
| 4 | **Validated settlement telemetry** — C03, C45 | Negative, Boolean, float, oversized milliseconds, unknown statuses, and negative/arbitrary usage counters roll back or are omitted by contract; valid boundary values settle once. |
| 5 | **Crash recovery and cancellation** — C02, U05 | Close/reopen with a pending ticket, recover it, and observe `held=0`, a terminal interrupted state, and stable totals; SIGINT/worker kill cannot release unchecked evidence or permanently pending work. |
| 6 | **Correct complete-route reservation** — C18 | On the five-cycle clique with seven credits, injected `color` failure still permits `branch`; the analogous LP `reuse` failure preserves simplex; concurrent reservations never overspend. |
| 7 | **Per-run Engine context** — C19 | Two overlapping solves on one Engine retain distinct run IDs, memos, issues, deadlines, and final reports; storage access follows the documented connection/thread policy. |
| 8 | **Fail-closed cache recovery** — C24 | Corrupt an exact identity artifact; a one-credit retry routes to the normal proposer or quarantine instead of repeatedly buying the bad cache read; changed checker evidence is rejected. |
| 9 | **Benchmark state schema** — C12, C13, C17 | Enumerate the status/verdict matrix; `unknown+pass` and missing current status cannot count as checked; local-only, invalid, timeout, unknown, and budget exhaustion reconcile to assigned totals. |
| 10 | **Comparison identity and aggregate validation** — C14, C15 | Same IDs/families with a changed task or expected digest are rejected; every altered top-level/family counter names the offending field; paired rows retain all failures. |
| 11 | **Evidence-specific scorecards** — C16, C23, E02 | Replacing a checked pass with an interpreted pass lowers checked yield; an interpreted wrong label never increments correctness; zero correct roots produces undefined cost/correct root, not zero. |
| 12 | **Canonical calculus results and primitive constants** — C35, C36 | Derivative proofs `["1"]`, `["1/1"]`, and `["2/2"]` yield one value and benchmark verdict; integral primitives differing by a constant give the same checked integral. |
| 13 | **High-degree rational nonnegativity** — C26 | `x**40/x**40` and `x**40/(x**40+1)` work through direct check, Engine solve, and replay; a negative high-degree ratio has the correct cells; intentional combined limits are explicit. |
| 14 | **Post-parse rational bit limits** — C27 | Equivalent 4097-bit integer and decimal-string inputs reject; 4096-bit boundaries pass; numerator and denominator limits apply to points, endpoints, weights, and rays. |
| 15 | **Bounded substitution and stable parser errors** — C28, C29 | A large rational point with a degree-40 polynomial fails promptly with an arithmetic-limit category in direct and worker checks; 200 nested parentheses and malformed syntax raise only documented `ValueError`. |
| 16 | **Bounded Sturm/Euclidean arithmetic** — C30 | Seeded ill-conditioned high-degree inputs either complete or return a prompt structured arithmetic budget; existing SymPy differential families still match; no timeout is encoded as a mathematical negative. |
| 17 | **Preflight powers and bounded elimination** — C31, C32 | A near-limit base raised to 40 rejects before large expansion while valid boundary powers replay; dense ill-conditioned systems respect explicit bit/operation budgets. |
| 18 | **Bounded simplex with explicit completeness cliff** — C33, C37 | Dense degenerate LPs enforce tableau growth limits in proposer and checker; a mocked 1500-pivot run reports `pivot limit`, exposes pivots used, and writes no cached result. |
| 19 | **Unbiased product search and bounded clique proofs** — C38, C39 | A target requiring the last of many slacks is not excluded solely by index order, or is explicitly incomplete; deep/bushy clique proofs fail promptly as `proof tree too large`, never `RecursionError`. |
| 20 | **Signed comparison language** — L07 | Both subject orders, equality, and fewer/less variants return the signed requested quantity or deliberate abstention; “Mary has 3, John has 5, how many more does Mary have?” never returns positive 2. |
| 21 | **Entity-safe inventory arithmetic** — L08 | “10 apples, bought 2 oranges, ate 3 apples” returns 7 or abstains, never 9; changed subjects, dollars/items, and distractor nouns cannot merge into one inventory. |
| 22 | **Role-aware equal groups** — L09, L10 | Four boxes with 12 pens each asked “pens per box” returns 12; six boxes with three pens asked “how many boxes” returns 6; total/groups/per-group permutations and decimal rates pass. |
| 23 | **Total process deadlines and bounded output** — C40–C44 | A trickling loopback server dies at the root deadline; fake MLX/lake executables emitting indefinitely are killed with bounded parent memory; CPU/RAM policy follows the public limit or reports unsupported isolation. |
| 24 | **Root-route event and outcome schema** — A01–A08 | A failed probe followed by successful fallback yields route `Y=1` without labeling the probe a standalone root failure; cancelled/final-check costs join the route; interpreted-only roots cannot increment checked success; seeded propensities replay exactly. |
| 25 | **Preregistered paired evaluation manifest** — E01–E06, E11 | Editing any protocol field after unblinding creates a new evaluation; workers cannot read labels; baseline/candidate differ only by declared policy; randomized paired order and cold/warm store contents replay from the manifest. |

After change 25, the next code unit is not a neural router. It is **V79 + V01/V02**, followed by V80 and V17–V20, while A45–A51 are exercised in the fake-agent harness. This pairing creates both fresh mathematical capability and the graph telemetry needed to measure whether decomposition, retrieval, or escalation actually closes roots more cheaply.

### Optimization decisions need promotion and stop rules

Use the proposed first promotion target from the earlier architecture: on a powered holdout, either reduce all-in cost per correct root by at least **25%** with accuracy loss bounded by one percentage point, or improve accuracy by at least **five points** at equal spend, with paired 95% bounds supporting the claim, no confirmed hard-checker false accept, and separate family-regression review. These thresholds are decision rules, not measured achievements ([Solenoid v2](solenoid-v2.md)).

For shared-spend allocation, compare the conservative improvement in root acceptance under a frozen continuation against expected additional all-in cost, with a cost floor and hard latency/CPU/RAM/dollar caps. For one root under a fixed cap, maximize final root success within the cap rather than optimizing a ratio that can foreclose a necessary expensive join. Keep separate budgets for hard/novel exploration so an easy-win policy cannot starve research routes. Stop or roll back a branch when its evidence grade weakens, its paired accuracy guardrail fails, its cache savings exist only in assumed token prices, its support/ESS is inadequate, or its fresh-family lower bound does not clear the preregistered gain.

The discovery lane follows the same economics. Start with deterministic witness validation, repeated sampling, and best-so-far hill climbing at matched tokens and evaluator seconds; add islands, novelty, or test-time training only after reproducible incremental wins. A construction and a matching bound are separate evidence records, and a numerical record remains quarantined until exact or formal replay. Published comparisons warn that elaborate evolutionary gains can shrink under matched token accounting and hardened scorers ([evolutionary-discovery research](../research_notes/Math%20harness%20architecture/evolutionary_discovery.md); [matched-token analysis](https://arxiv.org/abs/2610.23977)).

## Conclusion

Solenoid’s defensible advantage is a growing corpus of **replayed mathematical capabilities and obligations**, not a growing transcript history. Once every route, artifact, and interpretation carries explicit scope and provenance, learning can improve the search without becoming part of the trusted proof. The pivotal experiment is therefore a cold, paired comparison in which exact dispatch, shared obligations, and generalized reuse displace measured baseline spend on fresh related tasks while the same final checker rejects every hard negative.

A genuine 100× result will likely look narrow at first: a family whose checked schema closes almost all instances, whose certificate replay is cheap, and whose savings survive cold-start and human/checker accounting. That narrow result is more valuable than a broad but unverifiable average because it identifies a repeatable mechanism that can be extended family by family. Until such a result exists, the correct headline is measured coverage and cost improvement with verification intact—not autonomy, agreement, or cached repetition.
