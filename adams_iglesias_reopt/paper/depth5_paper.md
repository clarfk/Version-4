# A Depth-5 Re-optimization of the Adams–Iglesias QRACM Subset-Sum Construction

**Clark**, with the help of Claude and Grok
Independent researcher

*AI disclosure: this work was carried out with extensive AI assistance (Grok and Claude), which ran the optimization, built and ran the verifiers, and drafted the text. The author directed the work, reviewed the claims, and is responsible for any errors.*

*Draft v0.1 (with figures), 3 December 2026. Not submitted.*

---

## Abstract

Adams and Iglesias give a QRACM algorithm for random planted subset sum at density one. Its published depth-4 profile has time exponent 0.2099944. We stay inside their model and re-optimize the same family of filtered representation trees. At depth 5, with digit alphabet {−2, …, 2} and three filter labels, we obtain a verified time exponent of **0.2082363**. The point passes all 630 strict resource inequalities of the model in 100-digit interval arithmetic, and a separate evaluator reproduces it to ten decimal places. A depth-6 search with the same alphabet and labels did not improve on it (best verified point 0.2086538), so in this model and with our optimizer, depth 5 is the sweet spot. The result is a verified improvement within the Adams–Iglesias model with QRACM. It depends on their unproved Assumptions 3.3–3.4, which their paper profiles only at depth 4. We do not claim a record.

---

## 1. Introduction

In random planted subset sum at density one, we are given n random integers of about n bits each and a target equal to the sum of a hidden random subset. The task is to find that subset. Representation algorithms [HJ10, BCJ11, BBSS20] write a solution as a sum of partial vectors in many ways. A tree of such sums can then impose extra modular constraints that keep the intermediate lists small. Filtered representation trees [HG26] go further: they organize each list by a type-class filter, so that most modularly matching pairs with the wrong coordinate pattern are never examined.

Adams and Iglesias [AI26] analyze filtered representation trees in three computational models. In the QRACM model, a quantum computer can read classical memory coherently. For that model they obtain time and space 2^{0.2099947n+o(n)}, an improvement over the QRACM bound 2^{0.2356n} of Bonnetain, Bricout, Schrottenloher and Shen [BBSS20]. They state the result for one finite profile: tree depth D = 4, alphabet {−1, 0, 1, 2} and three filter labels. They certify it with an exact interval checker. Their checker reports time 0.209994407550290 at the published point, and we use the rounded value **0.2099944** as our starting point.

Their construction (§5.1 of [AI26]) is stated for any fixed depth D, but only D = 4 is profiled (§5.3). This note asks a narrow question: inside that same model, with the same cost equations, how far can the time exponent be pushed by re-choosing the parameters and the depth?

**Result.** At depth 5, with alphabet {−2, …, 2} and three filter labels, we find a parameter point with time exponent **0.2082363**. So the story is

> **0.2099944 → 0.2082363**  (a decrease of about 0.0017581).

Table 1 lists every point discussed in this note.

**Table 1.** Time exponents (log₂ T / n) in the Adams–Iglesias QRACM model. All points are conditional on Assumptions 3.3–3.4 of [AI26].

| Depth | Alphabet | Time exponent | Status |
|---|---|---|---|
| 4, published [AI26] | {−1..2} | 0.2099944 | their checker (printed 0.2099947) |
| 4, re-optimized | {−1..2} | 0.2094205 | accepted by their original checker |
| 4, second re-optimized point | {−1..2} | 0.2094038 | checked separately; a different depth-4 point |
| 4, same alphabet as depth 5 | {−2..2} | 0.2094116 | interval checker PASS (warm start for depth 5) |
| 5, first converged point | {−2..2} | 0.2082744 | interval checker PASS, 630 inequalities |
| **5, polished** | **{−2..2}** | **0.2082363** | **interval checker PASS, 630 inequalities; reproduced by a separate evaluator** |
| 6, best of the runs | {−2..2} | 0.2086538 | interval checker PASS, 1271 inequalities; **worse** than depth 5 |

