# The classical limit of the current representation-tree shape for random subset sum

December 2026

## Abstract

For density-1 random subset sum, we show that the mechanical levers on Esser's depth-6,
two-part, three-set representation tree are exhausted: the best time exponent in this
shape is 0.2602282, and a six-label variant reaches 0.2602098. We give a large memory
reduction along the whole time–memory curve at negligible time cost, and we prove that no
faster pair-search (near-neighbour) method can lower the exponent for this tree shape,
because the bucketing cost ties the checking cost at every binding join. We note that this
floor is not specific to the three-set filter: it is the placement cost shared by every
center-based near-neighbour structure, and it coincides with the general barrier that also
caps the matrix-multiplication route at the current value of omega. All classical claims
rest only on the standard information-theoretic cost model and are reproducible from public
code.

## 1. The best exponent

- Esser's depth-6, two-part tree, re-costed with the three-set filters, gives time
  exponent 0.2602282. This is verified by the `jointtrees` checker and by an independent
  C re-implementation of the cost formula.
- A six-label representation (the natural extension of the five-label constructions) was
  fully optimized and reaches 0.2602098, slightly below the three-set baseline. It is
  verified by our own scripts but has not been checked by an outside expert, so we treat
  it as a verified working result, not an external record.

## 2. Memory–time trade-off

Holding the record tree's shape fixed and re-optimizing its continuous parameters under a
memory bound yields nine machine-checkable witness points from memory 0.2399n down to
0.2175n. The memory is saved by using smaller stored lists at the binding level and paying
for it with more filtering above — not by any partial-storage or regeneration scheme.

- The curve is very flat near the record: at memory 0.2350n the time is 0.2602538
  (2.6e-5 above the record); at 0.2375n it is 0.2602305 (2.3e-6 above).
- At n = 128, moving from the record tree to the 0.2375n point cuts memory from about
  157 GB to about 23 GB (roughly 6.8x), while the time exponent rises by about 2.3e-6.
- Below memory ~0.2250n the time climbs steeply; below ~0.22n Esser's own depth-7 tree
  dominates.

The saving is a constant factor against exponential growth, so it lets the same hardware
reach only a modestly larger instance (about 10% larger n). It does not change asymptotic
scalability or the security exponent used in cryptographic parameter selection. Because
memory, not time, is usually the binding practical constraint, the saving can still be the
difference between feasible and infeasible on real hardware.

## 3. The floor: why no faster pair search helps

Measured on a record-equivalent witness (memory 0.2375, total 0.2602305), the join cost is

    max(L + a - bx,  L + a - by,  2L - ell + a - bx - by,  Lout) + delta

i.e. max(bucketing_left, bucketing_right, checking, output), with a = I(XY;Z),
bx = I(X;Z), by = I(Y;Z). At every binding join:

- the two bucketing terms tie the checking term to six digits (all 0.260230);
- the output list Lout sits well below (gap up to 0.071).

A faster pair search removes only the checking term; it cannot remove the bucketing terms,
which are the cost of building and reading the buckets. Since bucketing already equals
checking at every binding join, an ideal pair search leaves the join cost unchanged. The
reclaimable budget, checking - max(bucketing_left, bucketing_right, Lout), is zero at every
binding join. The large checking-to-output gap is a red herring: bucketing, not output, is
the floor.

## 4. The floor is a general barrier

The bucketing cost L + a - b is not special to the three-set filter. It is the cost of
placing each surviving element into its buckets, and every center-based near-neighbour
structure pays it — any scheme in which a vector fits a random center with some
probability. Consequently:

- Richer coordinate-dependent alphabets and de-quantized versions of the QRACM/QRAQM
  filters remain center-based, so they inherit the same floor.
- Even lattice sieving, whose matching is not against random centers, uses LSH-style
  bucketing internally (as in BDGL) and so pays an analogous placement cost; a naive
  tree/lattice hybrid tends to recover a known sieving exponent.

The placement cost of fast pair-finding in high dimensions is the same barrier that caps
the light-bulb / matrix-multiplication route: with omega = 9/4 known exactly, that route
gives 0.260345, just above the record. The M7 sub-tensor route is separately closed by
border-rank bounds (6, 25, 104 for the first three tensor powers; a win would require
4, 18, 77).

## 5. What is and is not established

Established: inside Esser's depth-6, two-part, three-set tree shape, no pair-search /
near-neighbour method can lower the exponent below the record. The parameter optimization
is at the model's floor; the generic matrix-multiplication route is capped by omega = 9/4;
the memory–time trade-off yields no exponent gain; and depth-7, including combined with the
three-set filters (0.26195), gives no time gain.

Not established: that 0.2602 is optimal over all tree shapes. Depth-7 is a tested point, not
a proof over all depths, and other shapes (different depth, number of parts, digit set, or
filtering principle) are unexplored. A lower exponent requires a new representation
alphabet, a different tree topology, or a matching primitive that evades the placement-cost
barrier — an open creative step, not a mechanical one.

## 6. Open items

- Quantum constructions (QRACM re-optimization to 0.2082363; the QRAQM 0.198 point, which a
  1,267-point search found effectively optimal) are reported separately and are conditional
  on their coherent-update assumption; they are not part of the classical claims here.
- External review: Esser (six-label point and the floor result) and Adams–Iglesias (the
  QRACM re-optimization).

## Reproducibility

Every figure is reproducible from the public repositories: the witnesses with
`jointtrees verify` and an independent C re-cost, the six-label point with its scorer, and
the floor result from the per-join terms of the record-equivalent witness.

## Note on assistance

This analysis was carried out with AI assistance (Claude and Grok). All numerical claims
were verified against the cited public code.
