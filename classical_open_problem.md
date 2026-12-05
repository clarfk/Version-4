# Classical frontier — LSH reframing and the checking-vs-output test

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