Going from depth 4 to depth 5 gains about 0.0011. Going from depth 5 to depth 6 loses about 0.00042. Changing the alphabet alone at depth 4 gains almost nothing (0.2094116 against 0.2094038 to 0.2094205), so nearly all of the improvement comes from the extra level.

Figure 2 plots these exponents against tree depth.
<figure id="fig2">

![Time exponents at depths 4, 5 and 6.](figures/fig2_exponent_by_depth.png)

<figcaption><strong>Figure 2.</strong> Time exponents in the Adams–Iglesias QRACM model at depths 4–6. The three depth-4 points are offset slightly on the horizontal axis so that they remain distinct. Depth 5 (0.2082363) is the sweet spot in these runs: the best depth-6 point (0.2086538) is worse. All points are conditional on Assumptions 3.3–3.4 of [AI26].</figcaption>
</figure>


**What this is and is not.** This is a verified improvement within the Adams–Iglesias model with QRACM. It is not a record, it is not a new algorithmic idea, and it inherits every assumption of [AI26]. In particular, those assumptions are stated for the specified (depth-4) construction and are stretched here to depth 5. Section 8 lists precisely what we do not claim.

**Artifacts.** Point files, self-contained verifiers and logs are at https://github.com/clarfk/Version-4, in `depth5_check/` (depths 5 and 6) and `adams_iglesias_reopt/` (depth 4).

---

## 2. Model and assumptions

We use the QRACM construction of [AI26, §5] without changing any cost rule. This section gives only what the rest of the note needs. All rates are exponents of 2^n.

**Tree.** The tree is a full binary tree of fixed depth D. Its nodes are numbered from the root 0, with children 2v + 1 and 2v + 2. The *implicit path* is P = {0, 1, 3, …, 2^D − 1}, and its bottom leaf is b⋆ = 2^D − 1. Every other positive-depth node is *stored*: its list is built classically and kept in memory that the quantum computer can read coherently. Each node v carries a type entropy h_v, a list rate ℓ_v and a cumulative modulus c_v. Each internal node has a useful-pair law, which gives an exact exponent f_v, and filter information rates (α_v, β_v, κ_v) from a channel with K labels.

**Cost equations.** List rates follow the recurrence ℓ_v = ℓ_{vL} + ℓ_{vR} − Δ_v + f_v (eq. (9) of [AI26]), subject to the capacity conditions (10). The implicit bottom source uses a stored right dictionary with support fraction ρ = 1/3 (eq. (11)). Stored merges are charged for index construction, candidate enumeration and all-output reporting (eqs. (12)–(13)). Along the implicit path, each merge adds an amplitude-amplification increment to the preparation exponent g_v (eq. (14)). The static construction rate σ is the maximum over all stored builds and path indices (eq. (15)). Then

  time ≤ max{σ, g_0},  total space ≤ σ.

Figure 5 summarizes this accounting.
<figure id="fig5">

![Schematic of the Adams–Iglesias QRACM cost recurrence.](figures/fig5_cost_recurrence.png)

<figcaption><strong>Figure 5.</strong> Cost accounting in the Adams–Iglesias QRACM construction [AI26, eqs. (9)–(15)], used unchanged in this note. The bound is conditional on Assumptions 3.3–3.4.</figcaption>
</figure>


**Assumptions.** The bound is conditional on two assumptions of [AI26]:

- *Assumption 3.3 (recursive lists, loads and survival).* The modeled list and candidate rates hold for the lists actually produced by the recursion, with only 2^{o(n)} loss, and the represented root survives the charged search with probability 2^{−o(n)}.
- *Assumption 3.4 (access, padding and output reporting).* The indices and query trees support the charged operations, including the padded uniform occurrence states that the implicit QRACM routine needs to apply amplitude amplification.

