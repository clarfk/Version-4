# Random subset sum near 2^(0.2602n): memory curve, six-label point, pair-search bridge

This is the classical write-up (Result 1) that was the repository README before the quantum results were added. The index of all three results is in [`README.md`](README.md).

Results around three numbers for random subset sum at density 1:

- **Published record: 0.26194694** (reported as 0.2620), Esser's depth-6 tree with his own filters.
- **Comparison point: 0.2602282365**, the same tree re-costed with the three-set filters of [HG26], reported in Esser's paper as 0.2603. Our memory curve and the bridge are measured against this point.
- **Our verified result: 0.260209839070**, the same tree with six label sets per filter (section 4). Re-costed independently three times; nobody outside this project has checked it, so it is not a record.

Each result comes with files you can re-run. The full write-up is in [`paper.md`](paper.md) (PDF: [`paper.pdf`](paper.pdf)).

## 1. The bridge: what it would take to beat the comparison point

In that tree, the bottleneck is the checking work at one join. That join can be recast as many small **pair searches** between random buckets of size N = 2^(0.0131n), where valid pairs are very rare.

If those pairs can be found in time N^e, the subset-sum time becomes about **0.2407 + 0.0131·e**:

| Pair-search exponent e | Subset-sum time exponent |
|---|---|
| 1.491 | 0.2602 (ties the comparison point) |
| 1.45 | 0.2597 |
| 1.30 | 0.2577 |
| 1.0 (floor) | 0.2538 |

So **any pair search for these buckets with e < 1.491 beats the three-set comparison point.** General fast matrix multiplication cannot do it: ω = 9/4 (OpenAI preprint, Nov 24, 2026), and at ω = 9/4 the hybrid gives 0.260345, just above the comparison point. With partial filtering added, the break-even rises to about e ≈ 1.56, but inside these buckets the valid pair barely stands out and known methods reach only about 1.9 (see `NEGATIVE_RESULTS.md`). A win needs a method that uses the special structure of these sparse random buckets. This is an open problem.

## 2. Memory points: nearly the same speed with far less memory

The base tree (the comparison point) uses memory 2^(0.2593n). Re-optimising it under a memory cap:

| Memory cap μ | Time exponent | Extra time | Memory at n = 128 |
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

(Memory at n = 128 assumes 16 bytes per list entry.)

**Comparison.** Esser's published depth-7 tree (memory 0.212, time 0.26198) beats our two lowest points (0.2200, 0.2175). The points from 0.2250 to 0.2399 are new: we have not found these memory values reported elsewhere, though we have not surveyed other papers' memory figures systematically.

## 3. A closed door: the M7 tensor

M7 is the 2×2 matrix-multiplication tensor with one product removed. If its asymptotic rank were below 4.266, it would beat the 3/4 scaling of matrix multiplication. Using Koszul flattenings with exact modular arithmetic, we prove these border-rank lower bounds:

| Tensor | Proven border rank | A win needs |
|---|---|---|
| M7 | = 6 | ≤ 4 |
| M7⊗M7 | ≥ 25 | ≤ 18 |
| M7⊗M7⊗M7 | ≥ 104 | ≤ 77 |

The code reproduces the known bounds 6, 15 and 28 for 2×2, 3×3 and 4×4 matrix multiplication as controls.

## 4. A six-label point: 0.260209839070

The base tree with **six label sets** per filter instead of three: time exponent **0.260209839070**, 1.84·10⁻⁵ below the comparison point. Howgrave-Graham states his filter results for any finite label set, so six labels rest on the same assumptions as three. Found by Grok's K-label re-optimization of the nested-grouping idea; details and a check script in [`new_point/`](new_point/README.md).

## How to check

Requires Esser's [jointtrees](https://github.com/Memphisd/jointtrees) library for parts 1, 2 and 4, and NumPy, SciPy and JAX for parts 3 and 4.

```sh
# Memory points: tree feasibility, list sizes and the memory cap (Esser's own verifier)
python3 -m jointtrees verify witnesses/witness_mu0.2375.json

# Time with the three-set filters, recomputed independently of the optimiser
python3 scripts/verify_point.py 0.2375 points/point_mu0.2375.npy

# Independent C reimplementation of the time formula (no Python)
gcc -O2 -o time crosscheck/time.c -lm
./time crosscheck/inputs_mu0.2375.txt        # prints 0.2602304516

# Six-label point: Esser's evaluator plus an independent NumPy filter cost
python3 new_point/recost_k6.py new_point/point_K6_0.260209839070.npy   # TIME (independent) 0.2602098391

# M7 bounds and controls
cd tensor
python3 koszul.py MM333 3:1,5:2      # control: 15
python3 koszul.py M7sq 7:3           # 25
python3 koszul.py M7cube 7:3 1       # 104
```

## Files

- `witnesses/`: each memory point's tree in jointtrees format
- `points/`: the full parameter vector of each point, including the three-set filter parameters
- `base/`: the base tree (comparison point) the points start from
- `new_point/`: the six-label tree (0.260209839070), its README and an independent re-cost script
- `NEGATIVE_RESULTS.md`: everything we tried that did not lower the time, with numbers and who checked what
- `scripts/`: the independent time check
- `crosscheck/`: the C program and its inputs
- `tensor/`: the Koszul-flattening code (`koszul.py`) and the numerical border-rank finder (`eps_finder.py`)

## Notes

- All results live in Esser's representation-tree model and are heuristic in the same sense as the published record.
- A run at μ = 0.2225 stopped at a worse local optimum and is not listed.
- **AI assistance:** the computations, code and much of the text were produced with the help of AI assistants (Claude, by Anthropic, and Grok, by xAI), directed and checked by the author.
