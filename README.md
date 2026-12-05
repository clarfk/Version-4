# Subset-sum exponent results


Verified computations around the best-known times for random subset sum at density 1. None of these is a record unless stated.

## Result 1. Classical: 0.260209839070

Esser's depth-6 tree (digits −3..3, two parts) with six label sets per filter, instead of three. Time exponent **0.260209839070**, against a three-set re-cost of the same tree of **0.2602282365**. Esser's published record with his own filters is **0.26194694** (ePrint 2026/2997). This is **our verified result, not a record**. Whether six label sets are admissible under Howgrave-Graham–Joux style filters is the remaining caveat; the arithmetic checks do not settle it (see [`new_point/README.md`](new_point/README.md)).

Details, the memory-curve points, and how to check them: [`CLASSICAL.md`](CLASSICAL.md), [`new_point/`](new_point/), and the full write-up [`paper.md`](paper.md) ([PDF](paper.pdf)). The checking-vs-output test is in [`classical_open_problem.md`](classical_open_problem.md).

## Result 2. Quantum bridge (BBSS): ≈ 0.23522

A faster pair search inside BBSS's quantum algorithm improves the QRACM exponent from **0.2355004786** to about **0.23522** at preprocessing k^1.22. It helps exactly when the inner-search exponent satisfies e < 0.9694; our 0/1 filters reach e = 0.9345. Conditional on BBSS's heuristics and QRACM. **Not a record.**

Files and checks: [`quantum_bridge/`](quantum_bridge/).

## Result 3. Adams–Iglesias re-optimization, depth 5: 0.2082363

Re-optimizing the published Adams–Iglesias QRACM model lowers their **0.2099947** to **0.2082363** at tree depth 5 (alphabet −2..2, 3 labels). This is a **verified improvement within the Adams–Iglesias model with QRACM**, conditional on their unrefereed Assumptions 3.3–3.4. **Not a record.** Depth 6 was also run and is worse (best 0.2086538), so depth 5 is the sweet spot here. The 0.2082363 point passes an exact interval-arithmetic checker (630 strict inequalities) and was reproduced by an independent evaluator.

The earlier depth-4 re-optimization (0.209420541008162, confirmed three ways) is kept in [`adams_iglesias_reopt/`](adams_iglesias_reopt/); the depth-5 and depth-6 points, checkers and logs are in [`depth5_check/`](depth5_check/).

## Also

[`NEGATIVE_RESULTS.md`](NEGATIVE_RESULTS.md) lists the searches that did not lower the time, with numbers and who checked what.

[`classical_open_problem.md`](classical_open_problem.md) reports the checking-vs-output test (Dec 5, 2026): the six-label point is not output-limited, but bucketing ties checking, so lowering only checking leaves the time at 0.2602098391.
