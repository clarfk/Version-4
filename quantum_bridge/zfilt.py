"""Exact large-deviation (method of types) exponents for 0/1 filter families, disjoint-pair search.
All exponents log2(.)/n.  Query x (in superposition, BBSS list L20) has weight c; stored y (L21) has weight b.
Valid pair: supports disjoint.  Bucket: k = 2^(kappa n) uniformly random weight-b vectors.

General type filter with K labels: u in [K]^n of fixed type mu. A(x): joint type(x,u) = tau; B(y): joint type(y,u) = sigma.
  p_q = 2^-n I(X;U)_tau,  p_s = 2^-n I(Y;U)_sigma  (exact exponents: #u with given conditional type / #u of type mu)
  p_both >= 2^-n I(XY;U)_rho for ANY rho(x,y,u) with valid (x,y)-marginal and (x,u),(y,u) marginals tau,sigma
     (equality for the minimising rho; we optimise over rho, so the reported value is achievable / conservative)
  p_rand = p_q * p_s exactly (y' uniform of weight b, independent of x,u; Pr[B(y')|u] = p_s for every u of type mu)
LSF: N = 1/p_both filters. Per query: decode N p_q filters, N k p_q p_s random candidates.
  dec = Ib - Iq, cand = kappa + Ib - Iq - Is, prep (and QRACM) per bucket = kappa + Ib - Is  -> pi = 1 + (Ib - Is)/kappa
  q_cand (realistic, as lsf_exponent.py): Q = max(dec, cand/2, 0);  q_all (optimistic): Q = max(dec, cand, 0)/2
  e = 1/2 + Q/kappa, capped at 1 (plain Grover in the bucket)."""
import numpy as np
from math import log2
from scipy.optimize import minimize

def H(p):
    p = np.asarray(p, float).ravel(); p = p[p > 1e-300]
    return float(-(p*np.log2(p)).sum())
def h2(x): return H([x, 1-x])

def MI(J):   # mutual information of a 2-D joint distribution (rows, cols)
    return H(J.sum(1)) + H(J.sum(0)) - H(J)

def exps(rho):
    """rho: array (3,K) over (x,y) in [(1,0),(0,1),(0,0)] x labels. Returns Iq, Is, Ib (log2/n)."""
    tau = np.vstack([rho[2] + rho[1], rho[0]])            # x=0 rows: (0,1),(0,0); x=1: (1,0)
    sig = np.vstack([rho[2] + rho[0], rho[1]])            # y=0: (1,0),(0,0); y=1: (0,1)
    return MI(tau), MI(sig), MI(rho)

def costs(rho, kappa, mode="q_cand"):
    Iq, Is, Ib = exps(rho)
    dec = Ib - Iq; cand = kappa + Ib - Iq - Is; prep = Ib - Is
    Q = max(dec, cand/2, 0) if mode == "q_cand" else max(dec, cand, 0)/2
    return dict(Iq=Iq, Is=Is, Ib=Ib, dec=dec, cand=cand, e=min(0.5 + Q/kappa, 1.0), e_raw=0.5 + Q/kappa,
                pi=1 + prep/kappa)

def build(theta, b, c, K):
    th = theta.reshape(3, K)
    w = np.exp(th - th.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
    return w * np.array([[c], [b], [1-b-c]])

def best_e(b, c, kappa, pi_cap, K, mode="q_cand", starts=60, seed=0):
    """Minimise e over K-label type filters with pi <= pi_cap. Epigraph: min t s.t. t >= dec, cand/2 (or /2 forms)."""
    rng = np.random.default_rng(seed); out = None
    for s in range(starts):
        th0 = rng.normal(0, 2.5, 3*K)
        def obj(th):
            d = costs(build(th, b, c, K), kappa, mode); return d['e_raw']
        cons = [{'type': 'ineq', 'fun': lambda th: pi_cap - costs(build(th, b, c, K), kappa, mode)['pi']}]
        try:
            r = minimize(obj, th0, method='SLSQP', constraints=cons, options={'maxiter': 600, 'ftol': 1e-12})
        except Exception:
            continue
        d = costs(build(r.x, b, c, K), kappa, mode)
        if d['pi'] <= pi_cap + 1e-9 and (out is None or d['e_raw'] < out[0]['e_raw']):
            out = (d, build(r.x, b, c, K))
    return out

def containment(b, c, kappa, s, mode="q_cand"):
    """Plain containment: |S| = s n, A(x): x cap S empty, B(y): S subset y.  Closed form (binomial exponents)."""
    Is = h2(s) - b*h2(s/b)                 # -log2 C(bn,sn)/C(n,sn)
    Iq = h2(s) - (1-c)*h2(s/(1-c))         # -log2 C((1-c)n,sn)/C(n,sn)
    Ib = Is                                # S subset y subset complement(x)  =>  A(x) automatic
    dec = Ib - Iq; cand = kappa + Ib - Iq - Is
    Q = max(dec, cand/2, 0) if mode == "q_cand" else max(dec, cand, 0)/2
    return dict(Iq=Iq, Is=Is, Ib=Ib, e=min(0.5+Q/kappa, 1), e_raw=0.5+Q/kappa, pi=1.0, s=s)

def containment_rho(b, c, s):
    """Same filter as a K=2 type filter (label 1 = in S): rho rows (1,0),(0,1),(0,0)."""
    return np.array([[c, 0.0], [b - s, s], [1-b-c, 0.0]])
