# QRAQM re-optimisation — corrected pause point

## What actually stands (tested against their exact code)
- Published point confirmed: time 0.197999800086565, min slack 7.45414058e-9
- R_full.npy @ their exact features reproduces every slack
- A_inv.npy matches exact reconstruct_masses to ~4e-14 (published and perturbed)
- Float entropy and conditional_information match exact values when given the same laws
- Diagnostic (from exact verifier):
  - level-2 and level-3 family terms are tied
  - walk charge is binding
  - filters move d2, q2, r2 by ~1e-4

## What does not exist yet
- A real features(x) that computes from free-mass logs + filter logits
  The current function ignores its input and returns published_features.npy
- Therefore none of the earlier "passed" checks or multi-start results
  that went through that function count

## Rule
A candidate counts only if original verify_qraqm.py passes with TARGET set to the claimed value.

## Next session
Replace the placeholder in features(x) with the five-step builder:
1. free-mass logs → 185 masses via A_inv
2. root law
3. ordered 5×5 pair laws per side/level
4. softmax filters (levels 2–5) → 5×5×3
5. verified entropy/MI → 43 features

Test: change an input (mass or filter) and confirm the output changes,
then match published time, min row, and a perturbed-filter difference ~1e-15.
Then run the constrained search.
