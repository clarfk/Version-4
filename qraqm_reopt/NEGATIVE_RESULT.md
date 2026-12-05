# QRAQM re-optimisation — negative result

## Search
- 1,267 evaluations over the 87 free masses and the depth-2–5 filters.
- Every candidate checked against Adams–Iglesias’s original exact verifier.
- Best point found: 0.197999799125
- Published point: 0.197999800087
- Gain: 9.6×10⁻¹⁰

## Conclusion
Their QRAQM point is effectively optimal inside their published model.
The gain is below the 2×10⁻⁸ margin and ~100,000× smaller than the 10⁻⁴
that would be meaningful. Unlike their QRACM point (which had 5.7×10⁻⁴
of exploitable slack), this one has essentially none.

## Caveats
- Local search around their point, not a global optimality proof.
- Does not address their unproven coherent-update assumption.

## Genuine results from this stretch
- QRACM re-optimisation: 0.2099944 → 0.2082363
- Classical floor result (label-floor analysis)
