# Time–Memory Trade-offs for Random Subset Sum near 2^(0.2602n)

Clark · December 2, 2026 · Draft

## Abstract

The published record for random subset sum at density 1 is 2^(0.26194694n) (Esser, reported as 0.2620). Re-costing his depth-6 tree with the three-set filters of [HG26] gives 0.2602282365 (reported in his paper as 0.2603), with memory 2^(0.2593n); we call this the comparison point and its tree the base tree. We study what happens to it when memory is capped below 0.2593n. Using Esser's public jointtrees library, we optimise the base tree's shape under explicit memory bounds and report nine machine-checkable witness points between memory 0.2399n and 0.2175n. The time cost of saving memory is very small at first: at memory 0.2350n the time is 0.2602538n, only 2.6·10⁻⁵ above the comparison point. From 0.2250n to 0.2399n the points are new as far as we know; at 0.22n and below, Esser's own depth-7 point is better. For every point, Esser's checker confirms the tree (feasibility, list sizes, memory), and the time with three-set filters is recomputed independently in Python and in C. Practically, at n = 128, moving from the base tree to our memory-0.2375n point cuts the memory needed from about 157 GB to about 23 GB (16 bytes per list entry), while the time exponent rises by only 2.3·10⁻⁶. Separately, re-optimising the base tree with six label sets per filter gives 0.260209839070, slightly below the comparison point; it has been checked only within this project.

## 1. Introduction

