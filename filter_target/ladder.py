"""usage: ladder.py name K start.npy joins mode kappa floor
Walk a ladder of bonus sizes with warm starts. mode 'b': beta_x,beta_y += delta, alpha += kappa*delta.
mode 'a': alpha -= delta only (beta unchanged).  At each rung the WHOLE tree is re-optimised with SLSQP (exact Jacobians),
started from the previous rung's solution.  Stops once the gain exceeds 1.5e-3.  Writes ladders/<name>.json"""
import sys, os, json, time, numpy as np
from ftmodel import build
from ksolve import Solver
name, K, start, joins, mode, kappa, fm = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], float(sys.argv[6]), sys.argv[7]
js = [int(j) for j in joins.split(',')]
LADDER = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2]
os.makedirs('ladders', exist_ok=True)
z = np.load(start); out = []
base = None
for d in [0.0] + LADDER:
    bonus = {j: ((d, d, kappa * d) if mode == 'b' else (0.0, 0.0, -d)) for j in js}
    S, m = build(K, bonus, fm); sv = Solver(m, S)
    t0 = time.time(); best = None; prev = None; zz = z
    for rnd in range(5):
        zz, T, w = sv.solve(zz, maxiter=300, ftol=1e-15, quiet=True)
        if w >= -3e-7 and (best is None or T < best[0]): best = (T, w, zz.copy())
        if prev is not None and abs(T - prev) < 2e-9: break
        prev = T
    if best is None:
        out.append(dict(delta=d, time=None, worst=w, secs=time.time() - t0)); print(name, d, 'infeasible', w, flush=True); break
    T, w, zb = best
    if d == 0.0: base = T
    z = zb; np.save(f'ladders/{name}_d{d:g}.npy', zb)
    out.append(dict(delta=d, time=T, worst=w, gain=base - T, secs=time.time() - t0))
    print(name, f'd={d:g} T={T:.10f} gain={base-T:.3e} worst={w:.1e} {time.time()-t0:.0f}s', flush=True)
    json.dump(dict(name=name, K=K, joins=js, mode=mode, kappa=kappa, floor=fm, rungs=out), open(f'ladders/{name}.json', 'w'))
    if d > 0 and base - T > 1.5e-3: break
