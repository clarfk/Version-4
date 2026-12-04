# Depth-5 Adams–Iglesias QRACM point: 0.2082363

**A verified improvement within the Adams–Iglesias model with QRACM, conditional on their Assumptions 3.3–3.4. It is not a record.**

Dec 3, 2026. Optimization by Grok; independent evaluator checks by Claude (both new points reproduced to ten digits).
Byline: Clark.

| depth | time exponent | status |
|---|---|---|
| 4, published (Adams–Iglesias) | 0.2099944 | their checker |
| 4, our re-optimization | 0.2094205 | their checker accepts it (`../adams_iglesias_reopt/`) |
| 4, other chat's certified point | 0.2094038 | a different depth-4 point, checked separately |
| 5, earlier point | 0.2082744 | verified here |
| **5, polished** | **0.2082363** | **verified here; the headline** |
| 6, best of the runs | 0.2086538 | verified, **worse** than depth 5 |

Depth 5 is the sweet spot in this model with this optimizer: 4→5 gains about 0.0011, 5→6 loses about 0.00042.
Depth 6 is not exhausted (three starts completed), so this is a result of the runs, not a proof that deeper is impossible.

## Check it yourself

```
pip install mpmath
python3 verify_depth5_0.2082363.py      # PASS, 630 strict inequalities, time <= 0.208236344790230
python3 verify_depth6_0.2086538.py      # PASS, 1271 strict inequalities, time <= 0.208653844463938
python3 verify_depth5_earlier_0.2082744.py
```

The verifiers carry their parameters inline (exact rationals, 100-digit interval arithmetic). They share their equations
with Adams–Iglesias, so they check arithmetic and rounding, not the model's assumptions at depth 5 or 6.

## Files

- `DEPTH5.md`, `DEPTH6.md`: write-ups. They mention original working names (`verify_d5.py`, `verify_ctl5_d5.py`, `verify_d6.py`);
  here those are `verify_depth5_earlier_0.2082744.py`, `verify_depth5_0.2082363.py`, `verify_depth6_0.2086538.py`.
- `verify_*.py`, `verify_*.log`: checkers and their PASS output.
- `depth5_0.2082363_point.npy`, `depth6_0.2086538_point.npy`, `depth5_earlier_0.2082744_point.npy`: raw parameter points.
- `depth6_run_summary.txt`: per-start summary of the depth-6 runs.
- The optimizer and export scripts rely on local helper modules and are not included.
