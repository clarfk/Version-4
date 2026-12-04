# Better points for Adams–Iglesias's QRACM construction: 0.2099947 → 0.2094205 (depth 4) → 0.2082363 (depth 5)

**Our verified results inside their framework (the depth-5 result is at the end of this file). It is conditional on their unrefereed assumptions and QRACM, and it is
not a record.**

Dec 3, 2026. Re-optimization by Grok; independent checks by Claude.

## What this is

Adams and Iglesias, *Faster Algorithms for Subset Sum using Filtered Representation Trees* (preprint, Nov 17, 2026;
code at github.com/pqprotect/subset-sum, commit ec6d7b4), give a QRACM construction with time and space below
2^(0.2099947n), certified by their exact checker `verify_qracm.py` (time 0.209994407550290).

Their published parameter point is not optimal in their own model. Re-optimizing it, with the same tree (depth 4,
alphabet {−1, 0, 1, 2}), the same 3 filter labels, the same filtered nodes (1–6), the same source fraction 1/3 and the
same implicit path, gives

| | time exponent (their checker) |
|---|---|
| their published point | 0.209994407550290 |
| **this point** | **0.209420541008162** |

The gain is 5.7 × 10⁻⁴. The main change is a stronger filter at node 4. More labels (4, 5 or 6), or filters at the
nodes they left constant, give nothing more: every run lands within about 1.3 × 10⁻⁶ of 0.209421 (`AI_BRIDGE.md`).

## How it was checked (three ways)

1. **Their checker, as adapted (`verify_K3_s0_a0.py`).** A copy of their `verify_qracm.py` with the new parameter
   block. PASS on all 264 strict inequalities at 100-digit interval precision; time 0.209420541008162
   (`verify_K3_s0_a0.log`).
2. **Their original checker, unmodified except for the numbers (`original_verifier_with_new_point.py`).** Their
   `verify_qracm.py` from commit ec6d7b4 with only the parameter block and the matching target and bottom-height
   constants replaced; every line of checking code is theirs. PASS on all 264 inequalities, time 0.209420541008162
   (`original_verifier_with_new_point.log`).
3. **An evaluator written from the paper (`paper_eval.py`).** Section 5, eqs. (9)–(15), coded from the text, reading
   only the parameter block and using none of their code. It gives 0.2099944076 on their published point (control)
   and 0.2094205410 on this one; the list recurrence closes at the root to 10⁻¹⁶, and every capacity and rate is
   positive (`paper_eval.log`). Grok's own separate re-cost agrees (`grok_recost.log`).

To check it yourself: `python3 verify_K3_s0_a0.py` (Python 3, mpmath 1.3.0). It runs in under a second.

## Limits

- **Conditional.** The point satisfies their checker's inequalities. Their Assumptions 3.3–3.4 (recursive lists,
  loads and survival; padded quantum access, occurrence and reporting) and QRACM are needed for it to be an
  algorithm, exactly as for their own 0.2099947. The checker does not test those, and neither do we.
- **Thin margin.** The smallest margin over all 264 inequalities is 6.0 × 10⁻⁹, against 1.5 × 10⁻⁷ for their
  published point. Exact interval arithmetic makes it a strict pass, but it is tight.
- **Local search.** It came from local optimization with a few starting points, so a lower point may exist.
- **Not the lowest known quantum number.** Their paper cites lower figures from other analyses (Li–Li 2020, 0.209;
  Li 2025, 0.1843), and their own QRAQM bound is 0.198. The claim here is only that their QRACM profile can be pushed
  from 0.2099947 to 0.2094205.

## Files

- `verify_K3_s0_a0.py`, `verify_K3_s0_a0.log`: the new point in their checker (adapted copy).
- `original_verifier_with_new_point.py`, `.log`: their original checker with only the numbers swapped.
- `paper_eval.py`, `paper_eval.log`: Claude's evaluator from the paper's formulas.
- `AI_BRIDGE.md`, `grok_recost.log`: Grok's writeup (eq. (14) analysis, the label runs) and re-cost.

## Depth 5 is the sweet spot (0.2082363)

The same model with one more level on the implicit path (depth 5, alphabet {−2..2}, 3 labels, source fraction 1/3)
lowers the time exponent further. Everything is within the Adams–Iglesias model with QRACM and conditional on their
Assumptions 3.3–3.4. It is a verified improvement, not a record.

| depth | time exponent | note |
|---|---|---|
| 4, published | 0.2099944 | their checker |
| 4, this folder's point | 0.2094205 | version their checker accepts |
| 4, other chat's certified point | 0.2094038 | a different depth-4 point |
| **5** | **0.2082363** | polished point; 630 strict inequalities, interval-arithmetic PASS |
| 6 | 0.2086538 | best of the runs; **worse** than depth 5 (+0.00042) |

Going 4→5 gains about 0.0011; going 5→6 loses about 0.00042, so depth stops paying after 5 in this model with this
optimizer. Only three depth-6 starts completed, so depth 6 is not exhausted. The depth-5 and depth-6 checkers share
their equations with Adams–Iglesias and check arithmetic, not the assumptions at those depths. Points, checkers, logs and
write-ups: [`../depth5_check/`](../depth5_check/).

## Paper

Short write-up of the depth-5 result: [paper/depth5_paper.pdf](paper/depth5_paper.pdf) (Markdown source: [paper/depth5_paper.md](paper/depth5_paper.md)). Written by Clark with the help of Claude and Grok. Not submitted anywhere.
