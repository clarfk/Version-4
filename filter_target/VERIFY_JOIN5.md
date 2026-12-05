# Does "join 5 alone with Δ = 1e-4 is enough" survive the tied-joins objection?

Dec 5, 2026. Script: `verify_join5.py` (raw output `verify_join5.out`, data `verify_join5.json`).
Run with `/workspace/subsetsum/jt5venv/bin/python verify_join5.py` inside `filter_target/`, with the repo cloned at `/tmp/v4check`.

Objection (Clark): several joins are tied at the top, so a boost at join 5 only should be swallowed by the others.

Points compared (six labels, K=6, floor mode `aug`, κ=0 i.e. free):
- **A** baseline: `ladders/j5_b0_aug_d0.npy` (identical to `results_batch1/base_aug.npy`), T = 0.2602098275. This is a re-tuned copy of the six-label point, not the published witness `new_point/point_K6_0.260209839070.npy` (T = 0.2602098391). Join-3 slack is 6.1e-5 on A and 9.56e-5 on the published witness (join 3 at 0.2601143, binding term = checking).
- **B** boosted: `ladders/j5_b0_aug_d0.0001.npy`, bonus Δ = 1e-4 added to bx and by of join 5 only, whole tree and all filter parameters re-optimised, T = 0.2600941153
- **C** A's parameters with the join-5 bonus switched on, no re-optimisation (frozen tree)
- **D** B's parameters with the bonus switched off

## 1. Model terms per join (the exact numbers the optimiser sees; time = max of all terms)

| term | A baseline | B boosted, re-opt | B − A | C frozen + bonus |
|---|---|---|---|---|
| join 1 bucketing L / R | 0.251865102 | 0.251802090 | −6.3e-05 | 0.251865102 |
| join 1 checking | 0.255896528 | 0.255863331 | −3.3e-05 | 0.255896528 |
| join 2 bucketing L / R | 0.256715088 | 0.256752693 | +3.8e-05 | 0.256715088 |
| join 2 checking | 0.258679766 | 0.258766726 | +8.7e-05 | 0.258679766 |
| join 3 bucketing L / R | 0.260004081 | 0.259956604 | −4.8e-05 | 0.260004081 |
| join 3 checking | 0.260148444 | 0.260034058 | −1.14e-04 | 0.260148444 |
| **join 4 bucketing L / R** | **0.260209828** | 0.260094115 | −1.16e-04 | **0.260209828** |
| **join 4 checking** | **0.260209827** | 0.260094114 | −1.16e-04 | **0.260209827** |
| **join 5 bucketing L / R** | **0.260209827** | 0.260094114 | −1.16e-04 | 0.260109827 (−1.0e-04) |
| **join 5 checking** | **0.260209827** | 0.260094111 | −1.16e-04 | 0.260009827 (−2.0e-04) |
| **join 6 bucketing L / R** | **0.260209827** | 0.260094111 | −1.16e-04 | **0.260209827** |
| **join 6 checking** | **0.260209827** | 0.260094106 | −1.16e-04 | **0.260209827** |
| **TIME (max)** | **0.2602098275** | **0.2600941153** | **−1.157e-04** | **0.2602098275 (gain 0)** |

Other (non-binding) terms: level 0 input/label/output, output L_1..L_5 are all ≥ 1.2e-3 below the max in both A and B.
Worst constraint residual: A −1.6e-10, B −1.1e-08 (negligible vs the 1.2e-4 gain). C violates the `aug` floor by exactly −1.0e-04 (the floor L − bx ≥ 0 is active at join 5 in A, so the bonus cannot simply be added without moving L).

## 2. Decomposition per join (L, ell, a, bx, by → bucketL = L+a−bx, bucketR = L+a−by, check = 2L−ell+a−bx−by, Lout)
bx, by at join 5 in B include the injected +1e-4.

Baseline A:

| join | L | ell | a | bx = by | bucketL = bucketR | check | Lout | join max |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.2451111 | 0.2136782 | 0.0341555 | 0.0274014 | 0.25186510 | 0.25589653 | 0.2488025 | 0.255896528 |
| 2 | 0.2488025 | 0.2181527 | 0.0365977 | 0.0286851 | 0.25671509 | 0.25867977 | 0.2409448 | 0.258679766 |
| 3 | 0.2409448 | 0.1876509 | 0.0722088 | 0.0531495 | 0.26000408 | 0.26014844 | 0.2216126 | 0.260148444 |
| 4 | 0.2216126 | 0.1077808 | 0.1524290 | 0.1138318 | 0.26020983 | 0.26020983 | 0.1882707 | 0.260209828 |
| 5 | 0.1882707 | 0.0000000 | 0.2602098 | 0.1882707 | 0.26020983 | 0.26020983 | 0.2125332 | 0.260209827 |
| 6 | 0.2125332 | 0.0000000 | 0.2602098 | 0.2125332 | 0.26020983 | 0.26020983 | n/a | 0.260209827 |