In the random subset-sum problem at density 1, we are given n random integers a₁, …, aₙ of about n bits and a target t, and must find a 0/1 vector e with Σ eᵢaᵢ = t. Since the work of Howgrave-Graham and Joux, the best algorithms use the representation technique. Each improvement since then (Becker–Coron–Joux, Bonnetain–Bricout–Schrottenloher–Shen, and the line of work ending in Esser's general analysis of representation trees) has lowered the time exponent, with memory close to the time.

The published record is 2^(0.26194694n), Esser's depth-6 tree with his own filters (reported as 0.2620). Re-costed with the three-set filters of [HG26], the same tree gives 0.2602282365 (reported as 0.2603); we call this the comparison point and the tree the base tree. The base tree uses memory 2^(0.2593n), almost equal to its time, and in practice memory, not time, is what stops an attack first.

**Contribution.** We map the time–memory curve just below the base tree's memory. Specifically:

- We give nine optimised trees with memory between 0.2399n and 0.2175n, each with a witness file.
- We show the curve is extremely flat near the comparison point: the first 0.024n of memory saved costs less than 3·10⁻⁵ in the time exponent.
- We compare with the low-memory points Esser publishes and identify the band (about 0.225n to 0.24n) where our points are new as far as we know.

These are optimisation results inside an existing framework, not a new algorithm. Their value is practical: they tell an implementer how much memory can be saved for free.

## 2. Method

We work entirely inside Esser's framework and library (jointtrees). A tree is described by its joins. Each join adds pairs of vectors from two lists, matches them on some label bits, and may apply a filter that keeps only sums of a given shape. The library turns a tree into a nonlinear optimisation problem over the joint types, label sizes and filter parameters, and returns the time exponent together with the size of every list.

**Memory bound.** For a bound μ, we add constraints that the exponent of every list stored by the algorithm is at most μ. The objective is unchanged: minimise the maximum over joins of the join's time exponent.

**Tree shape.** We keep the shape of the base tree, the same depth, digit set and filtered joins, and re-optimise all continuous parameters under the bound. We start each run from the base solution or from the solution at the next larger μ, then polish with SLSQP and IPOPT-type interior-point solvers from several starts, and keep the best feasible point.

**Where the cost goes.** With the bound active, the binding join is the one feeding the largest stored list. Shadow prices from the optimiser show that the time rises because the tree must use smaller lists at that level and pay for more filtering work above it. This explains why the curve is flat at first: the base tree has slack in its memory use, and the first savings come almost for free.

## 3. Results

All exponents are base 2 and per n. "Extra time" is the increase over the comparison point 0.2602282.

| Memory bound μ | Time exponent | Extra time | Memory at n = 128 (16 B/entry) |
|---|---|---|---|
| 0.2593 (base tree) | 0.2602282 | — | ≈ 157 GB |
| 0.2399 | 0.2602285 | 3·10⁻⁷ | ≈ 28 GB |
| 0.2375 | 0.2602305 | 2.3·10⁻⁶ | ≈ 23 GB |
| 0.2350 | 0.2602538 | 2.6·10⁻⁵ | ≈ 18 GB |
| 0.2325 | 0.2603129 | 8.5·10⁻⁵ | ≈ 15 GB |
| 0.2300 | 0.2605350 | 3.1·10⁻⁴ | ≈ 12 GB |
| 0.2275 | 0.2608886 | 6.6·10⁻⁴ | ≈ 9.3 GB |
| 0.2250 | 0.2613045 | 1.1·10⁻³ | ≈ 7.5 GB |
| 0.2200 | 0.2623988 | 2.2·10⁻³ | ≈ 4.8 GB |
| 0.2175 | 0.2632874 | 3.1·10⁻³ | ≈ 3.8 GB |

The curve has two regimes. Down to about 0.235n the bound costs almost nothing. Below that the slope steepens to roughly 0.17 units of time per unit of memory saved, still far below the slope of 1 that a generic time–memory trade-off would give.

## 4. Verification

Each point is backed by three independent checks.

1. **Witness files (tree only).** Every point's tree is stored as a jointtrees witness. The command `python3 -m jointtrees verify witness_mu*.json` recomputes all list sizes from the parameters alone, without the optimiser, and confirms feasibility and the memory bound. All nine witnesses pass. The witness format holds two-set filters only, so the three-set filters are stored as placeholders there and this check does **not** confirm the time; the next two checks do.
2. **Time, recomputed in Python.** `scripts/verify_point.py` rebuilds the tree in Esser's evaluator from the full parameter vector (`points/`), recomputes each three-set filter cost with an independent NumPy implementation, and prints the time; it also confirms that every stored list is at most μ.
3. **Reimplementation in C.** We exported each witness's parameters and recomputed the time formula in an independent C program. It agrees with the Python library to 10 significant digits on every point.

The witnesses, scripts and C program are included in this repository.

## 5. Comparison with published points

Esser's paper also reports a low-memory tree: a depth-7 tree with two parts, at memory 0.212n and time 0.26198n. It dominates our two lowest points: at 0.2200n and 0.2175n we use more memory and more time. Our points at 0.2250n and 0.2275n (times 0.26130n and 0.26089n) are not dominated. They use more memory than the depth-7 tree but less time. We tried combining the depth-7 shape with our three-set filters at memory 0.212n. It returned 0.26195n, no meaningful gain.

The published picture jumps from the base tree (memory 0.2593n) to the depth-7 point (memory 0.212n). Our points from 0.2250n to 0.2399n fill that gap. As far as we know these memory values have not been reported before, though we have not surveyed other papers' memory figures systematically. For an implementation that must fit in, say, 16 GB at n near 128, this band is where the useful choices are.

We include the two dominated points only to show the shape of the curve.

## 6. Remarks on lowering the time itself

We also looked for ways to lower the time exponent below 0.2602. We record two findings briefly, since they may help others.

**A conditional bridge to fast pair search.** In the base tree, the bottleneck is the checking work at one join. That join can be recast as a batch of light-bulb-style pair searches between buckets of size 2^(0.0131n). With a pair-search exponent e per bucket, the hybrid time is about 0.2407 + 0.0131·e. This beats 0.2602282 only when e < 1.491, which with known pair-search reductions corresponds to a matrix-multiplication exponent ω below about 2.237. Since ω = 9/4 (OpenAI preprint, Nov 24, 2026), general matrix multiplication can never reach that threshold: at ω = 9/4 the hybrid gives 0.260345, just above the comparison point. With a partial filter first, the break-even rises to about e ≈ 1.56, but inside these buckets the valid pair barely stands out and known light-bulb methods reach only about 1.9 (see `NEGATIVE_RESULTS.md`). The bridge can only pay off through a pair search tailored to these sparse random buckets, or through structured sub-tensors of matrix multiplication whose asymptotic rank beats the 3/4 scaling.

**A negative result for one candidate tensor.** One tempting way to reach that threshold is a sub-pattern of matrix multiplication with better-than-expected asymptotic rank. We studied M7, the 2×2 matrix-multiplication tensor with one product removed, which would suffice if its asymptotic rank were below 4.266. Using Koszul flattenings, computed with exact modular arithmetic, we prove border-rank lower bounds of 6 for M7, 25 for M7⊗M7 and 104 for M7⊗M7⊗M7. A win would need at most 4, 18 and 77 respectively. So no power up to the third certifies the needed bound. The method reproduces the known bounds 6, 15 and 28 for 2×2, 3×3 and 4×4 matrix multiplication.

**A six-label point.** Re-optimising the base tree with six label sets per filter (Howgrave-Graham's filters are stated for any finite label set) gives 0.260209839070, 1.84·10⁻⁵ below the comparison point. It was found by Grok's K-label re-optimization of the nested-grouping idea, and re-costed independently three times, once in Esser's own evaluator (`new_point/`). It has not been checked outside this project. Eight labels gave no further gain (0.2602100). A full list of ideas that did not help is in `NEGATIVE_RESULTS.md`.

## 7. AI assistance and data availability

The author is not a professional mathematician. The computations, code and much of the text were produced with the help of AI assistants (Claude, by Anthropic, and Grok, by xAI), directed and checked by the author. All numerical claims are backed by files anyone can re-run: the nine witness files, the verification scripts, the C cross-check, and the Koszul-flattening code (`tensor/koszul.py`) and the six-label point with its check script (`new_point/`), all in this repository. We used Esser's public jointtrees library throughout and thank its author for making it available.

## References

- [HG26] N. Howgrave-Graham. Filtered merges make deeper representation trees pay: Subset Sum and Meet-LWE. IACR ePrint 2026/2802.
- A. Esser. *One Type Fits All: A General Analysis of Representation Trees for Subset Sum, LWE and Decoding*, 2026, with the jointtrees library.
- N. Howgrave-Graham, A. Joux. New generic algorithms for hard knapsacks. EUROCRYPT 2010.
- A. Becker, J.-S. Coron, A. Joux. Improved generic algorithms for hard knapsacks. EUROCRYPT 2011.
- X. Bonnetain, R. Bricout, A. Schrottenloher, Y. Shen. Improved classical and quantum algorithms for subset-sum. ASIACRYPT 2020.
- J. M. Landsberg, G. Ottaviani. New lower bounds for the border rank of matrix multiplication. Theory of Computing, 2015.
