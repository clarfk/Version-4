"""
Independent re-implementation of the BBSS 2020 quantum asymmetric HGJ cost model
(Bonnetain, Bricout, Schrottenloher, Shen, ASIACRYPT 2020; ePrint 2020/168, arXiv 2002.05276),
Section 4.2 (QRACM, 0.2374) and Section 4.3 (QRACM + quantum filtering, 0.2356).
Written from the paper text (Sect. 2.2 Lemma 1, Sect. 4.1 Lemma 4 / Corollary 1, Sect. 4.2
structural constraints and time formulas, Sect. 4.3). All quantities are log2(.)/n.

Optimisation is done in epigraph form: minimise T subject to T >= every cost term, and
auxiliary u_i >= term_i, u_i >= 0 replacing each max(term_i, 0). This is exact (T is
increasing in each u_i) and smooth, so SLSQP converges to KKT points; we multistart.
"""
import numpy as np
from math import log2
from scipy.optimize import minimize

def xlx(x):
    return 0.0 if x <= 0 else x * log2(x)

def h(x):                      # binary entropy
    return -xlx(x) - xlx(1 - x)

def pf1(al, be):               # Lemma 1: P[e1 in D[0,al], e2 in D[0,be] have disjoint supports]
    if al + be >= 1:           # = C((1-al)n, be n)/C(n, be n)
        return -50.0
    return (1 - be) * h(al / (1 - be)) - h(al)

SPINE_PF_KEEP = 1.0   # what-if hook (default = BBSS): share of spine filter loss paid in the search
NAMES = "l30 l31 l32 l34 l20 l21 l22 l10 l11 a b c r c20 c21 c1".split()
IDX = {k: i for i, k in enumerate(NAMES)}
NV = len(NAMES)

def unpack(x):
    return {k: x[i] for k, i in IDX.items()}

def structural_eq(v):
    """Sect. 4.2 'Structural constraints' (equalities). l33=l32, l35..l37=l34, l23=l22."""
    return [
        2 * v['a'] + v['b'] + v['c'] - 0.5,                                   # c + b + 2a = 1/2
        v['l30'] + v['l31'] - v['c20'] - v['l20'],                            # exact level-2 merges
        2 * v['l32'] - v['c20'] - v['l21'],
        2 * v['l34'] - v['c21'] - v['l22'],
        v['l20'] + v['l21'] - v['c1'] + v['c20'] + pf1(v['b'], v['c']) - v['l10'],   # level 1 with filtering
        2 * v['l22'] - v['c1'] + v['c21'] + pf1(v['a'], v['a']) - v['l11'],
        v['l10'] + v['l11'] - (1 - v['c1']) + pf1(v['b'] + v['c'], 2 * v['a']),       # l0 = 0
    ]

def structural_ineq(v):        # each >= 0
    return [
        h(v['c']) * (1 - v['r']) - v['l30'], h(v['c']) * v['r'] - v['l31'],
        h(v['b']) / 2 - v['l32'], h(v['a']) / 2 - v['l34'],
        h(v['c']) - v['c20'] - v['l20'], h(v['b']) - v['c20'] - v['l21'], h(v['a']) - v['c21'] - v['l22'],
        h(v['c'] + v['b']) - v['c1'] - v['l10'], h(2 * v['a']) - v['c1'] - v['l11'],
        v['c1'] - v['c20'], v['c1'] - v['c21'], 1 - v['c1'],
    ]

def classical_lists(v, qfilter):
    """Cost of building the stored lists classically (Sect. 4.2 time formula, first six terms).
    Sect. 4.3: L11 is produced with Corollary 1 (quantum filtering): 2l22-c1+c21 -> + pf1(a,a)/2."""
    t11 = 2 * v['l22'] - v['c1'] + v['c21'] + (0.5 * pf1(v['a'], v['a']) if qfilter else 0.0)
    return [v['l34'], v['l32'], v['l31'], 2 * v['l32'] - v['c20'], 2 * v['l34'] - v['c21'], t11]

def quantum_search(v):
    """Sect. 4.2: nested quantum search. Superposition of L20 (Lemma 4, p=1, L2=L31):
    t2 = max(c20-l31,0)/2. Superposition of L10 (Lemma 4, L2=L21, (c1-c20) bits, filter pf1(b,c)):
    t2 - pf1(b,c)/2 + max(c1-c20-l21,0)/2. Outer amplitude amplification over the l10 elements of
    L10 (one of which completes with L11 into the solution): l10/2 iterations."""
    return 0.5 * (v['l10'] + max(v['c20'] - v['l31'], 0) - SPINE_PF_KEEP * pf1(v['b'], v['c'])
                  + max(v['c1'] - v['c20'] - v['l21'], 0))

