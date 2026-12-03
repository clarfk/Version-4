"""Export the raw inputs of a point (joint types, filter parameters, list sizes) to a plain text file,
so another implementation can recompute the time without Python. usage: export_inputs.py MU POINT.npy OUT.txt"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from kmodel import KCompiled
from jointtrees import Witness
from jointtrees.optimizer import SearchSpace
MU, F, OUT = float(sys.argv[1]), sys.argv[2], sys.argv[3]
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'base', 'subsetsum_digits-3to3_d6_parts2.json')
w6 = Witness.from_dict(json.load(open(base))['witness'])
S = SearchSpace(w6.problem, w6.tree, MU); m = KCompiled(S, 3)
xf = np.load(F); x, th = xf[:m.n], xf[m.n:]
ev = Witness(w6.problem, w6.tree, MU, S.paper(x)[0], None, {}).evaluate()
D = list(range(-3, 4)); dd = len(ev.L) - 1; th = th.reshape(len(m.keys), m.per)
out = [f"joins {dd + 1} runs {ev.runs!r}"]
for i in range(dd + 1):
    if (i, 'tree_1') not in m.keys:
        out.append(f"fixed {ev.T[i] + ev.Delta[i]!r}"); continue
    recs = [r for r in ev.joins[i]['filters'] if r['kind'] != 'none']
    Lout = ev.L[i] if i < dd else -1.0
    out.append(f"filtered L {ev.L[i - 1]!r} ell {ev.joins[i]['ell']!r} delta {ev.Delta[i]!r} Lout {Lout!r} parts {len(recs)}")
    for r in recs:
        J = np.zeros((7, 7))
        for (p, q), v in r['J'].items(): J[D.index(p), D.index(q)] = v
        out.append(f"part size {r['size']!r}")
        out.append(" ".join(repr(float(v)) for v in J.ravel()))
        out.append(" ".join(repr(float(v)) for v in th[m.keys.index((i, r['part']))]))
open(OUT, 'w').write("\n".join(out) + "\n")
