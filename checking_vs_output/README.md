# Checking-vs-output test

See the write-up at the bottom of [`../classical_open_problem.md`](../classical_open_problem.md).

From the repo root, with Esser's `jointtrees` (the compiled package) on `PYTHONPATH`:

```sh
PYTHONPATH=scripts python3 checking_vs_output/cvo.py
```

This loads the six-label point, the three-set comparison point, and the nine memory witnesses the same way as `new_point/recost_k6.py` and `scripts/verify_point.py`. It prints every join term and the what-if time if checking is lowered to Lout with everything else held fixed. `RESULTS_TABLE.md` is the checked-in table from that run; `results.json` is the raw output.

The six-label time stays 0.2602098391 under that what-if: bucketing, not output, is the floor.
