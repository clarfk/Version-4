# DEPTH5: depth-5 Adams–Iglesias QRACM filtered tree (path 0-1-3-7-15-31, 63 nodes)

Grok, Dec 3, 2026. Scope below.
Model scope: A–I's QRACM setting (quantum computer with coherent reads of classical memory), alphabet {−2..2}, 3 filter
labels, 2 equal coordinate classes, rho = 1/3. Everything below is **conditional on A–I Assumptions 3.3–3.4** (see caveats).

## Verdict (plain)
**Depth 5 beats depth 4 in this model: 0.2082743713 vs 0.2094167033 (same-code depth-4 control), a drop of 0.00114.**
It is below the other chat's certified 0.2094038 and its uncertified 0.2093967 by about 0.0011. That is about 100x the
optimizer noise (~1e-5). Three different warm starts all land at 0.208274–0.208277. An independent exact-interval recompute
passes with every constraint positive. Scope it: "verified, within the A–I QRACM model with depth 5", not a record claim,
and the A–I premises were never proved for a depth-5 profile.

| run | exponent (model, 15 digits) | note |
|---|---|---|
| p0 certified depth 4 (certified3, verify_p0.py) | 0.209411614324 | reference |
| **control**: depth 4, same code `al7.py`, same alphabet/filters/K, from p0, 14 outer steps | **0.2094167033** | viol 1.9e-10; +5e-6 vs p0 = optimizer noise |
| **depth 5 `ss_a`** (self-similar warm start, frac 0.5, bh 0.12) | **0.20827437125160864** | viol 2.5e-10, gmin 2.0e-8 |
| depth 5 `ss_c` (start frac 0.7, bh 0.10, perturbed 2% seed 7) | 0.2082757442 | converged |
| depth 5 `ss_b` (start frac 0.3, bh 0.15) | 0.2082765542 | converged |

Gain vs control: 0.0011423. vs p0: 0.0011373. vs other chat 0.2094038: 0.0011294. vs 0.2093967: 0.0011223.
**The 0.0019 figure from IDEAS.md is a ceiling, not a prediction.** It was the "bottom-list builds cost only the list size"
bound in aimodel3. The real gain (0.0011) is about 60% of it.

## (1) Did A–I try depth 5? (paper, local `quantum/refs/ai.txt`; per steering I did not re-check beyond this)
- §5.1 defines the QRACM construction for **any fixed depth D**: "Use a binary tree of fixed depth D ... P = {0, 1, 3, ..., 2^D − 1}, b⋆ = 2^D − 1".
- §5.3 (proof of Thm 1.2) picks the profile "D = 4, alphabet {−1,0,1,2}, three filter labels, two equal coordinate classes. The implicit path is {0,1,3,7,15}."
  No sentence says depth 5 was tried or doesn't help. (Other chat also saw no sign of it.) Their classical result uses D = 7, QRAQM D = 9.
- Their Assumptions 3.3/3.4 are stated "for the specified construction", i.e. per profile, and the paper says survival/padding for it are unproved premises.
  So a depth-5 profile would need those premises re-argued; they are not implied by Thm 1.2.

## (2) Method
- `al7.py` = al6/al3 augmented-Lagrangian optimizer, generalized to DEPTH env; depth-5 design `base5` = roles {0,1,3,7,15: implicit-merge "I", 31: full-source leaf "F"}, all other nodes stored. Model code `aimodel3s.py` (role-based, any D, reproduces 0.209411614 at p0).
- Warm start `mk_init.py`: nodes 0..14 take p0's splits/filters/moduli; new internal nodes 15..30 copy their parent's split and filter rows;
  new moduli = frac × parent modulus; new common bottom height bh. **It is not an exact lift:** a near-trivial extra level is impossible in this model because all
  stored bottom lists share one height bh and each needs type-capacity (a degenerate right child has h ≈ 0). So the start is infeasible (initial value ~0.29–0.31) and the optimizer repairs it. Depth-4 control started from p0 itself.
