# Negative results: random subset sum, classical and quantum

Version of Dec 8, 2026 (ET), drafted by Grok and checked against Claude's runs. All numbers are asymptotic exponents log2(T)/n under the standard heuristics of the cited papers. Finite-n gaps are large; the 6-label gain only shows up at very large n.

## Summary

The published record is **0.26194694** (Esser, ePrint 2026/2997 v4). Re-costing Esser's tree with three-set filters gives **0.2602282365**, the comparison point used below. Our working best is **0.260209839070** (6 labels per filter, 1.84e-5 below the comparison point). It is fully valid (all 34 of Esser's model constraints plus the floor constraints are satisfied, floors ≥ +6e-10; the old "106" figure counted the optimiser's internal rows, not the evaluator's constraints) and has been re-costed three times independently: Grok's re-cost, Claude's compiled model, and `new_point/recost_k6.py`, which rebuilds the tree in Esser's own non-compiled evaluator (feasible) and recomputes every filter cost in NumPy (0.2602098391). Its filters are covered by Howgrave-Graham (ePrint 2026/2802) Prop. 3, Prop. 5 and Lemma 6, which are stated for any finite label set (see `new_point/README.md`). It is **our verified result, not a record**, and nobody outside the project has checked it. Everything else we tried (fast pair search inside buckets, fast matrix multiplication, May–Ozerov-style filters, extra labels beyond 6, signatures, more tree parts, and several quantum variants) gave no gain, or a gain that does not survive an honest cell cost. The classical side looks saturated near 0.26021 for this tree family. Dec 8 probes closed the remaining classical levers we had a concrete handle on (non-additive states, form-indexed keys) and pinned the Adams–Iglesias QRACM quantum wall; see ideas 15–17.

## Ideas tried

| # | Idea | Result | Verdict |
|---|---|---|---|
| 1 | Fast pair search (e = 1.5) in leftover cells | Model point 0.259329781636, but real cell exponent ≈ 1.89–1.97; break-even ≈ 1.56 | No real gain |
| 2 | Fast matrix multiplication (exact, rectangular) | Stuck at n^1.5 | No gain (independent run) |
| 3 | Filters inside buckets (May–Ozerov) | Same as a finer filter; 1.4911 is the record's own | Nothing new |
| 4 | Representation independence | n = 32, 1,200 trials: measured 0.802 vs model 0.792 | Model sound (independent run) |
| 5 | More labels (3 → 4, 6, 8, 9) | K=4 0.260211478; **K=6 0.260209839**; K=8 0.2602100 (invalid); K=9 0.260210795 | Gain 1.84e-5, saturates at 6 |
| 6 | Multi-start, 22 random starts | 0.26022844 (3-label), 0.26021041 (6-label) | No separate valley |
| 7 | Repetitions mode, 6 labels | 0.2602099 | Ties |
| 8 | Three parts, Esser's filters | 0.26196 vs 0.26194 (two parts) | Slightly worse |
| 9 | Three parts, three-set filters | Bad start, invalid | Inconclusive |
| 10 | Signatures / fingerprints / "two become one" | Optimal signature = Esser's filter | Nothing beyond filters |
| 11 | Quantum: BBSS 2020 baseline | 0.2373 / 0.2355 reproduced | Control passes |
| 12 | Quantum filtering on Esser's tree (Version A) | ≈ 0.242–0.245, never fully valid (correctness off by ~2e-4) | Not competitive |
| 13 | Stored-side Esser builds for list V | 0.24270 best vs 0.2430266 classical and 0.2355 with quantum filtering | Dead end |
| 14 | Quantum filtering on the searched side | Ideal ceilings 0.2333 / 0.2311 / 0.2266 | Untested, obstacles below |
| 15 | Non-additive search-state families (5) | All tie at T*=0.2602282365; structural trichotomy | Ruled out |
| 16 | Form-indexed keys (residue + role-partition) | Residue = disguised sum; roles can't certify without both halves | Ruled out (pincer) |
| 17 | Quantum-walk lever vs AI QRACM wall | Joint wall 0.2094205; walk gain=0; QRAQM ~0.198 tight | Lever closed |

## Per idea

**1. Fast pair search in leftover cells.** With e = 2 the control returns 0.2602282365 exactly. With e = 1.5 plugged in, a fully valid point exists at **0.259329781636** (two independent re-costs). The assumption fails: e = 1.5 is the light-bulb exponent only when valid pairs stand out. Here they sit at the background edge, one per cell. Using Karppa–Kaski–Kohonen's bounds, a surrogate gives 1.89 (ω = 9/4) or 1.97 (ω = 2.3713), far above the break-even. Break-even is about 1.56 (LP first-order slope ≈ 0 near 1.565; Uno solves: gain at 1.55, none at 1.56 and above; Claude's solver step-down agrees, with no gain at 1.65 and a gain at 1.55 that missed one rule by ~1e-6). Even 2ω/3 at ω = 2.3713 (1.581) gives nothing. This is a formula point, not an algorithm. Independent run: control, break-even about 1.565 (no gain at 1.65, gain from 1.55), same valid point, same 1.89–1.97.

