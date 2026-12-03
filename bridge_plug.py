"""Plug the 0/1 type-filter e(kappa, pi) into the quantum bridge (../quantum_bridge/qbridge.py, unchanged).
For each pi cap and fixed kappa: e, pi from best_e2 (K=2, saturated in scan2) at that kappa and the point's (b,c);
qbridge.best(e, pi, kappa) re-optimises BBSS. Then a consistency pass: e recomputed at the solution's own (b,c)."""
import sys, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from qbridge import best, evaluate, REF, M, BASE
from zopt import best_e2
from zfilt import h2
cap = float(sys.argv[1]); out = {}
def efor(b, c, kappa, mode):
    o = best_e2(b, c, kappa, cap, 2, mode, starts=10, seed=2)   # zfilt convention (stored=b, query=c): true sides
    return o[0]['e_raw'], o[0]['pi']
for mode in ["q_cand", "q_all"]:
    v0 = M.unpack(BASE); rows = []
    for kappa in [0.004, 0.006, 0.008, 0.010, 0.012, 0.014, 0.016, 0.018, 0.021, 0.025]:
        e, pi = efor(v0['b'], v0['c'], kappa, mode)
        if e >= 1: continue
        o = best(e, pi, kappa=kappa, starts=10)
        if o is None: continue
        t, x = o; v = M.unpack(x)
        e2, pi2 = efor(v['b'], v['c'], kappa, mode)               # consistency at the solution's weights
        t2 = evaluate(x, e2, pi2)[0]
        rows.append(dict(kappa=kappa, e=e, pi=pi, T=t, e_cons=e2, pi_cons=pi2, T_cons=t2, b=v['b'], c=v['c']))
        print(f"cap={cap} {mode} kappa={kappa:.3f}: e={e:.4f} pi={pi:.3f} T={t:.10f} ({t-REF:+.2e}) | at solution "
              f"b={v['b']:.4f} c={v['c']:.4f}: e={e2:.4f} pi={pi2:.3f} T={t2:.10f} ({t2-REF:+.2e})", flush=True)
    bb = min(rows, key=lambda r: max(r['T'], r['T_cons']))
    print(f"BEST cap={cap} {mode}: kappa={bb['kappa']} e={bb['e']:.4f} pi={bb['pi']:.3f} "
          f"T={max(bb['T'], bb['T_cons']):.10f} ({max(bb['T'], bb['T_cons'])-REF:+.2e})", flush=True)
    out[mode] = rows
json.dump(out, open(f"bridge_cap{cap}.json", "w"), indent=1, default=float)
