# DEPTH6: depth-6 test of the Adams–Iglesias QRACM filtered tree (path 0-1-3-7-15-31-63, 127 nodes)

Grok, Dec 3, 2026. Scope below.
Scope: A–I QRACM model, alphabet {−2..2}, K=3 filter labels, 2 equal coordinate classes, rho=1/3 (same as depth 5).
Everything below is **conditional on A–I Assumptions 3.3–3.4**, which are unproved for any profile beyond what the paper argues (D=4).

## Verdict (plain)
**Depth 6 did not beat depth 5. The sweet spot in this model, with this optimizer, is depth 5.**
Best depth-6 point: **0.20865384446426755**, which is **+0.0004175 worse** than the same-code depth-5 control
(**0.20823634479010059**) and +0.0003795 worse than the earlier d5 point 0.20827437125160864. The gap is far
outside the ~1e-5 optimizer noise, so this is not a close call.

## Numbers
| exponent | what |
|---|---|
| 0.2099944 | published A–I QRACM (depth 4) |
| 0.2094038 / 0.2093967 | other chat's certified / wide depth-4 |
| 0.20827437125160864 | earlier d5 (`d5/`, verify PASS, 630 checks) |
| **0.20823634479010059** | **depth-5 control, same code `al8.py`, warm start = earlier d5 best, 14 outer steps** (verify PASS, 630 checks) |
| **0.20865384446426755** | **best depth 6 (`d6_dr`)** (verify PASS, 1271 checks) |

The depth-5 control itself drops a further 3.80e-5 below 0.2082743713 (the earlier run was still drifting ~4e-9/step; a longer
re-run found a slightly better basin). So the polished depth-5 number is **0.2082363448** (interval-arithmetic upper bound
0.208236344790230, 630 strict inequalities, min margin 4.4e-9). It has not been cross-checked by the other chat's evaluator.

## Starts (all `al8.py`, L-BFGS-B AL, planned 14 outer steps, mu 1e4→1e11, margin 2e-8, same as d5)
Warm start `mk_init6.py`: nodes 0..30 copy a depth-5 point; new internal nodes 31..62 copy their parent's split/filter rows;
new moduli = frac × parent modulus; common bottom height bh; optional floor on the modulus of node 31 (`pathfix`).
Not an exact lift (infeasible start ~0.33, optimizer repairs).
| run | start (frac, bh, node-31 modulus floor) | source point | result |
|---|---|---|---|
| ctl5 (depth-5 control) | earlier d5 best, 14 outer steps | `d5/` 0.2082744 point | **0.20823634479010059** (valid; viol 3.6e-10, gmin 2.0e-8) |
| d6_a | 0.5, 0.12, none | earlier d5 | killed during first compile (box memory when several d6 runs shared it); no point |
| d6_b | 0.3, 0.15, none | earlier d5 | killed early to free memory; no point |
| d6_c | 0.7, 0.10, none | earlier d5 | 0.20880217476040783 (14 steps, valid; viol 3.3e-10, gmin 2.0e-8) |
| d6_d | 0.5, 0.12, 0.06 | earlier d5 | 0.20872918378701022 (14 steps, valid; viol 2.1e-10, gmin 2.0e-8) |
| **d6_dr** | restart of `s8_d6_d.npy`, 14 more steps | d6_d | **0.20865384446426755** (valid; viol 3.4e-10, gmin 2.0e-8) |
| d6_e | 0.5, 0.12, 0.06 | ctl5 point | stopped at outer 10 of 14: 0.20882557898708082 (gmin 1.9e-8, still valid but worse) |
| d6_f | 0.4, 0.18, 0.06 | ctl5 point | stopped at outer 4: 0.20880705343985762 (not yet feasible: gmin −4.6e-6) |

The d6_d → d6_dr restart improved by 7.5e-5, then flattened (last steps moved ~1e-9). Still 0.00042 above depth 5.
Early stops: only runs clearly above 0.20865 and not heading under it were killed. Only three starts completed
(c, d, d-restart), so depth 6 is not exhausted; a longer or better-designed warm start could still beat 0.20865.
Nothing seen gets near 0.20824.