[AI26] call these unproved premises. They state them "for the specified construction", and they note that the capacity checks are necessary conditions, not proofs of survival. Their QRACM theorem (Theorem 1.2) is proved for the D = 4 profile only. A depth-5 or depth-6 profile is allowed by their general definition in §5.1, but the assumptions would have to be argued again for it. We do not do that. Every number in this note is conditional in exactly this sense.

---

## 3. The depth-4 baseline

The published profile [AI26, §5.3] has D = 4, alphabet {−1, 0, 1, 2}, three labels, two equal coordinate classes, the implicit path {0, 1, 3, 7, 15}, and constant filters at the root and at nodes 7–14. Their checker reports time **0.209994407550290**.

This published point is not optimal in their own model. If we keep the tree, alphabet, labels, filtered nodes, source fraction and implicit path and re-optimize all continuous parameters, we get **0.209420541008162**. We checked this depth-4 point three ways:

1. with a copy of their checker carrying the new parameter block (PASS, 264 strict inequalities, 100-digit intervals);
2. with their original checker from commit `ec6d7b4`, changing only the parameter block and the matching target and bottom-height constants (PASS);
3. with an evaluator coded from their equations (9)–(15) without using their code, which gives 0.2099944076 on their point and 0.2094205410 on ours.

A second re-optimized depth-4 point, 0.2094038, was found and checked separately. It is a slightly different valid point in the same model. With the wider alphabet {−2, …, 2} at depth 4, re-optimization reaches 0.209411614 (interval checker PASS, 309 inequalities). All of these depth-4 points lie between 0.20940 and 0.20943. The depth-5 point of §4 lies about 0.0011 below all of them, so the choice among them does not affect the headline.

---

## 4. The depth-5 construction

### 4.1 Design

We use the construction of [AI26, §5.1] with D = 5:

- 63 nodes; implicit path P = {0, 1, 3, 7, 15, 31}; implicit full-source leaf b⋆ = 31;
- 26 stored internal merges and 31 stored bottom lists, all with one common bottom height, as in [AI26];
- alphabet {−2, −1, 0, 1, 2}; K = 3 filter labels; two equal coordinate classes; source fraction ρ = 1/3.

No cost rule is added or changed. The verifier described in §7 uses the depth-4 interval checker with only its node ranges generalized.

The tree is shown in Figure 1.
<figure id="fig1">

![The depth-5 filtered representation tree.](figures/fig1_depth5_tree.png)

<figcaption><strong>Figure 1.</strong> The depth-5 filtered representation tree of the Adams–Iglesias QRACM construction used in this note. Nodes are numbered as in [AI26, §5.1]: the children of node <em>v</em> are 2<em>v</em>+1 and 2<em>v</em>+2. The implicit search path <em>P</em> = {0, 1, 3, 7, 15, 31} is highlighted. Node 31 is the implicit full-source leaf <em>b</em>⋆. Every other positive-depth node is stored; the 31 stored leaves (nodes 32–62) share one common bottom height <em>b<sub>h</sub></em>.</figcaption>
</figure>


### 4.2 Optimization

All free parameters are optimized jointly: the conditional split laws, the filter channels at every internal node, the child moduli, the common bottom height and the time variable t. The objective is t, subject to every term of (9)–(15) being at most t and to all capacity, nesting, normalization and positivity conditions, with a safety margin of 2·10⁻⁸. We use an augmented-Lagrangian method with L-BFGS-B inner solves: 14 outer steps, with the penalty raised from 10⁴ to 10¹¹. Our model code reproduces 0.209994407550 at the published profile and 0.209411614324 at the depth-4 {−2..2} point.

**Warm start.** Nodes 0–14 inherit the depth-4 {−2..2} point. The new internal nodes copy their parent's split and filter rows, and each new modulus is a fixed fraction of its parent's. This is not an exact lift. A nearly trivial extra level is not feasible in this model, because all stored bottom lists share one height and each must meet its capacity condition. So the start is infeasible (initial value about 0.29–0.31), and the optimizer repairs it.

