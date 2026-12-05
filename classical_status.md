# Classical subset-sum — status

## Solid results
- Record restated at 0.2602282.
- Six-label point at 0.2602098 (pending Esser).
- Label-floor result explains the wall; the 0.254 ordinary-hashing claim is retracted (see [retraction.md](https://github.com/clarfk/subset-sum-0.2602/blob/main/retraction.md) in `clarfk/subset-sum-0.2602`).
- Memory-tradeoff curve is the practical result that does not depend on an unproven assumption.

## Open question
Whether a non-label data structure can beat the pair-search threshold on the real filter:
- LSH tuned to the exact allowed weight patterns, or
- a concentrating embedding.

This is the genuine classical frontier. It is hard and open.

## Highest-value next steps
1. External review (Esser on the six-label point already emailed; Adams–Iglesias on the QRACM 0.2082363 is the other high-value contact).
2. Lead any write-up with the memory-tradeoff curve.
3. If pursuing the open question: sketch the LSH or embedding approach against the real filter.