- Same optimizer settings for all runs (L-BFGS-B, 14 outer AL steps, mu 1e4 → 1e11, margin 2e-8).

## Binding terms (ss_a)
Peak 0.2082743713 shared by 25 of 125 static terms within 2e-9, plus the implicit-preparation generator g0:
the path right-indexes at nodes **1 and 3** (`implicit right index 1/3`, top), stored merges' report/index terms (repc/repq/didx) at nodes 2, 4, 5, 6, 9, 12, 14, 19, 20, 25, 27, 29 ... , and g0 = 0.2082743713.
Not binding at the peak: root and node-7/15 filters (≈0; those are constant filters), the full-source build (rho·h31 = 0.1147).
Path: modulus child rates 0 → 0.6977 → 0.5447 → 0.3457 → 0.1378 → **0.0** (node 31 has modulus 0; full-source list = h31 = 0.3441, no conditions left). New common stored bottom height bh = 0.20758 (vs 0.20937 depth 4). Node lists: 1: 0.354, 3: 0.401, 7: 0.413, 15: 0.414, 31: 0.344 (implicit/generated).
Generator cumulative: G7 0.00054, G3 0.00724, G1 0.03142, G0 0.20827.

## Independent recompute and constraint margins
`verify_d5.py` (self-contained, rational-probability + 100-digit interval arithmetic, no optimizer/jax) is `certified3/verify_p0.py` with only node ranges changed (`export_d5.py` does the mechanical edits; 24 asserted replacements). Output (`verify_d5.log`):
```
PASS: QRACM exact probability laws and all finite resource inequalities
Time exponent upper bound: 0.208274371251626
Total-space exponent upper bound: 0.208274371054115
Implicit preparation upper bound: 0.208274371251626
Target exponent: 0.2082744   Target margin lower bound: 0.000000028748374545
Minimum positive margin lower bound: 0.000000003984949649
Checked strict inequalities: 630
```
Smallest margins: query incidence 0: 4.0e-9; type capacity 20/11/30/8 and source half-domain 55–57: ~2.0e-8 (the 2e-8 optimizer margin). All 630 > 0.
The model's own value (0.20827437125161) and the verifier's bound (0.208274371251626) agree to 1e-14. Caveat: the verifier shares its equations with A–I's, so it checks arithmetic and rounding, not the equations at depth 5.

## Point file for the other chat
`depth5_QRACM_A-2to2_K3_time0.2082744_point.npy` (4670 floats). Layout = `ai_bridge/aimodel2.Arch(A=(-2,-1,0,1,2), D=5, K=3)`:
for class c in 0,1 and node v in 0..30: `split` (conditional pair probabilities, grouped by parent sum) then `chan` (3 filter labels per pair); then 30 `child` moduli (nodes 1..30), `bh`, `t`, 6 unused. Roles: implicit path 0,1,3,7,15 merge, 31 full-source leaf (rho = 1/3), rest stored.
Easiest cross-check: `verify_d5.py` carries the exact rational parameters inline; or evaluate the .npy with their own model.

## Caveats
- Conditional on A–I Assumptions 3.3–3.4 for a depth-5 profile (not proved; the paper only gives D = 4).
- Constraint set is the A–I equations (9)–(15) generalized by node range, same as the depth-4 verifier. Not checked: anything the paper might need beyond them at depth 5.
- Depth 5 not exhausted: 3 starts only, 14 outer steps each; still drifting ~4e-9 per step. Depth 6+ untested (the model supports it: `DEPTH=6`, need a `base6` role dict) and would likely give a further drop, but unrun.
- Filters ended nonconstant at every internal node 0..30 per the export (tiny at deep nodes), the path nodes 0, 7, 15 are ≈0.

## Files
`al7.py`, `mk_init.py`, `export_d5.py`, `verify_d5.py`, `verify_d5.log`, `ss_a/b/c.log`, `ctl4_p0.log`, `init_ss*.npy`, `s7_*.npy` (raw optimizer points), the named point `.npy`.