### 4.3 Numbers

Three different warm starts converge to the same basin, at 0.2082744, 0.2082757 and 0.2082766. The best of them, **0.2082744**, passes the interval checker (630 strict inequalities). Re-running the optimizer from that converged point for another 14 outer steps lowered it further, to the polished point:

> **Depth 5, polished: time exponent 0.2082363.**
> Interval-arithmetic upper bounds (100 digits): time ≤ **0.208236344790230**, total space ≤ 0.208236344393890, implicit preparation ≤ 0.208236344790230.
> All **630** strict inequalities pass; the smallest positive margin is 4.4·10⁻⁹.

The optimizer's own value for this point, 0.20823634479010, agrees with the verifier's bound to about 10⁻¹⁶. As in [AI26], space does not exceed time.

**Gains.** Against the published profile, the gain is 0.0017581. Against a same-code depth-4 control re-optimized from the {−2..2} point (0.2094167), it is 0.0011804. Optimizer noise in these runs is about 10⁻⁵, so both gains are roughly a hundred times larger than the noise.

### 4.4 Where the cost sits

The optimum is a "bathtub": many cost terms tie at the peak. At the earlier point (0.2082744), 25 static cost terms lie within 2·10⁻⁹ of the peak, together with the root preparation exponent g_0. The tied terms are the implicit right-index terms at nodes 1 and 3 and the report and index terms of many stored merges. The full-source build is not binding there (ρ·h_31 ≈ 0.115). The common stored bottom height is 0.2076 at depth 5 (0.20756 at the polished point), compared with 0.2094 at depth 4. Intuitively, the extra level lets the bottom lists be slightly smaller, at a price the upper tree can absorb. This is a reading of the optimum, not a proof. Figure 3 shows the same pattern at the polished point: of the 125 static construction terms in the interval verifier, 28 lie within 2·10⁻⁹ of the peak, together with g_0, which equals the time exponent.
<figure id="fig3">

![Static cost terms at the polished depth-5 point, the level bathtub.](figures/fig3_level_bathtub.png)

<figcaption><strong>Figure 3.</strong> Static construction costs at the polished depth-5 point, evaluated by the interval-arithmetic verifier (125 terms) and sorted in decreasing order. 28 of the 125 terms lie within 2·10<sup>−9</sup> of the time exponent 0.2082363, together with the implicit-preparation generator <em>g</em><sub>0</sub>, which attains the same value (the “level bathtub”). The tied terms are the implicit right-index terms at nodes 1 and 3, 22 stored-merge terms, and 4 stored-source terms.</figcaption>
</figure>


---

## 5. Depth 6 does not improve

We repeated the procedure at D = 6. The implicit path is {0, 1, 3, 7, 15, 31, 63}, with full-source leaf 63, and the alphabet, labels and ρ are unchanged. The model then has 538 static cost terms. Warm starts were lifted from depth-5 points in the same way as in §4.2.

| Run | Result |
|---|---|
| start c | 0.2088022 (converged, valid) |
| start d | 0.2087292 (converged, valid) |
| start d, restarted for 14 more steps | **0.2086538** (valid; flattened) |
| start e (from the polished depth-5 point) | stopped at 0.2088256 (valid, still above the best) |
| start f | stopped while infeasible; no result |
| two further starts | stopped early because of memory; no result |

The best depth-6 point passes the interval checker (time ≤ 0.208653844463938, **1271** strict inequalities, smallest margin 4.6·10⁻⁹). It is **0.00042 worse** than the polished depth-5 point, far outside optimizer noise.

**Reading.** At depth 6, the common bottom height falls from about 0.2076 to about 0.1417. The many stored bottom lists then become too small for their capacity and representation conditions, and the stored-merge terms in the upper tree stay tied at the peak instead of relaxing. At the best point, 47 of the 538 terms lie within 10⁻⁶ of the peak. This explains the pattern but does not prove it.

