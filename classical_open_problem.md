# Classical frontier — LSH reframing and the checking-vs-output test

## What the library shows
The filter in the tree is a locality-sensitive hash. A "center" is the hash bucket; a vector lands in it with probability 2^(−β); a valid pair shares one with probability 2^(−α); and the checking cost 2L − ℓ + α − β_x − β_y is exactly the LSH candidate count. The optimizer already finds the best center family of this form (independent per-coordinate prices). The tree already uses the optimal LSH of its kind, and the floor result (β_x = L) means it is run down to one element per bucket. That is why generic light-bulb/MatMul cannot help either: ω = 9/4 puts that route at 0.260345.

## The one question that decides whether any pair search can help
Is the bottleneck join output-limited: is the checking term already equal to the size of the output list it must emit?

- If checking = output: you cannot beat it with any method, because you must enumerate what you output. The record is then provably optimal for this tree shape, not just optimal-so-far.
- If checking > output: there is slack — pairs are being checked that get rejected — and a hash family with cross-coordinate structure (outside the per-coordinate price form) could in principle capture it. That is the only place a classical gain could still live.

## How to answer it
Load the record witness and the nine memory witnesses with `python3 -m jointtrees evaluate`. For the binding join, compare the checking term against the output list size L_out.

- If they are equal to the digits, the frontier is closed with a clean optimality statement.
- If checking − L_out is a real positive gap, that gap is the exponent budget any new hash family would have to live inside.

This is the precise open problem.