## Binding terms (d6_dr, peak 0.2086538445)
47 of 538 static terms are within 1e-6 of the peak, 106 within 1e-3: the same "level bathtub" as depth 4/5.
Tied terms: path right-indexes `iridx 1, iridx 3`; stored-merge terms `repq 2,4,5,6`; `repc 2,4,5,6,9,11–14,16,19–30,43,47–50,52,53,55–58,60,61`; `didx 2,4,5,6,26,30`.
Implicit-path generator g0 = 0.2086538434 also at the peak. Path modulus: 1 → 0.6858 → 0.5277 → 0.3258 → 0.1177 → 0.0491 → 0.0 (node 63).
Path lists: 0.3573, 0.4032, 0.4136, 0.4142, 0.4145, then node 63 full-source list 0.322. Common stored bottom height bh = 0.141711 (depth 5 control: 0.207560).
Generators: G15 0.00018, G7 0.00053, G3 0.00667, G1 0.03001, G0 0.20865. Interpretation: the extra level pushes bh far down (0.2076 → 0.1417),
which makes the many stored bottom lists (64) too small for their representation/capacity constraints, so the stored-merge `repc`/`repq`/`didx` terms in the upper tree stay tied at the peak instead of relaxing.
(This is a reading of the tie pattern, not a proof.)

## Independent recompute and constraint margins
`verify_d6.py` is `certified3/verify_p0.py` with only node ranges changed (`export_d6.py` does the mechanical edits; 24 asserted replacements):
rational probabilities + 100-digit interval arithmetic, no optimizer/jax. Output (`verify_d6.log`):
```
PASS: QRACM exact probability laws and all finite resource inequalities
Interval precision: 100 decimal digits
Time exponent upper bound: 0.208653844463938
Total-space exponent upper bound: 0.208653844463938
Implicit preparation upper bound: 0.208653843440356
Target exponent: 0.2086539
Target margin lower bound: 0.000000055536062125
Minimum positive margin lower bound: 0.000000004600969168
Checked strict inequalities: 1271
```
The model's own value (0.20865384446426755) and the verifier's bound (0.208653844463938) agree to ~3e-16.

Depth-5 control verifier `verify_ctl5_d5.py` (`verify_ctl5.log`):
```
PASS: QRACM exact probability laws and all finite resource inequalities
Time exponent upper bound: 0.208236344790230
Total-space exponent upper bound: 0.208236344393890
Implicit preparation upper bound: 0.208236344790230
Target exponent: 0.2082364
Target margin lower bound: 0.000000055209770904
Minimum positive margin lower bound: 0.000000004395039722
Checked strict inequalities: 630
```
The model's 0.20823634479010059 and the verifier's 0.208236344790230 agree to ~1e-16.

Caveat: both verifiers share their equations with A–I, so they check arithmetic and rounding, not the equations at depth 5 or 6.
They were not cross-checked by the other chat's evaluator (not needed for depth 6: it is not an improvement).

## Caveats
- Conditional on A–I Assumptions 3.3–3.4 (survival, list distribution/padding, coherent access), unproved for D>4. This applies equally to the depth-5 numbers.
- Search is local from depth-5 warm starts; depth 6 may have better basins we did not find (only three completed starts, 14 outer steps each, plus one restart).
- Role design `base6`: implicit path {0,1,3,7,15,31} merges, node 63 full-source leaf, everything else stored. Other role layouts untested.
- Depth 7+ not run; the trend (depth 4 → 5: −0.0011, 5 → 6: +0.00042) suggests depth stops paying after 5.

## Files

In this folder: `verify_depth5_0.2082363.py/.log`, `verify_depth6_0.2086538.py/.log`, `verify_depth5_earlier_0.2082744.py/.log`,
point files `depth5_0.2082363_point.npy`, `depth6_0.2086538_point.npy`, `depth5_earlier_0.2082744_point.npy`
(layout `Arch(A=(-2..2), D, K=3)`; 9567 floats for depth 6), and `depth6_run_summary.txt`.
The optimizer and the export scripts depend on local helper modules and are not included; the verifiers are self-contained (rational probabilities, 100-digit interval arithmetic).