**Limits of this finding.** Only three depth-6 runs reached convergence (counting the restart), other role layouts were not tried, and depth 7 or more was not run. "Depth 5 is the sweet spot" is therefore a statement about these runs, in this model, with this optimizer. It is not a proof that no deeper tree can do better.

---

## 6. Ideas that did not help

Before the depth change, we tried several other variations inside the same model at depth 4. None lowered the exponent. We record them briefly so that others need not repeat them.

**More of the tree generated on the fly.** We tried shortening the implicit path (searching from a stored node 7 or 3, or ending the path in a full-source leaf at depth 2 or 3). We also tried making a path node's sibling implicit, so that both children of a merge are prepared by amplitude amplification. Against a depth-4 control near 0.20941, the least bad variant reached 0.2117; the others landed between about 0.221 and 0.275. Cost moves into the root preparation term and the stored construction of the root's right subtree, which already tie at the peak.

**Source fraction slack.** The source fraction ρ enters only through the stored right dictionary b = ρ·h_{b⋆} and the bottom preparation term (11). At the depth-4 optimum, every ρ in roughly (0.158, 0.422) gives the same exponent. ρ is slack, not binding, and it cannot lower the time. (The original checker also fixes ρ = 1/3.)

**A continuous index.** A filter's cost depends only on its information triple (κ, α, β). By a support (Carathéodory) argument, any channel, continuous or not, has the same triple as a discrete channel with at most N + 2 labels, where N is the number of admissible pairs. At {−2..2} this means K = 21 labels already realize every continuous filter. Re-optimizing with K = 3, 12 and 21 gave 0.2094155, 0.2094162 and 0.2094154, all within the 10⁻⁶ noise. Approximate indices that miss some true pairs were strictly worse: the loss grew by about 0.3–0.45 per unit of miss exponent.

More filter labels (K = 4 to 6), filters at the nodes [AI26] leave constant, and other alphabets at depth 4 also stayed within about 10⁻⁵ of 0.20941.

---

## 7. Verification

**Interval verifiers.** Each reported point comes with a self-contained Python verifier (mpmath only). The verifier carries the parameters inline as exact rationals. It checks normalization, every marginal and sum law, and every label law exactly. It then evaluates every capacity, nesting, positivity and cost inequality of (9)–(15) in 100-digit interval arithmetic. The depth-5 and depth-6 verifiers are the depth-4 verifier with only the node ranges generalized, and that depth-4 verifier is itself an adaptation of the [AI26] checker to the alphabet {−2..2}. To check the headline:

```
pip install mpmath
python3 verify_depth5_0.2082363.py   # PASS, 630 strict inequalities, time <= 0.208236344790230
python3 verify_depth6_0.2086538.py   # PASS, 1271 strict inequalities, time <= 0.208653844463938
python3 verify_depth5_earlier_0.2082744.py
```

These files are in `depth5_check/` of the repository. Each runs in about a second.

Figure 4 plots the 630 strict-inequality margins at the polished depth-5 point. The smallest lower bound is 4.4·10⁻⁹ (query incidence at the root); a large cluster sits at the optimizer’s 2·10⁻⁸ safety margin.
<figure id="fig4">

![Verification margins of the 630 strict inequalities.](figures/fig4_verification_margins.png)

<figcaption><strong>Figure 4.</strong> Lower bounds on the 630 strict resource-inequality margins at the polished depth-5 point, from the same 100-digit interval verifier. The smallest margin is 4.4·10<sup>−9</sup> (query incidence at node 0). Many type-capacity and source-domain constraints sit at the optimizer’s 2·10<sup>−8</sup> safety margin. All 630 inequalities are strictly positive.</figcaption>
</figure>


**Separate evaluation.** Both new points (0.2082363 at depth 5 and 0.2086538 at depth 6) were cross-checked by a second, separately written AI-built evaluator (Claude) of the same equations, an any-depth evaluator coded independently from the paper's formulas. It reproduced both to ten decimal places and found both valid.

