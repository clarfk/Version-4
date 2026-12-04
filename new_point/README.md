# A six-label point: 0.260209839070

Esser's depth-6 tree (digits −3..3, positions in two parts) with **six label sets** per filter instead of three.
Time exponent **0.260209839070**, 1.84·10⁻⁵ below the three-set re-cost 0.2602282365 of the same tree
(Esser's three-set comparison point, reported as 0.2603).

**Status: our verified result, not a record.** Nobody outside this project has checked it. Like all these exponents it
is asymptotic; the gain only matters at very large n.

## Why six labels are allowed
Howgrave-Graham (ePrint 2026/2802) states his filters for a finite label set: Section 3, Lemma 2, Prop. 3 (the
exponents α = I(X,Y;Z), β_x = I(X;Z), β_y = I(Y;Z) of the label Z), Prop. 5 (block decoding) and Lemma 6 (symmetry,
which only uses that filters depend on digit-and-label counts). So k = 6 rests on the same assumptions as k = 3.

## Check it
```sh
python3 new_point/recost_k6.py new_point/point_K6_0.260209839070.npy
```
This rebuilds the tree in Esser's own (non-compiled) evaluator, which must report `feasible = True`, and recomputes
every filter cost with separate NumPy code (`scripts/recost_filters.py`). Expected: `TIME (independent) 0.2602098391`,
joins 4–6 tied. Needs Esser's `jointtrees` on PYTHONPATH.

Found by Grok's multi-start search (the "nested grouping" idea); re-costed independently three times
(Grok's re-cost, our compiled model, and this script).

## Independent C check of the filter-cost arithmetic

The C program in `crosscheck/time.c` independently confirms only the filter-cost arithmetic. List sizes and tree
structure come from Esser's evaluator, the same setup the memory-capped points used. Joins 5 and 6 have tiny
margins (about 4×10⁻⁷ and 6×10⁻¹⁰). These checks confirm the arithmetic, not that six labels are allowed; that
rests on reading Howgrave-Graham's filters as working for any finite label set.

```sh
# Rebuild the checked-in inputs (needs Esser's jointtrees on PYTHONPATH)
python3 new_point/export_inputs_k6.py

gcc -O2 -DK=6 -o time crosscheck/time.c -lm
./time new_point/inputs_K6.txt          # prints 0.2602098391
```

The default three-label build is unchanged: `gcc -O2 -o time crosscheck/time.c -lm` still scores the memory-capped
inputs in `crosscheck/`.
