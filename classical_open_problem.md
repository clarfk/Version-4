# Classical frontier — LSH reframing and the checking-vs-output test

> **Target hypothesis (what our numbers show, not a theorem).** On both verified points, the six-label tree (0.2602098391) and the memory-limited μ=0.2375 tree (0.2602304516), the time is set by a group of deep joins tied at the top: joins 4–6 on the first and joins 3–6 on the second (same join indices as Esser's tree; earlier notes that claimed an off-by-one were wrong). At those joins the bucketing terms and the check term (2L−ℓ+α−β_x−β_y) are essentially tied: on the six-label point bucketing sits on top by about 1e-10, on the μ=0.2375 point checking sits on top by 2–3e-7, and the output list is far below on both. Lowering the check term alone leaves the six-label time unchanged (`checking_vs_output/`), so both must come down together. With the tree frozen, a free 1e-4 improvement at any single tied join lowers the time by 0, while the same improvement across the whole tied group lowers it by about 1e-4. With the tree re-tuned, a boost at join 5 alone also works (−1.16e-4), but only because the labels and list sizes shift so the whole group drops together. This makes a sharp test: a proposed trick either lowers the entire tied group or does nothing, and one re-optimization run tells which. The open problem, stated cleanly: **find a way to filter the entire tied deep region harder than sparse/dense filtering already does.** Evidence: `filter_target/VERIFY_JOIN5.md`, `checking_vs_output/`.

## What the library shows
The filter in the tree is a locality-sensitive hash. A "center" is the hash bucket; a vector lands in it with probability 2^(−β); a valid pair shares one with probability 2^(−α); and the checking cost 2L − ℓ + α − β_x − β_y is exactly the LSH candidate count. The optimizer already finds the best center family of this form (independent per-coordinate prices). The tree already uses the optimal LSH of its kind, and the floor result (β_x = L) means it is run down to one element per bucket. That is why generic light-bulb/MatMul cannot help either: ω = 9/4 puts that route at 0.260345.

## The one question that decides whether any pair search can help
Is the bottleneck join output-limited: is the checking term already equal to the size of the output list it must emit?

- If checking = output: you cannot beat it with any method, because you must enumerate what you output. The record is then provably optimal for this tree shape, not just optimal-so-far.
- If checking > output: there is slack — pairs are being checked that get rejected — and a hash family with cross-coordinate structure (outside the per-coordinate price form) could in principle capture it. That is the only place a classical gain could still live.

## How to answer it
Load the record witness and the nine memory witnesses with `python3 -m jointtrees evaluate`. For the binding join, compare the checking term against the output list size L_out.

- If they are equal to the digits, the frontier is closed with a clean optimality statement.
- If checking − L_out is a real positive gap, that gap is the exponent budget any new hash family would have to live inside.

This is the precise open problem.

## Result of the checking-vs-output test (Dec 5, 2026)

The test was run on the six-label point, the three-set comparison point, and the nine memory witnesses. Terms are exponents of 2^{n}. Binding joins are the ones whose cost equals the overall time.

**Verdict.** The bottleneck joins are not output-limited. For the six-label point (time 0.2602098391), the checking term sits above Lout by 0.0719 at join 4 and 0.0477 at join 5. But both bucketing terms tie the checking term within about 1e-10 at joins 4, 5 and 6. Lowering only the checking term to Lout, with everything else held fixed, leaves the time unchanged at 0.2602098391. The floor is bucketing, not output. A faster pair search that only reduces checking cannot improve this tree shape. A new filter would have to lower bucketing and checking together.

**Six-label binding joins** (time 0.2602098391)

| join | bucketing (left) | bucketing (right) | checking | Lout | checking − Lout |
|---|---|---|---|---|---|
| 4 | 0.260209839 | 0.260209839 | 0.260209839 | 0.188273560 | +0.071936 |
| 5 | 0.260209839 | 0.260209839 | 0.260209839 | 0.212533848 | +0.047676 |
| 6 | 0.260209839 | 0.260209839 | 0.260209838 | (final join, no output list) | — |

The three-set comparison point (0.2602282365) is the same picture: binding joins 4, 5 and 6, all four terms tied within 7e-10, checking − Lout of +0.0719 (join 4) and +0.0479 (join 5). Lowering only checking to Lout changes the time by −3e-10, to 0.2602282362.

The nine memory witnesses confirm the same pattern (checking − Lout between 0.046 and 0.072 at binding joins; bucketing ties checking to about 1e-7 in most cases). Two of them are slightly less tight: at memory 0.2300, join 4, checking is 1.1e-5 above bucketing; at memory 0.2275, join 4, it is 7.1e-6 above. Lowering checking there would gain at most those amounts. Those two points may not be fully converged.

Per-join tables for every point, and the script that produced them, are in [`checking_vs_output/`](checking_vs_output/).

## Surviving open problem after Dec 8, 2026

The checking-vs-output test (above) already showed that a faster pair search alone cannot break the tied deep region. Dec 8 closed the other concrete classical levers we could state:

- Non-additive search states → ruled out (trichotomy).
- Form-indexed / role / residue keys → ruled out (pincer: cheap-to-combine ⇒ sum in disguise; truly non-sum ⇒ no cheap faithful check).
- Matching-layer / LSH / lattice / syndrome / modulus / Christoffel / FFT / carry-sieve / rep-successor / tree-reshape → earlier clean negatives.

**What would still lower the classical wall:** a search key that is *simultaneously* (i) not a homomorphism of the subset sum and (ii) arithmetically faithful enough that a cheap local check certifies Σ a_i x_i = t — i.e. that defeats the minimal-sufficiency barrier on random density-1. No concrete mechanism known. Until one appears (or a proof that none exists), the classical representation + meet-in-the-middle floor at T* ≈ 0.2602 stands as a framework wall, not merely an unbeaten point.

Quantum (QRACM) is similarly pinned at ≈ 0.2094 with the walk lever closed; see NEGATIVE_RESULTS.md idea 17.
