"""Heuristic pair-search exponent e for a quantum LSF (locality-sensitive filtering) near-neighbour method,
spherical model (BDGL 2016 / Laarhoven 2015 / Kirshanova-Martensson-Postlethwaite-Roy Moulik 2019 style).
All costs in ln(.)/(d/2). A bucket holds k random unit vectors plus ~r valid partners at inner product alpha,
ln k = L = r * (-ln(1-alpha^2))  (r = 1: one valid partner expected = the BBSS kp = 1 point).
In-bucket pair search, prompt's definition k^e: Grover over the k left elements (sqrt k) times one quantum LSF
query (QRACM).  e = (L/2 + Q)/L.  Per-bucket preprocessing k^pi (classical build of the filter buckets, also its
QRACM size).  Plain Grover over pairs = e = 1, pi = 1.
Controls (sieving, alpha = 1/2, r = 1): classical BDGL 0.2925 d; quantum, Grover over candidates ~0.2653 d."""
import numpy as np
from math import log
ET = np.linspace(0.0, 0.95, 191)
EQ, EU = np.meshgrid(ET, ET, indexing='ij')
BS = np.linspace(-0.99, 0.99, 397)
def C(eta): return np.log(np.clip(1 - eta**2, 1e-300, None))
def W(b, e1, e2):
    """ln Pr[<u,x> >= e1, <u,y> >= e2], <x,y> = b, u uniform (large-deviation exponent per d/2)."""
    corner = np.log(np.clip(1 - (e1**2 + e2**2 - 2*b*e1*e2) / (1 - b**2), 1e-300, None))
    return np.where(e2 < b*e1, C(e1), np.where(e1 < b*e2, C(e2), corner))
W0 = None
def tables(al):
    global W0
    if W0 is None:   # expected colliding random candidates: max over the inner product of a random point
        W0 = np.max([C(b) + W(b, EQ, EU) for b in BS], axis=0)
    F = -W(al, EQ, EU)
    return F, F + C(EQ), W0
def costs(al, L, mode):
    F, dec, w0 = tables(al)
    cand = L + F + w0
    if mode == "classical": Q = np.maximum(np.maximum(dec, cand), 0)
    elif mode == "q_cand":  Q = np.maximum(np.maximum(dec, 0.5*cand), 0)   # Grover over candidates (KMPR/Laarhoven)
    elif mode == "q_all":   Q = 0.5*np.maximum(np.maximum(dec, cand), 0)   # optimistic: Grover over filters too
    P = L + np.maximum(F + C(EU), 0)
    return Q, P
def sieve_control():
    al, L = 0.5, log(4/3)
    for mode, ref in [("classical", 0.2925), ("q_cand", 0.2653)]:
        Q, P = costs(al, L, mode); T = np.maximum(L + Q, P); i = np.unravel_index(T.argmin(), T.shape)
        print(f"sieve control {mode:9s}: {T[i]/2/log(2):.4f} d  (ref {ref})  eta_q={EQ[i]:.3f} eta_u={EU[i]:.3f}")
def pair_e(al, r, mode, pi_cap):
    L = r * (-log(1 - al**2))
    Q, P = costs(al, L, mode)
    e = np.where(P <= pi_cap*L + 1e-12, (0.5*L + Q)/L, 9.0)
    i = np.unravel_index(e.argmin(), e.shape)
    if e[i] >= 1.0: return 1.0, 1.0
    return float(e[i]), float(P[i]/L)
if __name__ == "__main__":
    sieve_control()
    print("\npair-search exponent e (k^e per bucket) and per-bucket preprocessing pi (k^pi)")
    print("alpha  r    mode     pi_cap   e       pi")
    res = {}
    for al in [0.1675, 0.23, 0.256, 0.29, 0.5]:
        for r in [1.0, 0.5]:
            for mode in ["q_cand", "q_all"]:
                for cap in [1.0, 1.1, 1.25, 1.5, 2.0, 3.0]:
                    e, pi = pair_e(al, r, mode, cap)
                    res[f"{al}|{r}|{mode}|{cap}"] = (e, pi)
                    print(f"{al:.4f} {r:.1f}  {mode:7s}  {cap:5.2f}   {e:.4f}  {pi:.4f}")
    import json; json.dump(res, open("lsf_exponent.json", "w"), indent=1)
