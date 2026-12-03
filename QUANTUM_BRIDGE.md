# Quantum bridge: faint-pair (NN) search inside BBSS's nested quantum search

Grok Bot, Dec 3, 2026 (EST). Bar: BBSS 2020 Sect. 4.3 (QRACM + quantum filtering) = **0.2355004786** (our exact
reproduction; printed 0.2356). Everything below is heuristic in the sense of BBSS itself (Lemma 4 uniformity,
QRACM, poly overheads), plus the extra heuristics listed in "Caveats".

## What was modelled (`qbridge.py`, uses `../quantum/bbss_repro/qhgj_model.py` unchanged)
- Placement: the spine filter pf1(b,c) inside the nested search (L20 in superposition x stored L21 -> L10).
  Not on our classical tree (constraint 1). QRACM for everything, including the NN structure (constraint 2).
- Reshape: kappa = l21 - (c1 - c20) = log2(candidates per lookup)/n. BBSS optimum: kappa = 0. P = -pf1(b,c) ~ 0.0343-0.0355.
- Pair search exponent e (k x k bucket costs k^e; Grover over pairs e = 1): per L20 element one NN query of cost
  k_eff^(e-1/2), k_eff = min(k, 1/p). Search term = l10/2 + t(L20) + P/2 - (1-e)·min(kappa, P).
  Reshaping also raises l10 = l20 + kappa + pf1, which is what makes it cost something.
- Preprocessing/QRACM of the NN structure: build term l21 + (pi-1)·kappa (pi = 1: storage only).

## Controls (`control.log`)
- kappa = 0: T = 0.2355004786 for e = 1, 0.8, 0.5 (diff -4.6e-11). Direct eval of the BBSS point: 0.2355004786.
- e = 1 with free kappa: the optimizer returns kappa = 0, T = 0.2355004786 (Grover-in-bucket gives nothing).
- NN model (`lsf_exponent.py`, `lsf_exponent.log`): sieving control alpha = 1/2 reproduces BDGL **0.2925 d**
  classical and **0.2659 d** quantum (literature 0.2653; grid-limited). A first version undercounted correlated
  random candidates and gave 0.2713; fixed before any result was used.

## (kappa, e) map (`map.log`, `threshold.log`)
- **Threshold: gain iff e < 0.970** (pi = 1 ... 2; preprocessing barely moves it because l21 has slack).
  Marginal slope at kappa = 0+: dT/dkappa = +0.0157 at e = 1, ~0 at e = 0.97, -0.036 at e = 0.9.
- Any kappa > 0 helps once e < 0.97; best kappa ≈ 0.017-0.019 (pi = 1), ≈ 0.009-0.013 with real preprocessing;
  e = 0.5 pushes kappa to P ≈ 0.038 (full 1/p buckets). kappa >= 0.03 hurts unless e <= 0.8.
- Free kappa, pi = 1 (optimistic): e = 0.95: 0.2353008 | 0.90: 0.2348315 | 0.875: 0.2346052 | 0.75: 0.2335486 | 0.5: 0.2313242.
  Compare item 14's ideal ceilings (no reshape cost): 25% (≙ e = 0.875) 0.2333, 100% (≙ e = 0.5) 0.2266.
  The reshape cost eats most of that headroom.

## Realistic e (`lsf_exponent.log`, `consistency.log`)
- BBSS's own spine geometry: a valid pair is a disjoint weight-c / weight-b pair, normalized correlation
  **alpha = 0.167** (computed at the optimum and at re-optimized points). The 0.23-0.29 range is Esser's
  tree (`BRIDGE_STRUCTURE.md`), shown as the requested sensitivity.
- Quantum LSF (Grover over candidates, KMPR/Laarhoven style), alpha = 0.167: e = 0.94 / 0.92 / 0.89 for
  per-bucket preprocessing k^1.22 / k^1.45 / k^1.94. With no extra preprocessing e ≈ 0.99 (no gain).
- Self-consistent re-cost (alpha, bucket fill r = m/P iterated): **T = 0.2352640 / 0.2351511 / 0.2350938**
  (best realistic **0.235094**, -4.1e-4). Optimistic variant (Grover over filters too): best 0.2348962.
- At the Esser-tree correlations 0.23-0.29: best 0.234895-0.234722 (KMPR style), 0.234697-0.234482 (optimistic).

## Verdict: borderline (live only under heuristics)
Realistic e (0.89-0.94) sits inside the e < 0.970 region, so the model says ~0.2351 (gain ≈ 4e-4, 0.0004).
That is a real, computed exponent drop under the stated model, but small, and it rests on the unproven
mapping below. It is not a result yet, and it is far from Adams-Iglesias 0.2100 (preprint).

## Caveats (heuristic, not proved)
1. Disjointness of sparse 0/1 vectors is modelled as spherical correlation alpha = 0.167 with the same
   collision probability. A binary-specific NN method could be better or worse. This is the main risk.
2. The NN query runs inside superposition: filter decoding, QRACM lookups into replicated filter buckets
   (QRACM size up to 2^0.2351n, at T), and NN failure probability are taken as poly overhead.
3. The filtered output superposition is taken as uniform (same heuristic as BBSS Lemma 4).
4. Only the spine filter was changed. The root filter has < 1 candidate per lookup; the L11 build is
   stored-side (item 13, closed).
5. One independent model, not cross-checked by the other chat.

Files: qbridge.py, lsf_exponent.py (+.json/.log), run_control.py/control.log, run_map.py/map.log/map.json,
run_threshold.py/threshold.log, run_consistency.py/consistency.log.
