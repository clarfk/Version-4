"""Re-cost BBSS 2020 Sect. 4.3 (QRACM + quantum filtering, 0.2355004786) with a quantum faint-pair (near-neighbour)
search placed INSIDE the nested quantum search, at the spine filter pf1(b,c) (the L20 x L21 match that builds
the superposition of L10).  Uses our independent BBSS model ../quantum/bbss_repro/qhgj_model.py unchanged.

Reshaping: kappa = l21 - (c1 - c20) >= 0 = log2(bucket size)/n, i.e. each L20 element's lookup in the stored L21
returns k = 2^(kappa n) candidates, of which a fraction p = 2^(pf1(b,c) n) are valid (disjoint supports).
BBSS optimum: kappa = 0 (one candidate per lookup).  Let P = -pf1(b,c) > 0.

Pair search of exponent e (prompt's definition: the valid pair in a bucket of k x k costs k^e; Grover over pairs
e = 1).  Per L20 element in superposition this is one NN query of cost k_eff^(e-1/2), k_eff = min(k, 1/p),
returning a valid partner if one exists (amplitude sqrt(min(kp,1))).  Superposition of L10 then costs
    t(L10) = t(L20) + (e-1/2) m + (1/2) max(P - kappa, 0),   m = min(kappa, P)
          = t(L20) + P/2 - (1 - e) m          [ e = 1 or kappa = 0  ->  BBSS Lemma 4 exactly ]
and the search term is  l10/2 + t(L10)  (outer amplitude amplification over L10, as in BBSS).
Note l10 = l20 + kappa + pf1(b,c) grows with kappa; the root equation is unchanged.
Preprocessing: the NN structure on the stored L21 costs (and occupies QRACM) l21 + (pi - 1) kappa, added as a
build term (pi = 1: storing only, the optimistic case).  QRACM assumed for everything, as in BBSS.
Heuristic: the filtered superposition is treated as uniform (as in BBSS Lemma 4); NN query errors and filter
decoding in superposition are taken as poly overheads."""
import sys, json, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qhgj_model as M
from scipy.optimize import minimize
NV, IDX, pf1 = M.NV, M.IDX, M.pf1
BASE = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "quantum2_0.2355004786.npy"))
REF = 0.2355004786

def kap(v): return v['l21'] - v['c1'] + v['c20']
def P_(v): return -pf1(v['b'], v['c'])

def evaluate(x, e, pi):
    """Direct (non-epigraph) cost of a point: max of all terms, m = min(kappa, P)."""
    v = M.unpack(x); k = max(kap(v), 0.0); P = P_(v); m = min(k, P)
    search = 0.5*v['l10'] + 0.5*max(v['c20'] - v['l31'], 0) + 0.5*max(-kap(v), 0) + 0.5*P - (1 - e)*m
    terms = M.classical_lists(v, True) + [search]
    if e < 1 and k > 0: terms.append(v['l21'] + (pi - 1)*k)
    return max(terms), dict(kappa=kap(v), P=P, m=m, search=search, l21=v['l21'], l10=v['l10'],
                            build=max(M.classical_lists(v, True)), qracm=max(M.memory(x), v['l21'] + (pi-1)*k))

def solve(e, pi, kappa=None, x0=None):
    # z = [x, T, u1, m]
    def V(z): return M.unpack(z[:NV])
    cons = [{'type': 'eq', 'fun': lambda z: np.array(M.structural_eq(V(z)))},
            {'type': 'ineq', 'fun': lambda z: np.array(M.structural_ineq(V(z)))}]
    if kappa is None:
        cons.append({'type': 'ineq', 'fun': lambda z: kap(V(z))})
    else:
        cons.append({'type': 'eq', 'fun': lambda z: kap(V(z)) - kappa})
    def tt(z):
        v = V(z); T, u1, m = z[NV:]
        s = [T - t for t in M.classical_lists(v, True)]
        s += [T - (0.5*v['l10'] + 0.5*u1 + 0.5*P_(v) - (1 - e)*m),
              u1 - (v['c20'] - v['l31']), kap(v) - m, P_(v) - m,
              T - (v['l21'] + (pi - 1)*kap(v))]
        return np.array(s)
    cons.append({'type': 'ineq', 'fun': tt})
    bnds = [(0, 1)]*NV + [(0, 1), (0, 1), (0, 0.2)]
    z0 = np.concatenate([BASE if x0 is None else x0, [0.24, 0.0, 0.0]])
    r = minimize(lambda z: z[NV], z0, method='SLSQP', bounds=bnds, constraints=cons,
                 options={'maxiter': 3000, 'ftol': 1e-15})
    x = np.clip(r.x[:NV], 0, 1)
    viol = M.violation(x)
    if kappa is not None: viol = max(viol, abs(kap(M.unpack(x)) - kappa))
    return evaluate(x, e, pi)[0], viol, x

def best(e, pi, kappa=None, starts=40, seed=0):
    rng = np.random.default_rng(seed); out = None
    for s in range(starts):
        x0 = BASE if s == 0 else np.clip(BASE + rng.normal(0, 0.01 if s < starts//2 else 0.03, NV), 0, 1)
        try: t, viol, x = solve(e, pi, kappa, x0)
        except Exception: continue
        if viol < 1e-9 and (out is None or t < out[0]): out = (t, x)
    return out