Boosted B (join-5-only Δ = 1e-4, re-optimised):

| join | L | ell | a | bx = by | bucketL = bucketR | check | Lout | join max |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.2450811 | 0.2139168 | 0.0338241 | 0.0271031 | 0.25180209 | 0.25586333 | 0.2488056 | 0.255863331 |
| 2 | 0.2488056 | 0.2184285 | 0.0363101 | 0.0283630 | 0.25675269 | 0.25876673 | 0.2408785 | 0.258766726 |
| 3 | 0.2408785 | 0.1877843 | 0.0720949 | 0.0530167 | 0.25995660 | 0.26003406 | 0.2213333 | 0.260034058 |
| 4 | 0.2213333 | 0.1069958 | 0.1530983 | 0.1143376 | 0.26009412 | 0.26009411 | 0.1883140 | 0.260094115 |
| 5 | 0.1883140 | 0.0000000 | 0.2600941 | 0.1883140 (incl. +1e-4) | 0.26009411 | 0.26009411 | 0.2125446 | 0.260094114 |
| 6 | 0.2125446 | 0.0000000 | 0.2600941 | 0.2125446 | 0.26009411 | 0.26009411 | n/a | 0.260094111 |

Per-join change B − A (join max): join 1 −3.3e-05, join 2 +8.7e-05, join 3 −1.14e-04, joins 4, 5, 6: −1.16e-04 each.

## 3. Answers

**Do joins 4 and 6 pin the time?** In the baseline, yes: joins 4, 5 and 6 are tied at 0.2602098 (9 terms: bucketL, bucketR, checking at each; ties to ~1e-9). Join 3 is 6.1e-05 below (checking 0.2601484), so I count **three** tied joins, not four, in this witness. On a frozen tree (case C) Clark's objection is exactly right: join 5's terms fall by 1e-4 (bucketing) and 2e-4 (checking), joins 4 and 6 stay at 0.2602098275, and the time does not move at all (gain 0).

**After re-optimisation, did 4 and 6 stay pinned?** No. In B all of joins 4, 5, 6 re-tie at 0.2600941 and each dropped by 1.16e-04. Join 3 also dropped by 1.14e-04 (checking) and join 1 by 3.3e-05, join 2 rose (+8.7e-05, non-binding, 2.3e-03 slack... still below the max).

**Legitimate or an artifact of how Δ was injected?** Evidence it is not an injection artifact:
- The bonus is added only to (a, bx, by) of the first filtered part at join 5 (`ftmodel.py`, `BonusModel.filter_exponents`). Nothing in joins 4 or 6 reads the bonus directly. With κ=0, `a` is not touched.
- The coupling is through variables the optimiser is allowed to move: the tree variables (the ell variables of level 0 and joins 1–5 moved by 1.3e-04 to 7.9e-04 (largest at join 4: −7.9e-04); the 40 variables of each join moved up to 1.2e-03 at join 4, 1.0e-03 at join 5, 1.4e-03 at join 6), the list sizes (L entering join 4 −2.8e-04, entering join 5 +4.3e-05, entering join 6 +1.2e-05) and the K-label parameters of joins 4, 5, 6 (up to 8.9e-04, 4.7e-03, 3.4e-03). Joins 1–3 labels barely moved (≤ 4.5e-06).
- The mechanism visible in the dump: at joins 5 and 6, ell = 0 and bx = L_in (floor active), so the join cost reduces to `a`. The bonus lets the join-5 filter keep bx = L_in with less raw information (raw bx fell by 5.7e-05 while `a` fell by 1.16e-04), and the same tree-wide re-balance also lowers `a` at join 6 and the bucket/checking terms at join 4, since L_3, L_4, ell_4 and the join-4 labels shift. All nine tied terms move down together, which is what a joint optimum of a tied set does.
- Response is linear and smooth: gain 1.16e-05 at Δ = 1e-5, 3.48e-05 at 3e-5, 1.157e-04 at 1e-4 (slope ≈ 1.16). No threshold or jump that would suggest an exploited constraint.

