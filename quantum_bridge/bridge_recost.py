"""Claude's independent BBSS 2020 Sect. 4.3 model (bbss_exact.py) with the quantum bridge in the search term:
kappa = l12 - (c1 - c02), P = -pf1(b,c), m = min(kappa, P);
search = 1/2 (l01 + max(c02-l13,0) + max(-kappa,0) + P) - (1-e) m ;  build term l12 + (pi-1) kappa when e < 1."""
import sys, numpy as np
from scipy.optimize import minimize
def h(x):
    x = np.clip(x, 1e-15, 1-1e-15); return -x*np.log2(x)-(1-x)*np.log2(1-x)
def binf(w, z): return w*h(z/w) if w > 0 else 0.0
def pf1(x, y): return binf(1-x, y) - h(y)
def model(v, e, pi):
    a, b, l03, l13, l23, l43, c1, c02, c12 = v; c = 0.5 - b - 2*a
    l02 = l03+l13-c02; l12 = 2*l23-c02; l22 = 2*l43-c12
    l01 = l02+l12-c1+c02+pf1(b,c); l11 = 2*l22-c1+c12+pf1(a,a)
    eq = l01+l11-(1-c1)+pf1(b+c,2*a)
    ineq = [h(c)-l03-l13, h(b)/2-l23, h(a)/2-l43, h(c)-c02-l02, h(b)-c02-l12, h(a)-c12-l22,
            h(b+c)-c1-l01, h(2*a)-c1-l11, c1-c02, c1-c12, c, a, b, l03, l13, l23, l43, c02, c12, l02, l12, l22, l01, l11]
    kap = l12 - c1 + c02; P = -pf1(b, c); m = min(max(kap, 0.0), P)
    search = 0.5*(l01 + max(c02-l13,0) + max(-kap,0) + P) - (1-e)*m
    terms = [l43, l23, l13, 2*l23-c02, 2*l43-c12, 2*l22-c1+c12+0.5*pf1(a,a), search]
    if e < 1: terms.append(l12 + (pi-1)*max(kap, 0.0))
    return terms, eq, ineq, dict(kappa=kap, P=P, b=b, c=c)
def solve(e, pi, starts=60, seed=0):
    rng = np.random.default_rng(seed); best = None
    for s in range(starts):
        v0 = np.r_[rng.uniform(.05,.12), rng.uniform(.05,.15), rng.uniform(.2,.6), rng.uniform(.1,.3), rng.uniform(.1,.3),
                   rng.uniform(.1,.3), rng.uniform(.2,.6), rng.uniform(.0,.3), rng.uniform(.0,.3)]
        cons = [{'type':'eq','fun':lambda z: model(z[:-1],e,pi)[1]},
                {'type':'ineq','fun':lambda z: np.array(model(z[:-1],e,pi)[2])},
                {'type':'ineq','fun':lambda z: z[-1]-np.array(model(z[:-1],e,pi)[0])}]
        r = minimize(lambda z: z[-1], np.r_[v0, 0.3], constraints=cons, method='SLSQP', options={'maxiter':800,'ftol':1e-13})
        t, q, iq, d = model(r.x[:-1], e, pi)
        if abs(q) < 1e-9 and min(iq) > -1e-9:
            T = max(t)
            if best is None or T < best[0]: best = (T, r.x[:-1], d)
    return best
if __name__ == '__main__':
    e, pi = float(sys.argv[1]), float(sys.argv[2])
    T, v, d = solve(e, pi)
    print(f'e={e} pi={pi}: T={T:.7f} gain {T-0.2355004786:+.2e} kappa {d["kappa"]:.4f} (b={d["b"]:.4f}, c={d["c"]:.4f})', flush=True)
