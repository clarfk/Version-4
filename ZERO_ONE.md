# Do 0/1-specific filters beat e = 0.970 for disjoint pairs at BBSS weights?

Grok Bot, Dec 3, 2026 (EST). Checks the main caveat of `../quantum_bridge/QUANTUM_BRIDGE.md`: there, disjointness was
modelled as spherical correlation 0.167 in an effective dimension. Here everything is in the real 0/1 setting.

## Setup (confirmed from `../quantum/bbss_repro/qhgj_model.py`)
- Query (superposition list L20): weight **c = 0.21137**. Stored (L21, QRACM): weight **b = 0.09466** (BBSS optimum).
  Valid pair: disjoint supports; P = -log2 Pr[disjoint]/n = 0.034296 (= -pf1(b,c)), correlation -0.1674.
- Bucket: k = 2^(kappa n) uniformly random weight-b vectors. e = 1/2 + Q/kappa (Grover over the k left elements times
  one quantum filter query Q). Per-bucket preprocessing/QRACM k^pi. Same accounting as `lsf_exponent.py`:
  q_cand (realistic) Q = max(decode, candidates/2); q_all (optimistic, Grover over filters too) Q = max(decode, cand)/2.

## Math (`zfilt.py`)
General filter family: u in [K]^n of fixed type; x passes iff joint type(x,u) = tau, y passes iff type(y,u) = sigma.
Method of types, exact exponents: p_q = 2^-nI(X;U), p_s = 2^-nI(Y;U), p_both = 2^-n min I(XY;U) over couplings with
the valid (x,y) marginal (we optimise over the coupling rho, so every reported value is achievable, i.e. conservative).
Random candidates: p_rand = p_q * p_s exactly (y' uniform, independent of x and u). LSF with N = 1/p_both filters:
decode = Ib - Iq, cand = kappa + Ib - Iq - Is, pi = 1 + (Ib - Is)/kappa.
This family contains plain containment (K=2), Chosen-Path-style asymmetric containment, complement filters
(x avoids S, y hits S at rate t) and mixed weight-type filters. Sanity: Ib >= max(Iq, Is) asserted at every optimum.

## Controls / hand checks
- Plain containment (S inside y, x avoids S), `control.log`, `handcheck.log`: with the TRUE sides (query = weight c)
  **e = 0.9737**, pi = 1 (hand: Is = 0.018050, Iq = 0.001804, dec = cand/2 = 0.016246 -> e = 0.9737; exact
  lgamma binomials at n = 1e5..1e6 agree to 6 digits; Monte Carlo n = 400 matches p_q, p_s, and p_both = p_s <= p_q).
- **The other chat's 0.983 is reproduced only with the sides swapped** (query = weight b): e = 0.9836. With the
  correct sides the plain filter is 0.9737, still just above 0.970.
- Optimal pi = 1.22 filter checked with exact multinomials (`exactcheck.log`): n = 1e7 gives e = 0.9345, pi = 1.2200,
  identical to the formula (n = 1e4 gives 0.950: finite size is worse, as seen before).

## e vs pi (true sides, `scan2_true_*.log`; e is nearly kappa-independent, r = kappa/P = 1 and 0.44 agree to 1e-3)
| pi | 1.00 | 1.10 | 1.22 | 1.45 | 1.94 | 3.00 |
|---|---|---|---|---|---|---|
| 0/1 type filter, q_cand | 0.9737 | 0.9491 | 0.9345 | 0.9145 | 0.8834 | 0.8347 |
| 0/1 type filter, q_all | 0.9504 | 0.9213 | 0.9040 | 0.8808 | 0.8463 | 0.7952 |
| sphere model (`lsf_exponent.log`, q_cand) | 0.9956 | 0.9594 | 0.9385 | 0.9173 | 0.8850 | 0.8448 |
| Gaussian filters on the real 0/1 vectors (`sphere_embedded.log`, q_cand) | 0.9936 | 0.9589 | 0.9421 | 0.9219 | 0.8942 | 0.8557 |
K = 2 labels already saturates (K = 3, 4, 6 give the same to 4 digits). The optimal filter is a random subset u
(density 0.087) with |u cap x| forced LOW (2.5% of x) and |u cap y| forced HIGH (25% of y): a tilted mix of
containment and complement filters. Swapped sides (wrong for BBSS) give 0.9836/0.9385/0.9139/0.8740.

## Plugged into qbridge.py (unchanged), fixed-kappa scans, e recomputed at the solution's own (b,c) (`bridge_*.log`)
| pi cap | best T (q_cand, realistic) | kappa | best T (q_all, optimistic) |
|---|---|---|---|
| 1.00 | no gain (0.2355005, kappa = 0) | - | 0.2353171 |
| 1.10 | 0.2353218 | 0.016 | 0.2350887 |
| 1.22 | 0.2352185 | 0.015 | 0.2350111 |
| 1.45 | 0.2351277 | 0.013 | 0.2349305 |
| 1.94 | 0.2350834 | 0.009 | 0.2349664 |
| 3.00 | **0.2350580** | 0.006 | **0.2349243** |
Sphere-model figures for comparison (QUANTUM_BRIDGE.md): 0.2352640 / 0.2351511 / 0.2350938 at pi 1.22/1.45/1.94.
All points pass qhgj_model.violation < 1e-9. kappa grid step 0.001 near the optimum; costs rise sharply past it
(preprocessing term l21 + (pi-1) kappa binds).

## Verdict
The gain **survives without the sphere assumption**: exact 0/1 filters give e below 0.970 as soon as pi > 1 (e = 0.949
at pi = 1.1), slightly better than the sphere model at every pi, and the bridge total is 0.23522-0.23506 (realistic),
down to 0.23492 (optimistic), vs 0.2355005. Gain stays ~2-4.5e-4. Still heuristic: BBSS Lemma-4 uniformity, QRACM,
filter decoding inside superposition and NN failure as poly overhead (caveats 2-4 of QUANTUM_BRIDGE.md) are unchanged.
Not a record (Adams-Iglesias preprint 0.2100). Needs the other chat's independent re-cost.
Note: bridge_refine_cap1.22/1.45.json hold the second refine pass (kappa 0.016-0.019 / 0.014-0.016); the first pass is in bridge_refine_cap*.log.
