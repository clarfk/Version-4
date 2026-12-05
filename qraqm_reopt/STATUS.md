# QRAQM re-optimisation — pause point

## Verified and saved
- Published point: time 0.197999800086565, min slack 7.45414058e-9
- R_full.npy (125×43) reproduces all resource rows
- A_inv.npy matches exact reconstruct_masses to ~4e-14
- Float entropy / conditional_information match exact to ≤6.7e-16
- Level-2 features recomputed correctly at perturbed points
- Constraint chain (R @ features) agrees with original verifier, including on rejected points
- Single-function interface features(x) defined

## Not yet completed
- Pure-float law builder inside features(x) that accepts filter logits
  (no load_laws, no Fraction)
- Constrained multi-start over masses + filters
- Any certified improvement below 0.19799980

## Rule
A candidate counts only if original verify_qraqm.py passes with TARGET set to the claimed value.

## Next session
Start from the pure-float features(x) assembly.
Test: published time, min row, and match at a perturbed filter point.
Then run the search.