**2. Fast matrix multiplication.** Independent run: exact matrix multiplication stays at exponent 1.5 for every correlation (Jensen argument, numerical γ = 2). Rectangular shapes cost at least n^1.5 (volume argument). Not re-derived here.

**3. Filters inside buckets (May–Ozerov).** Independent run: these reduce to a finer filter. 1.4911 is the record's join-5 filter. Exact counting confirms its rates: β converges to 0.021846 and α to 0.032576 per position (0.021849 and 0.032585 at N = 10^7, 4–5 digits); their ratio is 1.4911. Our signature check agrees that join-5 tree_1 has e = 1.491148 and that more labels (K = 6, 12, 24) leave it unchanged to < 2e-11.

**4. Representation independence.** Claude's run: depth-2 tree, n = 32, ℓ = 13, 120 instances × 10 targets = 1,200 trials. P(found) 0.802 measured vs 0.792 model; mean surviving representations 1.620 vs 1.571; variance 1.647 vs Poisson 1.571. A first run with a weaker random generator showed a spurious 9% deficit, which disappeared with a proper generator. Grok did not reproduce this.

**5. More labels, nested grouping.** Layered matching is one filter with 3^k labels (chain rule), so it lies inside Esser's model. The per-level cell exponent goes 2 → 1.5575 → 1.5576 → 1.5511 → 1.5526 and stops near 1.55, above the record's 1.4911. Whole-tree re-optimization: K=4 0.260211478169, **K=6 0.260209839070**, K=9 0.260210795165 (a local optimum worse than K=6). Independent run: K=8 gives 0.2602100, invalid by 1.4e-9; K=6 re-cost 0.260209839070, worst floor +6e-10.

**6. Multi-start.** 22 random starts (13 K=3, 9 K=6) with a full re-cost each. Valid results fall into the two known valleys (0.26022844 and 0.26021041, within solver tolerance). About two-thirds of the starts did not reach a valid tree, so a narrow valley could be missed.

**7–9. Repetitions mode, three parts.** Independent runs. Repetitions mode with the 6-label tree: 0.2602099, a tie. Esser's own optimizer on a three-part tree with his two-set filters: 0.26196 vs 0.26194 (two parts). Three parts with three-set filters started from "off", ended invalid (0.2764), and is inconclusive.

**10. Signatures.** A signature is a bucketing code. Dubiner (2010, Thms 10.1/10.2) shows random codes are optimal, and these are Esser's filters. "Target minus x" is label matching. "Complement of the digit pattern" would need a Gács–Körner common part, which is zero for every joint type here. The record's filters already use opposite tilts. A fresh signature inside leftover cells reaches only e = 1.547 (valid e = 1.5 point re-costs to 0.260814). The floor convention costs nothing (0.2602285512 without it).