Caveats, so nobody over-reads this:
1. The tree re-tuned to the bonus: D (B's parameters with the bonus removed) gives T = 0.2602941, which is 8.4e-05 *worse* than baseline. So the gain comes from a co-adapted tree, not from "join 5 got cheaper" in isolation.
2. The result depends on the model assumptions: κ=0 (free bonus) and floor mode `aug` (bonus counts toward L − bx ≥ 0). With cost (κ=0.5) the NOTES say all of joins 4, 5, 6 at Δ = 1e-4 are needed.
3. Single-join ladders from the same run: join 4 alone best 2.8e-05 at Δ=1e-4, join 6 alone 7.7e-05 at Δ=1e-3. So join 5 is the best single place to inject, but that is a ranking, not proof that the other joins are irrelevant.

## 4. Verdict
"Join 5 alone is enough" **survives only in a narrower form**. Clark is right that joins 4, 5, 6 are tied at the top in the baseline, and a join-5 boost on a frozen tree gains exactly 0, so the claim as worded ("join 5 alone ... enough", "join 5 is the lever") was misleading. What the numbers do show is that, when the whole tree and all filter parameters are re-optimised, a free Δ = 1e-4 delivered at join 5 only lowers all three tied joins together by 1.16e-04, because the tied set moves jointly through the list sizes, ell and the join-4/5/6 labels, with no sign of an injection artifact (smooth linear response, nothing touched at joins 4/6 directly). The honest wording is: "a free Δ ≈ 1e-4 of extra bucket information at join 5, **together with a co-adapted re-tuning of the joins 4–6 labels and sizes**, buys about 1.16e-4; join 5 is the cheapest single place to inject, not the only binding join." Whether a real filter can deliver that co-adapted re-tuning is untested here.

## 5. μ=0.2375 reconciliation with Claude

Dec 5, 2026. Witness: `points/point_mu0.2375.npy` in clarfk/Version-4 (K=3, memory bound μ=0.2375). This is a **different point** from the unconstrained six-label (K=6, no memory bound) tree used in §§1–4 above. Script: `verify_mu2375.py` (data `verify_mu2375.json`, log `verify_mu2375.out`). Join numbering here is the same as `checking_vs_output/cvo.py` and §§1–4: level 0 (no filter), then joins 1–6.

### 5.1 Per-join costs on the μ=0.2375 witness

Baseline TIME = 0.2602304516. Esser evaluator: feasible. Memory: max L = 0.23749925 ≤ 0.2375. Worst model residual −1.07e-7 (a tiny existing violation, left as is).

| join | L | ell | a | bx ≈ by | slack L−bx | bucketL | bucketR | check | Lout | join max |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | — | — | — | — | — | — | — | — | — | 0.2374989978 (no filter) |
| 1 | 0.23749820 | 0.23555930 | 0 | 0 | 0.2375 | 0.2374981969 | 0.2374981969 | 0.2394370897 | 0.23749885 | 0.2394370897 |
| 2 | 0.23749885 | 0.21579924 | 0.01367187 | 0.00847367 | 0.2290 | 0.2426970455 | 0.2426972823 | 0.2559232178 | 0.23749925 | 0.2559232178 |
| 3 | 0.23749925 | 0.18990653 | 0.07032137 | 0.04759186 | 0.1899 | 0.2602287609 | 0.2602287573 | 0.2602296206 | 0.22378941 | 0.2602296206 |
| 4 | 0.22378941 | 0.12123486 | 0.13899503 | 0.10255427 | 0.1212 | 0.2602301743 | 0.2602301743 | 0.2602304516 | 0.18881922 | **0.2602304516** |
| 5 | 0.18881922 | 2.4e-7 | 0.26022973 | 0.18881881 | 4.1e-7 | 0.2602301431 | 0.2602301431 | 0.2602303073 | 0.21235656 | 0.2602303073 |
| 6 | 0.21235656 | 2.0e-8 | 0.26022984 | 0.21235629 | 2.7e-7 | 0.2602301093 | 0.2602301093 | 0.2602303611 | n/a | 0.2602303611 |

**Tied joins:** **four**, namely our **joins 3, 4, 5 and 6**, all near 0.26023. Gaps below the top (join 4 at 0.2602304516): join 6 is 9.06e-8 below, join 5 is 1.44e-7 below, join 3 is 8.31e-7 below. Join 2 is **not** tied: it sits 4.31e-3 below the top (checking 0.2559232). Joins 5 and 6 are on the β ≤ L floor (slack 4e-7 and 3e-7); joins 3 and 4 have large floor slack.

Claude's four times (0.2602296, 0.2602305, 0.2602303, 0.2602304) match our joins 3, 4, 5, 6 to the digits he printed. His labels {2, 3, 4, 5} are therefore our {3, 4, 5, 6}: his join k equals our join k+1 (0-based index of the six merges). His "join 5" is our join 6.

### 5.2 Frozen tests (same parameters, free Δ = 1e-4, κ=0, no re-optimisation)

Time = max of the model terms after the bonus is switched on. Adding Δ to bx at join 5 or 6 violates the `aug` floor by ≈ 1e-4 (those joins are already on the floor); the time number below is still the max of the cost terms, which is the what-if Claude reported.

| boost at | TIME | cut | what holds the time |
|---|---|---|---|
| our join 5 only | 0.2602304516 | **0** | joins 4 and 6 stay at 0.26023045 and 0.26023036 |
| our join 6 only (= Claude's "join 5") | 0.2602304516 | **0** | join 4 stays at 0.26023045 |
| our {4, 5, 6} (= Claude's {3, 4, 5}) | 0.2602296206 | **8.31e-7** | join 3 stays at 0.2602296206 |
| our {3, 4, 5, 6} (= Claude's {2, 3, 4, 5}) | 0.2601301743 | **1.003e-4** | all four dropped; new max is join 4 bucketing |
| our {2, 3, 4, 5} literally | 0.2602303611 | 9.06e-8 | our join 6 still holds at 0.26023036 |

These frozen cuts match Claude's three numbers (0, 8e-7, 1e-4) once his join indices are read as ours minus one. Reading his set {2, 3, 4, 5} in *our* numbering does not: join 2 is not binding, and join 6 still pins the time.

### 5.3 Re-optimisation (whole tree + K=3 labels, μ=0.2375 kept, floor `aug`, κ=0, Δ=1e-4)

This is the step Claude did not run (he argued from the frozen tree, which is the right first check). Same solver as §§1–4.

| boost at | re-opt TIME | cut | worst residual | after re-opt, joins 3–6 |
|---|---|---|---|---|
| our join 5 only | 0.2601142100 | **1.162e-4** | −3.8e-8 | all four re-tie at 0.260114 |
| our join 6 only | 0.2602216608 | 8.79e-6 | −5.5e-8 | all four re-tie at 0.26022166 |
| our {4, 5, 6} | 0.2600777808 | 1.527e-4 | −4.1e-8 | all four re-tie at 0.26007778 |
| our {3, 4, 5, 6} | 0.2600772343 | 1.532e-4 | −1.3e-8 | all four re-tie at 0.26007723 |

The join-6-only residual −5.5e-8 is just past the −5e-8 accept cut used in the script, but tighter than the baseline's −1.1e-7; the last iterate is the number reported. Witnesses: `ladders/mu2375_j5_b0_aug.npy` and neighbours.

So on this memory-limited point the same pattern as §§1–4 appears: a frozen single-join boost cuts nothing, but a free Δ = 1e-4 at **our join 5**, after the tree is allowed to re-tune, lowers all four tied joins together by 1.16e-4. A boost at our join 6 (Claude's "join 5") is a much weaker lever (8.8e-6 after re-opt). Injecting at all four tied joins and re-optimising buys 1.53e-4, a bit more than the frozen 1.00e-4, as the co-adaptation also pulls join 3 all the way down.

### 5.4 Verdict on Claude's check

**We agree with Claude on this witness, for the frozen test he actually ran.** Four joins are tied at the top (our 3, 4, 5, 6; his {2, 3, 4, 5} after a −1 index shift). A frozen free Δ = 1e-4 at one of them, including his "join 5" (our join 6) and also our join 5, cuts the time by 0. A frozen free Δ at all four tied joins cuts ≈ 1e-4. A frozen boost of any three of the four cuts only the leftover gap of the fourth (8.3e-7 when join 3 is the one left). Those are exactly his numbers.

Two caveats, so the two witnesses are not mixed:
1. This μ=0.2375 point is K=3 and memory-limited; the "join 5 alone is enough after re-opt" discussion in §§1–4 is about the unconstrained six-label point, where only **three** joins (our 4, 5, 6) are tied. On the published witness (`new_point/point_K6_0.260209839070.npy`, T = 0.2602098391) join 3 sits at 0.2601143, a gap of 9.56e-5 below the top (its binding term is checking). The 6.1e-5 figure in the §§1–4 table is that same gap on the slightly different filter-target re-tuned baseline A (`ladders/j5_b0_aug_d0.npy`, T = 0.2602098275, join 3 checking 0.2601484), not on the published witness.
2. If the tree is allowed to re-tune, a free Δ = 1e-4 at our join 5 still lowers all four tied joins on *this* witness too (cut 1.16e-4). That does not cancel Claude's frozen objection; it is the same narrower reading already adopted in §4. Whether a real filter can deliver that co-adapted re-tuning remains untested.
