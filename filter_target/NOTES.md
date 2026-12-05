> **Correction (Dec 5, 2026, see `VERIFY_JOIN5.md`):** the line "Join 5 alone is enough" below is true only as a statement about the *whole-tree re-optimised* model. Per-join dump shows joins 4, 5 and 6 are all tied at 0.2602098 in the baseline (9 terms), and a join-5 bonus on a frozen tree gains exactly 0. The re-optimisation lowers joins 4, 5, 6 together (each by 1.16e-4). Read "join 5 is the lever" as "join 5 is the cheapest single place to inject", not "join 5 is the only binding join".

# Target spec for a new filter below 0.2602098391

Run interrupted mid-batch2, but enough ladders finished to answer the question.
Baseline (re-tuned, no boost): T0 ≈ 0.2602098275.

## Model
At chosen joins, add Δ to bx and by (symmetric). Two cost models:
- **κ=0 (free):** a and list sizes free to re-optimize; Δ is "extra bucket info for free."
- **κ=0.5 (half-cost):** a rises by 0.5·Δ on each side (filter that reveals more also costs more).
Floor "aug" = L − bx ≥ 0 relaxed just enough to admit the boost. Scripts: `ladder.py`, `ksolve.py`, `ftmodel.py`. Env: `/workspace/subsetsum/jt5venv/bin/python`.

## Δ needed for a 10⁻⁴ time cut (free, κ=0)

| joins helped | smallest Δ that clears | resulting time | gain |
|---|---|---|---|
| 5 alone | 1×10⁻⁴ | 0.2600941 | 1.16×10⁻⁴ |
| 5+6 | 1×10⁻⁴ | 0.2600858 | 1.24×10⁻⁴ |
| 4+5 | 1×10⁻⁴ | 0.2600654 | 1.44×10⁻⁴ |
| 4+5+6 | 1×10⁻⁴ | 0.2600570 | 1.53×10⁻⁴ |
| 4 alone | never at ≤10⁻⁴ | best 0.2601815 at Δ=10⁻⁴ | 2.8×10⁻⁵ |
| 6 alone | never at ≤10⁻³ | best 0.2601327 at Δ=10⁻³ | 7.7×10⁻⁵ |

**Join 5 is the lever.** Helping join 5 alone with Δ = 10⁻⁴ already clears the target. Join 6 alone barely moves anything. Join 4 alone is weak.

## Costly filter (κ=0.5)
All three binding joins at Δ = 10⁻⁴ → T = 0.2601070, gain 1.03×10⁻⁴ (just clears).
Single-join and two-join κ=0.5 ladders were incomplete when interrupted; at Δ = 3×10⁻⁵ the best unfinished gains are ~2–3×10⁻⁵, so they would need Δ larger than 10⁻⁴. Treat "all three at Δ=10⁻⁴ under half-cost" as the conservative target.

## Compared with 3 → 6 labels
At the binding joins, six labels did **not** raise bx/by vs three. Join 5: Δbx ≈ −7×10⁻⁵. Join 4: bx dropped by 0.042 as the tree reshaped. The six-label win of ~1.84×10⁻⁵ came from rebalancing L and a across the tree, not from adding bucket info at the bottleneck. So a new filter that only adds Δ of bx at join 5 is a *different* move than "more labels." Rough scale: the free Δ = 10⁻⁴ we need for a 10⁻⁴ time cut is about 5× the six-label *time* win, delivered as local bucket info rather than global rebalance.

## Spec (one paragraph)
A new filter clears a meaningful 10⁻⁴ cut if, at join 5 alone, each list element reveals about 10⁻⁴ · n extra bits about its partner (free model), without growing the lists; under a half-cost model, the same Δ ≈ 10⁻⁴ must be delivered at joins 4, 5 and 6 together. Join 5 is the place to aim first. Anything that only speeds checking, or only helps join 6, will not clear this bar.

## Files
`jobs2.log`, `ladders/*.json`, `results_batch1/`, `margins.py`, `ladder.py`.
