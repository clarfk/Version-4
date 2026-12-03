"""Epigraph optimiser for K-label type filters (see zfilt.py). min t s.t. t >= dec/kappa, t >= cand/(2 kappa)
(q_cand) [q_all: t >= dec/(2kappa), t >= cand/(2kappa)], pi <= cap.  e = 1/2 + max(t,0)."""
import numpy as np
from scipy.optimize import minimize
from zfilt import build, costs, exps

def best_e2(b, c, kappa, cap, K, mode="q_cand", starts=40, seed=0, warm=()):
    rng = np.random.default_rng(seed); out = None
    inits = [np.asarray(w, float) for w in warm]
    for s in range(starts):
        th = rng.normal(0, 3, 3*K)
        if s % 3 == 1:                    # sparse start: random entries pushed to ~0 (containment-like corners)
            th[rng.random(3*K) < 0.35] = -20
        inits.append(th)
    for th0 in inits:
        def terms(z):
            Iq, Is, Ib = exps(build(z[:-1], b, c, K)); t = z[-1]
            dec = Ib - Iq; cand = kappa + Ib - Iq - Is
            f = 1.0 if mode == "q_cand" else 0.5
            return np.array([t - f*dec/kappa, t - cand/(2*kappa), cap - 1 - (Ib - Is)/kappa])
        d0 = costs(build(th0, b, c, K), kappa, mode)
        z0 = np.append(th0, d0['e_raw'] - 0.5 + 0.01)
        try:
            r = minimize(lambda z: z[-1], z0, method='SLSQP', constraints=[{'type': 'ineq', 'fun': terms}],
                         bounds=[(-40, 40)]*(3*K) + [(-1, 2)], options={'maxiter': 1000, 'ftol': 1e-13})
        except Exception:
            continue
        rho = build(r.x[:-1], b, c, K); d = costs(rho, kappa, mode)
        if d['pi'] <= cap + 1e-8 and (out is None or d['e_raw'] < out[0]['e_raw']):
            out = (d, rho, r.x[:-1].copy())
    return out