def time(x, qfilter):
    v = unpack(x)
    return max(classical_lists(v, qfilter) + [quantum_search(v)])

def classical_time(x):         # Sect. 4.2 'Classical Optimization' formula (sanity check: HGJ 0.337)
    v = unpack(x)
    return max(classical_lists(v, False) + [v['l30'] + max(v['l31'] - v['c20'], 0)
               + max(v['l21'] - v['c1'] + v['c20'], 0)
               + max(pf1(v['b'], v['c']) + v['l11'] - (1 - v['c1']), 0)])

def memory(x):                 # stored lists (Fig. 3 bold + level-3 inputs)
    v = unpack(x)
    return max(v['l31'], v['l32'], v['l34'], v['l21'], v['l22'], v['l11'])

def violation(x):
    v = unpack(x)
    e = np.abs(structural_eq(v)).max()
    i = max(0.0, -min(structural_ineq(v)))
    b = max(0.0, -x.min(), (x - 1).max())
    return max(e, i, b)

# ---------------- epigraph optimisation ----------------
# z = [x (16), T, u1, u2, u3]
def solve(mode, x0, mcons=None):
    qf = (mode == "quantum2")
    def V(z): return unpack(z[:NV])
    cons = [{'type': 'eq', 'fun': lambda z: np.array(structural_eq(V(z)))},
            {'type': 'ineq', 'fun': lambda z: np.array(structural_ineq(V(z)))}]
    if mode == "classical":
        def tterms(z):
            v = V(z); T, u1, u2, u3 = z[NV:]
            s = [T - t for t in classical_lists(v, False)]
            s += [T - (v['l30'] + u1 + u2 + u3),
                  u1 - (v['l31'] - v['c20']), u2 - (v['l21'] - v['c1'] + v['c20']),
                  u3 - (pf1(v['b'], v['c']) + v['l11'] - (1 - v['c1']))]
            return np.array(s)
    else:
        def tterms(z):
            v = V(z); T, u1, u2, u3 = z[NV:]
            s = [T - t for t in classical_lists(v, qf)]
            s += [T - 0.5 * (v['l10'] + u1 - SPINE_PF_KEEP * pf1(v['b'], v['c']) + u2),
                  u1 - (v['c20'] - v['l31']), u2 - (v['c1'] - v['c20'] - v['l21'])]
            return np.array(s)
    cons.append({'type': 'ineq', 'fun': tterms})
    if mcons is not None:
        cons.append({'type': 'ineq', 'fun': lambda z: mcons - memory(z[:NV])})
    bnds = [(0, 1)] * NV + [(0, 1), (0, 1), (0, 1), (0, 1)]
    z0 = np.concatenate([x0, [0.5, 0.1, 0.1, 0.1]])
    r = minimize(lambda z: z[NV], z0, method='SLSQP', bounds=bnds, constraints=cons,
                 options={'maxiter': 3000, 'ftol': 1e-15})
    x = np.clip(r.x[:NV], 0, 1)
    tf = classical_time if mode == "classical" else (lambda y: time(y, qf))
    return tf(x), violation(x), x

def multistart(mode, n=400, seed=1, mcons=None):
    rng = np.random.default_rng(seed)
    best = None
    for k in range(n):
        x0 = rng.uniform(0, 0.5, NV)
        a = rng.uniform(0.02, 0.2); b = rng.uniform(0.02, 0.2); c = max(0.01, 0.5 - 2 * a - b)
        x0[IDX['a']], x0[IDX['b']], x0[IDX['c']] = a, b, c
        try:
            t, viol, x = solve(mode, x0, mcons)
        except Exception:
            continue
        if viol < 1e-9 and (best is None or t < best[0]):
            best = (t, viol, x)
    return best

if __name__ == "__main__":
    import json, sys
    out = {}
    for mode in ["classical", "quantum1", "quantum2"]:
        t, viol, x = multistart(mode)
        out[mode] = {'time': t, 'violation': viol, 'memory': memory(x),
                     'params': {k: float(x[i]) for k, i in IDX.items()}}
        print(f"{mode:9s} T = {t:.10f}  mem = {memory(x):.6f}  viol = {viol:.1e}")
        print("   ", " ".join(f"{k}={x[i]:.4f}" for k, i in IDX.items()))
        np.save(f"points/{mode}_{t:.10f}.npy", x)
    json.dump(out, open("results.json", "w"), indent=1)
