"""usage: run_one.py tag K start.npy joins(comma|none) delta kappa floor_mode
Inject bonus (delta to beta_x and beta_y at each listed join, kappa*delta to alpha), then re-optimise the WHOLE tree
(247 tree variables + all K-label filter parameters) with SLSQP (exact JAX Jacobians), restarting until the time stops moving.
Writes results/<tag>.json and .npy.  Feasible = worst constraint >= -5e-8 (the K=6 start itself has margins ~1e-10)."""
import sys, os, json, time, numpy as np
from ftmodel import build
from ksolve import Solver
tag, K, start, joins, delta, kappa, fm = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], float(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
js = [int(j) for j in joins.split(',')] if joins not in ('', 'none') else []
bonus = {j: (delta, delta, kappa * delta) for j in js}
S, m = build(K, bonus, fm); sv = Solver(m, S)
xf = np.load(start)
T0, w0 = sv.time(xf); t0 = time.time(); hist = [(T0, w0)]; z = xf; best = None
for rnd in range(6):
    z, T, w = sv.solve(z, maxiter=300, ftol=1e-15, quiet=True)
    hist.append((T, w))
    if w >= -5e-8 and (best is None or T < best[0]): best = (T, w, z.copy())
    if len(hist) > 2 and abs(hist[-1][0] - hist[-2][0]) < 2e-9: break
os.makedirs('results', exist_ok=True)
res = dict(tag=tag, K=K, joins=js, delta=delta, kappa=kappa, floor=fm, start_time=T0, start_worst=w0, hist=hist,
           best_time=None if best is None else best[0], best_worst=None if best is None else best[1], secs=time.time() - t0)
json.dump(res, open(f'results/{tag}.json', 'w'))
if best is not None: np.save(f'results/{tag}.npy', best[2])
print(tag, 'T0=%.10f' % T0, 'best=', None if best is None else '%.10f' % best[0], '%.0fs' % res['secs'], flush=True)
