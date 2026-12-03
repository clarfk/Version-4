# Subset-sum exponent results

Verified computations around the best-known times for random subset sum at density 1. None of these is a record unless stated.

## Result 1. Classical: 0.260209839070

Esser's depth-6 tree (digits −3..3, two parts) with six label sets per filter, instead of three. Time exponent **0.260209839070**, against a three-set re-cost of the same tree of **0.2602282365**. Esser's published record with his own filters is **0.26194694** (ePrint 2026/2997). This is **our verified result, not a record**.

Details, the memory-curve points, and how to check them: [`CLASSICAL.md`](CLASSICAL.md), [`new_point/`](new_point/), and the full write-up [`paper.md`](paper.md) ([PDF](paper.pdf)).

## Result 2. Quantum bridge (BBSS): ≈ 0.23522

A faster pair search inside BBSS's quantum algorithm improves the QRACM exponent from **0.2355004786** to about **0.23522** at preprocessing k^1.22. It helps exactly when the inner-search exponent satisfies e < 0.9694; our 0/1 filters reach e = 0.9345. Conditional on BBSS's heuristics and QRACM. **Not a record.**

Files and checks: [`quantum_bridge/`](quantum_bridge/).

## Result 3. Adams–Iglesias re-optimization: 0.209420541008162

Re-optimizing the published 3-label Adams–Iglesias QRACM model lowers their **0.2099947** to **0.209420541008162**. Same tree, same inequalities; only the parameter values change. Conditional on their unrefereed assumptions 3.3–3.5 and QRACM. Confirmed three ways (their checker with the new point, their original checker with only the numbers swapped, and an evaluator written from the paper).

Files and checks: [`adams_iglesias_reopt/`](adams_iglesias_reopt/).

## Also

[`NEGATIVE_RESULTS.md`](NEGATIVE_RESULTS.md) lists the searches that did not lower the time, with numbers and who checked what.
