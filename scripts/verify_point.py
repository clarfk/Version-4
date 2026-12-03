"""Independent check of a memory-limited three-set point.
1. The tree part is written out as a Witness (Esser's format), saved, reloaded, and evaluated by Esser's own
   (non-compiled) evaluator: feasibility of every rule including memory <= mu, list sizes L_i, label bits, deficits.
2. The time is recomputed from that evaluation with our numpy filter cost (kit/recost_filters.channel_info), not JAX.
usage: python3 scripts/verify_point.py MU points/point_muMU.npy
(The tree is written to a temporary file; no file in the repository is changed.)"""
import sys, json, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recost_filters import channel_info
from kmodel import KCompiled
from jointtrees import Witness
from jointtrees.optimizer import SearchSpace
import tempfile
MU, F = float(sys.argv[1]), sys.argv[2]
OUT = os.path.join(tempfile.mkdtemp(), 'witness_check.json')
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'base', 'subsetsum_digits-3to3_d6_parts2.json')))
w6 = Witness.from_dict(d['witness'])
S = SearchSpace(w6.problem, w6.tree, MU); m = KCompiled(S, 3)
xf = np.load(F); x, th = xf[:m.n], xf[m.n:]
w = Witness(w6.problem, w6.tree, MU, S.paper(x)[0], None, {'note': 'tree of the three-set memory point; filters in OUT'})
w.save(OUT)
w2 = Witness.load(OUT); ev = w2.evaluate()
print('Esser evaluator: feasible =', ev.feasible)
for v in (ev.violations or [])[:8]: print('  violation', v)
print('memory: max L_i over levels 0..d-1 =', round(max(ev.L[:-1]), 6), ' (bound', MU, ')')
D = list(range(-3, 4)); dd = len(ev.L) - 1; total = 0.0; K = 3
th = th.reshape(len(m.keys), m.per)
for i in range(dd + 1):
    recs = [r for r in ev.joins[i]['filters'] if r['kind'] != 'none'] if ev.joins[i].get('filters') else []
    if (i, 'tree_1') not in m.keys:
        t = ev.T[i] + ev.Delta[i]; total = max(total, t); print(f'join {i}: no filter {t:.9f}'); continue
    a = bx = by = 0.0
    for r in recs:
        J = np.zeros((7, 7))
        for (p, q), v in r['J'].items(): J[D.index(p), D.index(q)] = v
        al, b1, b2 = channel_info(J, th[m.keys.index((i, r['part']))], K)
        a += r['size'] * al; bx += r['size'] * b1; by += r['size'] * b2
    L, ell = ev.L[i - 1], ev.joins[i]['ell']
    terms = [L + a - bx, L + a - by, 2 * L - ell + a - bx - by] + ([ev.L[i]] if i < dd else [])
    t = max(terms) + ev.Delta[i]; total = max(total, t)
    print(f'join {i}: time {t:.9f}  floor slack {min(L - bx, L - by):+.1e}')
print(f'TIME (independent) {total + ev.runs:.10f}')
