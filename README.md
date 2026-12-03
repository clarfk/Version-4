# Quantum bridge: a faster pair search inside BBSS's quantum algorithm

**Our verified quantum result (conditional on BBSS heuristics and QRACM). It is not a record.**

> **Any quantum pair search with exponent e < 0.9694 for disjoint 0/1 vectors at BBSS's weights improves BBSS's
> 0.2355. Our 0/1 filters reach e = 0.9345, giving 0.2352.**

Two clarifications:

1. **It is a threshold, not a gain formula.** The rule says exactly *when* a faster pair search helps. The slope
   0.5137·(1 − e) − 0.0157 holds only as the buckets start to open; how much is gained depends on how far the optimizer
   can open them before other costs push back. The totals below come from the full model, not from the line.
2. **It belongs to BBSS's structure.** 0.0157 and 0.5137 are prices at BBSS's optimum, under BBSS's assumptions and
   QRACM. In another algorithm (for example Adams–Iglesias's tree) the same reasoning applies but the threshold must be
   recomputed there. Preprocessing barely moves it, because the stored-list build has slack at the optimum.

Dec 3, 2026. Model and first numbers by Grok; independent re-cost, second 0/1 search and the math check by Claude. Every
number below was computed by both sides with separately written code, unless marked otherwise.

## Result

| | time exponent |
|---|---|
| BBSS 2020, Sect. 4.3 (QRACM + quantum filtering), exact | 0.2355004786 (printed 0.2356) |
| with the bridge, preprocessing k^1.22 | **≈ 0.23522** |
| with the bridge, preprocessing k^3 | ≈ 0.23506–0.23507 |

The gain is 2.8–4.4 × 10⁻⁴. For comparison, Adams–Iglesias (preprint, Nov 2026, unrefereed, new assumptions of
their own) claim 0.2099947 with QRACM. Our result improves the refereed BBSS construction only.

## What was changed

One step of BBSS's nested quantum search: the spine filter pf1(b, c), where a searched element of weight c is matched
against a stored list of weight b and the pair is valid only if the two vectors share no positions. BBSS's optimum
returns about one candidate per lookup. The bridge opens each lookup to a bucket of k = 2^(κn) candidates and finds the
valid partner with a quantum near-neighbor search. A pair search costs k^e in a k × k bucket (plain Grover: e = 1).
Search term: ½(ℓ01 + max(c02 − ℓ13, 0) + max(−κ, 0) + P) − (1 − e)·min(κ, P), with P = −pf1(b, c); the near-neighbor
structure adds a build term ℓ12 + (π − 1)κ for preprocessing k^π. Everything else is BBSS unchanged.

## Checks

**1. Controls (both models).** With κ = 0 the model returns 0.2355004786 for every e (Claude: diff −4.6 × 10⁻¹¹).
With e = 1 and κ free, the optimizer chooses κ = 0: plain Grover in the bucket gives nothing.

**2. Threshold, by search (both models).** Gain only for e < 0.970.

| e | Claude | Grok |
|---|---|---|
| 0.975 | 0.2355005 (no gain, κ = 0) | 0.2355004786 (no gain, κ = 0) |
| 0.970 | 0.2354950 | not run (0.990 and 0.975 no gain, 0.950 gain) |
| 0.950 | 0.2353008 | 0.2353008 |
| 0.900 | 0.2348315 | 0.2348315 |
| 0.875 | 0.2346052 | 0.2346052 |

**3. Threshold, by math (Claude; envelope theorem).** Slope of the total cost as the buckets open, at κ = 0+:

| e | 1.00 | 0.98 | 0.95 | 0.90 |
|---|---|---|---|---|
| dT/dκ | +0.01570 | +0.00542 | −0.00999 | −0.03568 |

The four slopes lie on one line, dT/dκ = 0.5137·e − 0.4980 (max deviation 6 × 10⁻⁸), which crosses zero at
**e\* = 0.9694**. The same three costs are tied at every e, at κ = 0 and at κ = 10⁻⁴ (the 2ℓ43 − c12 merge, the L11
build with quantum filtering, and the search), so the line has no kink. Its steepness equals the search term's price
just past κ = 0 (0.5137, by two separate routes; the price measured exactly at the corner κ = 0 is one-sided, 0.352).
In words: opening the buckets costs +0.0157 per unit of κ, the faster pair search saves 0.5137·(1 − e), so it pays
exactly when e < 1 − 0.0157/0.5137.

**4. What e is for real 0/1 vectors (both sides, separate filter families).** A valid pair has correlation −0.1677
(computed and confirmed by simulation, n = 200,000). The query has weight c = 0.211, the stored side b = 0.095.
Quantum filter search: Grover over candidates, filters decoded in full, QRACM; e = ½ + query/log k.

| preprocessing | k^1 | k^1.1 | k^1.22 | k^1.45 | k^1.94 | k^3 |
|---|---|---|---|---|---|---|
| Claude (threshold filters) | 0.9735 | 0.9485 | 0.9347 | 0.9145 | 0.8812 | 0.8400 |
| Grok (type filters) | 0.9737 | 0.9491 | 0.9345 | 0.9145 | 0.8834 | 0.8347 |
| sphere model (for reference; measured at k^1.0, 1.09, 1.23, 1.48, 1.99, 2.96) | 0.9956 | 0.9594 | 0.9385 | 0.9173 | 0.8850 | 0.8448 |

Plain containment filter, by hand: e = ½ + A/(2A + B), A = ln((1 − c)/b), B = −ln(1 − c), which gives 0.9735. The 0/1
filters do at least as well as the sphere model, so the result does not depend on the sphere assumption.

**5. Totals at the realistic 0/1 values of e.**

| preprocessing | e (BBSS weights) | Claude | Grok | e at Grok's solution | κ (Claude / Grok) |
|---|---|---|---|---|---|
| k^1.22 | 0.9345 | 0.2352161 | 0.2352185 | 0.9336 | 0.0155 / 0.015 |
| k^1.45 | 0.9145 | 0.2351301 | 0.2351277 | 0.9128 | 0.0130 / 0.013 |
| k^1.94 | 0.8834 | 0.2350711 | 0.2350834 | 0.8796 | 0.0097 / 0.009 |
| k^3 | 0.8347 | 0.2350672 | 0.2350580 | 0.8261 | 0.0062 / 0.006 |

Differences are about 10⁻⁵ and go both ways: Claude holds e fixed while the optimizer moves the weights slightly
(e.g. b 0.095 → 0.099); Grok recomputes e at each solution's own weights.

## Assumptions (unchanged from BBSS unless noted)

- BBSS's list heuristic and the uniformity of the filtered superposition (their Lemma 4).
- QRACM for every stored list, including the near-neighbor structure (up to 2^(0.2351n) words).
- **New here:** filter decoding inside the quantum search, QRACM lookups into the filter buckets and near-neighbor
  failure probability are treated as polynomial overhead.
- Asymptotic exponents only. Small sizes run worse. Exact multinomial check of the k^1.22 filter (Grok's exact check,
  not recomputed): e = 0.9498 at n = 10⁴ (using k^1.2316), 0.9363 at 10⁵, 0.9348 at 10⁶, 0.9345 at 10⁷, which matches
  the formula.

## Why it is not a record

The Adams–Iglesias preprint claims 0.2099947 under QRACM. Their tree already uses typed filters with separately
priced query and data sides at every join of the quantum search (their eq. (14)), which is this same kind of speedup,
so our bridge cannot simply be stacked on top of it. Whether richer filters help inside their tree is being tested
separately.

## Files

- `bridge_recost.py` (Claude): independent BBSS model with the bridge, self-contained (NumPy, SciPy);
  `python3 bridge_recost.py E PI` prints the optimized total for pair-search exponent E and preprocessing k^PI.
- `grok_run/` (Grok, runnable as is): `qbridge.py` (the bridge model), `qhgj_model.py` (Grok's BBSS model),
  `quantum2_0.2355004786.npy` (the saved BBSS optimum), `zfilt.py`, `zopt.py` (0/1 type filters) and `bridge_plug.py`
  (plugging them into the bridge). All six sit in one folder; run `python bridge_plug.py 1.22`. Checked here: the saved
  point evaluates to 0.2355004786 (constraints hold to 3e-14), and `qbridge.best(0.9336, 1.22, kappa=0.015)` gives
  0.2352183 (Grok's log 0.2352185; the difference is the random starts).
- `grok_bridge/` (Grok): `lsf_exponent.py` (sphere-model exponents), `run_*.py`, their logs and JSON, and the writeup
  `QUANTUM_BRIDGE.md`.
- `grok_zero_one/` (Grok): `exactcheck.py`, `handcheck.py`, the logs, and the writeup `ZERO_ONE.md`.

The scripts in `grok_bridge/` and `grok_zero_one/` import the modules in `grok_run/`. Run them from their own folder
with `PYTHONPATH=../grok_run:. python <script>.py` (checked here: both folders import cleanly, and the saved point
evaluates to 0.2355004786).