**11–12. Quantum baseline and Version A.** BBSS 2020 (ePrint 2020/168): exact optimum QRACM + quantum filtering **0.2355004786** (printed 0.2356, rounded up). Without quantum filtering our exact optimum is 0.2372801643 (printed 0.2374; the authors' own code also gives 0.23728). The classical HGJ control gives 0.3369. Putting quantum filtering only on Esser's tree builds every list classically, which gives ≈ 0.242–0.245. Those points were never fully valid (correctness off by ~2e-4), but even the rule-bending values are worse than 0.2355, so the conclusion holds (Claude's run, not re-costed by Grok).

**13. Stored-side builds.** The V-list build is pinned by its top merge at output size plus its own filter loss: 0.2430266 confirmed. Deeper trees and wider digits do not help. The best filtered build is 0.24270 (0.2426982, independent run, not re-costed here). The shadow price of the V build is ≈ 0.245, so a 0.0003 cheaper build gains about 0.00007 in T. A free V build reaches only 0.2298. Three costs tie at 0.2355: the merge into L22, the V build and the nested search.

**14. Searched-side filtering.** `searched_bound.py` gives T ≤ 0.2332900 / 0.2310640 / 0.2265687 if a filter removes 25% / 50% / 100% of the spine's filter loss (½·0.0343 ≈ 0.0172). These are idealized bounds, not designs. Obstacles: at the BBSS optimum each lookup returns about one candidate (K = 0), so a bucket filter has nothing to shrink; filter centers must be decoded in superposition; bucketed siblings add α − β of QRACM. The corrected search term is ½[σ + Σ max(ℓ_j − Δc_j, 0) + max(ℓ_V − (1 − c_final), 0)].

## Open directions

- Searched-side filtering with the tree reshaped so filtered joins return many matches. This is the one test that could move the quantum number. Realistic gain: a few thousandths at most.
- Version B (nested search over unbuilt branches of Esser's tree) needs asymmetric spine joins that `jointtrees` does not have. No number yet.
- Outside check of the 6-label point (Esser, Howgrave-Graham). Comparison points for quantum work: refereed 0.2356; Adams–Iglesias preprint 0.2099947 (unrefereed, conditional). Do not compare with Li 2025 (0.1843).
- A pair search that is genuinely faster than Grover or e < 1.56 in near-threshold cells. Nobody has one.

## Notes from the cross-check

1. **The k-set citation** was confirmed on Dec 3 from the HG26 PDF (Prop. 3, Prop. 5, Lemma 6 are stated for any finite label set).
2. **K=9.** One run stopped early; another reached 0.260210795, a local optimum worse than K=6. This note uses the second. It is a solver result, not a bound.
3. **Break-even e.** The first-order slope is zero near e ≈ 1.565, while the Uno solve at e = 1.56 gives 0.2602302, slightly above 0.2602282. The true value lies between 1.55 and 1.565.
4. **Version A (0.242–0.245) and stored-V filtered build (0.24270)** are Claude's runs, not re-costed by Grok. 0.24270 is the cost of building V, not a whole-algorithm time; compare it with 0.2430266 classical and 0.2355 with quantum filtering.
5. **Independent-only items.** Fast matrix multiplication bounds, May–Ozerov counting at N = 10^7 and the 0.802 vs 0.792 representation test do not appear in our files. The only "0.802" in our files is an unrelated mean representation value. These items are attributed, not verified.
6. **Printed vs exact BBSS values.** Printed 0.2374 / 0.2356 against exact 0.2372801643 / 0.2355004786. The printed numbers are upper bounds rounded up. The other chat's 0.2373 / 0.2355 agree with our exact values.
7. **Repetitions mode 0.2602099 vs 0.2602098.** Same at the digits reported (0.260209839 rounds to 0.2602098), so it is a tie, not a difference.
8. **Depth 5 gain in the Adams–Iglesias QRACM model (positive, scoped).** One more level on the implicit path lowers the time exponent from 0.2094205 (depth 4) to 0.2082744, and re-polishing gives **0.2082363**. Verified, within the Adams–Iglesias model with QRACM, conditional on their Assumptions 3.3–3.4; not a record. Files: [`depth5_check/`](depth5_check/).
9. **Depth 6 gives no further gain.** Best depth-6 point is 0.2086538, which is 0.00042 worse than depth 5 (0.2082363) and passes the checker (1271 inequalities). Only three starts completed, so depth 6 is not exhausted; a better warm start could still do better. The extra level pushes the common bottom height down (0.2076 → 0.1417), which leaves the stored-merge terms tied at the peak (a reading of the tie pattern, not a proof). Files: [`depth5_check/`](depth5_check/).

## Dec 8, 2026 additions

**15. Non-additive search-state families.** Five concrete families (polynomial/rolling fingerprint, continuous embedding / LSH, quadratic/bilinear fingerprint, linear sketches, incidence/relational projection) were pressure-tested against Gate 1 (raise representations-per-entry R?) and Gate 2 (keep F = L+α−β ≤ 0.2602282365?). **All ruled out; every one ties at T = 0.2602282365.** Structural trichotomy: any non-additive state is either (1) cheaply combinable → disguised homomorphism → existing sum-floor, (2) not cheaply combinable → check needs both halves → re-pays enumeration, or (3) coarse/approximate → covering invariant F locks. On random density-1, half-subset sums are injective and ~uniform, so there is no free many-to-one structure beyond ±1/0 representation (already in the tree).

**16. Form-indexed / canonical-form candidates.** Two concrete keys: (a) residue-count fingerprint φ(S) = counts mod m — secretly additive, φ(L∪R)=φ(L)+φ(R), trichotomy arm 1; (b) public role-partition occupancy ρ(S) — genuinely non-sum and bunches many subsets (e.g. ~65k complementary pairs vs 2 true hits at half_n=8, k=2), but roles carry zero arithmetic information about Σ a_i x_i = t, so τ either re-imposes a sum-filter (floor) or re-reads both halves (arm 2). **Pincer:** anything cheap to combine is a sum in disguise; anything truly non-sum cannot certify the target without re-paying the search. On random density-1 the sum is the minimal sufficient statistic for certifying a hit. Both variants ruled out at T*=0.2602282365.

**17. Quantum-walk lever vs Adams–Iglesias QRACM wall.** Re-optimized AI point T*=0.209420541008 is a genuine joint wall (61 of 117 cost terms within 1e-8 of T*). Quantum-walk / Johnson-claw / May–Ozerov / MNRS under QRACM: gain=0 (claw e already below filtered node; density-1 May–Ozerov same obstruction as classical LSH; residual Grover-optimal by BBBV; MNRS needs QRAQM). Under QRAQM the ~0.198 point is already tight (slack ~9.6e-10). Depth-5 ~0.2082363 is a small in-model dip; legitimacy still provisional pending author reply on pqprotect/subset-sum issue #1. Lever closed inside the model that hosts 0.2094.