**What verification covers.** The verifiers check arithmetic, rounding and the resource inequalities of the model. They share the model's equations with [AI26], so they do not test whether those equations remain the right ones at depth 5, and they do not test Assumptions 3.3–3.4. The optimizer scripts depend on local helper modules and are not in the repository. They are not needed to check the claim, since the verifiers stand alone.

---

## 8. What we do not claim

- **Not a record.** This is not presented as the best known quantum subset-sum exponent.
- **No new algorithm and no new cost model.** It is a better parameter point, and a deeper profile, inside the existing Adams–Iglesias QRACM construction.
- **No proof of Assumptions 3.3–3.4,** at depth 4 or at depth 5. [AI26] profile D = 4. Depth 5 uses a construction their §5.1 allows but their §5.3 does not profile, and the assumptions are stretched to it unproved.
- **No proof that deeper trees cannot win.** Only three depth-6 runs converged, and depth 7 or more was not run.
- **Not a QRAQM result,** and no claim about the QRAQM bound of [AI26].
- **No comparison across memory models or analyses.** We compare only with the published QRACM profile of [AI26] and with our own depth-4 re-optimizations.
- **Asymptotic only.** These are exponents under the paper's heuristics and assumptions. Nothing is claimed about finite n.

---

## 9. Conclusion

Inside the Adams–Iglesias QRACM model, adding one level to the filtered representation tree lowers the time exponent from the published **0.2099944** to **0.2082363**. Two independent evaluations confirm the point, and it passes every resource inequality of the model in exact interval arithmetic. One more level (depth 6) did not help in our runs, so depth 5 appears to be the sweet spot for this construction. The result remains a verified improvement within the Adams–Iglesias model with QRACM, conditional on Assumptions 3.3–3.4, and not a record.

Three questions remain open within this model. First, can Assumptions 3.3–3.4 be argued for the depth-5 profile? Second, can a broader depth-6 search, or different node roles, beat depth 5? Third, can the same tune-and-verify approach help other published profiles?

---

## Acknowledgments

Almost all of this work was done with AI assistance: setting up and running the optimization, adapting the verifiers, cross-checking, and drafting this text. The author directed the work, reviewed the claims, and is responsible for any errors. The depth-5 and depth-6 points were cross-checked by a second, separately written AI-built evaluator (Claude). We thank Adams and Iglesias for publishing their checker and code, which made this re-optimization possible.

---

## References

- **[AI26]** Samuel J. Adams and Luis Iglesias. *Faster Algorithms for Subset Sum using Filtered Representation Trees.* Zenodo preprint, 17 November 2026. doi:10.5281/zenodo.24308979. Code: https://github.com/pqprotect/subset-sum (commit `ec6d7b4`).
- **[BBSS20]** Xavier Bonnetain, Rémi Bricout, André Schrottenloher, and Yixin Shen. *Improved Classical and Quantum Algorithms for Subset-Sum.* ASIACRYPT 2020, LNCS 12492, pp. 633–666. Springer, 2020. doi:10.1007/978-3-030-64834-3_22. IACR ePrint 2020/168.
- **[BCJ11]** Anja Becker, Jean-Sébastien Coron, and Antoine Joux. *Improved Generic Algorithms for Hard Knapsacks.* EUROCRYPT 2011, LNCS 6632, pp. 364–385. Springer, 2011. IACR ePrint 2011/474.
- **[HG26]** Nick Howgrave-Graham. *Filtered Merges Make Deeper Representation Trees Pay: Subset Sum and Meet-LWE.* IACR ePrint 2026/2802, November 2026.
- **[HJ10]** Nick Howgrave-Graham and Antoine Joux. *New Generic Algorithms for Hard Knapsacks.* EUROCRYPT 2010, LNCS 6110, pp. 235–256. Springer, 2010. IACR ePrint 2010/189.
