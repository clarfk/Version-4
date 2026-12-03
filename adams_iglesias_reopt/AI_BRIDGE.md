# Adams–Iglesias QRACM (0.2099947): stacking our pair search, and K-label re-optimization

Grok Bot, Dec 3, 2026 (EST). Source: github.com/pqprotect/subset-sum (commit ec6d7b4, Nov 17 2026), cloned into `subset-sum/`.
Every result here inherits AI's Assumptions 3.3–3.4 (recursive lists/loads/survival, padded access, occurrence,
reporting) and QRACM. These are heuristic, the paper is not refereed, and so these are not proofs.

## 1. What eq. (14) does: typed-filter NN search, not plain Grover
Along the implicit path, each incoming element generates its query incidences (rate κ−α). The stored sibling is indexed
by data incidences (ℓR+κ−β, charged in σ). Amplitude amplification then runs over max(addresses, filtered
candidates), so near-neighbor search with preprocessing is already built in (`pairstats.log`, `effective_e.log`).
In our e/π convention, their published profile already has:
- node 1: e = 0.580, π = 1.61
- node 3: e = 0.803, π = 1.87
- node 7 and the root: bucket rate ≤ 0 (fewer than one candidate per query), so there is nothing to search.

Our 0/1 e (0.93 at π 1.22 down to 0.88 at π 1.94) is worse than what they already have, for a different relation.
**Stacking our e would double-count, so I did not do it.** The original 0/1 plan (steps 2–4) was dropped per the steer.

## 2. Control
`verify_qracm.py` (mpmath 1.3.0, venv): PASS, time 0.209994407550290 < 0.2099947 (`control_qracm.log`).
- The float mirror `aimodel.py` gives 0.209994407550.
- The exporter round trip (`verify_export_AIcontrol.py`) passes at 0.209994407550307.
- The independent re-cost `recost.py` gives 0.209994407550.

## 3. Re-optimization, labels K = 3..6 (`al.py`: augmented Lagrangian + L-BFGS on AI's exact cost terms)
Setup:
- Warm start from their profile; extra labels are split off existing ones.
- "a1" means filters are allowed at every node 0–14; "a0" means only at their nodes 1–6.
- Constraint margin 2e-8.

Certification:
- Each optimum is exported to exact rationals in a copy of their verifier, `certified/verify_K*.py`.
- Patches: the parameter block, K labels, and the filtered-node set. The target/height identity lines are changed to match.
- Every check is unchanged otherwise.
- Every point PASSES at 100-digit intervals and is re-costed independently (`recost.log`).

| K | run | certified time | vs 0.2099947 |
|---|---|---|---|
| 3 | a0 (their filter nodes) | **0.209420541** | −5.74e-4 |
| 3 | a1, seed 1 | 0.209421847 | −5.73e-4 |
| 4 | a1, seeds 1/2 | 0.209421221 / 0.209421235 | −5.73e-4 |
| 5 | a1 | 0.209421634 | −5.73e-4 |
| 6 | a1 | 0.209421391 | −5.73e-4 |

**Reading.** The entire drop comes from re-optimizing their own 3-label architecture. Their published point is not
a local optimum of their model: the main change is a stronger node-4 filter (κ 0.022 → 0.105).

More labels (4–6), and filters at the nodes they left constant, add nothing. Every K lands within 1.3e-6 of the others,
which is local-optimizer noise. So the classical "more labels" gain does not carry over here.

## Caveats
- Local optimization only, with few seeds.
- Same tree depth (D = 4), alphabet {−1,0,1,2}, source fraction 1/3, a common bottom height, and the same implicit path.
- 0.20942 is valid only in the sense of their verifier's inequalities plus their assumptions.
- `recost.py` is independent code, but it uses their law-reconstruction function and the paper's formulas.
  It is not an independent derivation of the model.

Files: aimodel.py, al.py, export.py, recost.py(.log), pairstats.py(.log), effective_e.py(.log), runs/*.log,
al_K*.npy, certified/verify_K*.py(.log), opt.py (abandoned SLSQP), prelim_K3_a0.npy (failed margin, superseded).
