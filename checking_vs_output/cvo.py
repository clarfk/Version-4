"""Checking-vs-output test for the depth-6 tree.

For every join of a point, print
    bucketL = L + a - bx,  bucketR = L + a - by,
    check   = 2L - ell + a - bx - by,  Lout,
and the what-if time if checking is lowered to Lout (other terms held fixed).

Loads points the same way as new_point/recost_k6.py and scripts/verify_point.py.
Needs Esser's jointtrees (with compiled/) and the repo's scripts/ on PYTHONPATH.

usage, from the repo root:

    PYTHONPATH=scripts python3 checking_vs_output/cvo.py
"""
import sys, os, json, tempfile, numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from recost_filters import channel_info
from kmodel import KCompiled, load_three_sets, theta_from_sets
from jointtrees import Witness
from jointtrees.optimizer import SearchSpace

D = list(range(-3, 4))


def terms_of(ev, th, m, K):
    dd = len(ev.L) - 1
    th = np.asarray(th).reshape(len(m.keys), m.per)
    out = []
    for i in range(dd + 1):
        recs = [r for r in ev.joins[i]['filters'] if r['kind'] != 'none'] if ev.joins[i].get('filters') else []
        if (i, 'tree_1') not in m.keys:
            out.append(dict(join=i, nofilter=True, time=ev.T[i] + ev.Delta[i],
                            delta=ev.Delta[i], Lout=ev.L[i] if i < dd else None))
            continue
        a = bx = by = 0.0
        for r in recs:
            J = np.zeros((7, 7))
            for (p, q), v in r['J'].items():
                J[D.index(p), D.index(q)] = v
            al, b1, b2 = channel_info(J, th[m.keys.index((i, r['part']))], K)
            a += r['size'] * al
            bx += r['size'] * b1
            by += r['size'] * b2
        L, ell = ev.L[i - 1], ev.joins[i]['ell']
        out.append(dict(
            join=i, nofilter=False, L=L, ell=ell, a=a, bx=bx, by=by,
            bucketL=L + a - bx, bucketR=L + a - by,
            check=2 * L - ell + a - bx - by,
            Lout=ev.L[i] if i < dd else None, delta=ev.Delta[i],
        ))
    return out, ev.runs


def finish(rows, runs):
    tot = tot_free = tot_lout = 0.0
    for r in rows:
        if r['nofilter']:
            r['t_free'] = r['t_lout'] = r['time']
        else:
            lo = r['Lout'] if r['Lout'] is not None else -1e9
            r['time'] = max(r['bucketL'], r['bucketR'], r['check'], lo) + r['delta']
            r['t_free'] = max(r['bucketL'], r['bucketR'], lo) + r['delta']
            r['t_lout'] = max(r['bucketL'], r['bucketR'], lo) + r['delta']
            r['gap'] = r['check'] - r['Lout'] if r['Lout'] is not None else None
            r['gap_bucket'] = r['check'] - max(r['bucketL'], r['bucketR'])
        tot = max(tot, r['time'])
        tot_free = max(tot_free, r['t_free'])
        tot_lout = max(tot_lout, r['t_lout'])
    return tot + runs, tot_free + runs, tot_lout + runs


def load_npy(npy, K, mu=None):
    d = json.load(open(os.path.join(ROOT, 'base', 'subsetsum_digits-3to3_d6_parts2.json')))
    w6 = Witness.from_dict(d['witness'])
    S = SearchSpace(w6.problem, w6.tree, mu)
    m = KCompiled(S, K)
    xf = np.load(npy)
    x, th = xf[:m.n], xf[m.n:]
    w = Witness(w6.problem, w6.tree, mu, S.paper(x)[0], None, {'note': 'x'})
    path = os.path.join(tempfile.mkdtemp(), 'w.json')
    w.save(path)
    ev = Witness.load(path).evaluate()
    return ev, th, m


def load_base():
    path = os.path.join(ROOT, 'base', 'subsetsum_digits-3to3_d6_parts2.json')
    S, x, sets = load_three_sets(path)
    m = KCompiled(S, 3)
    th = theta_from_sets(m, sets)
    ev = Witness.from_dict(json.load(open(path))['witness']).evaluate()
    return ev, th, m


if __name__ == '__main__':
    pts = [
        ('six-label K=6', *load_npy(os.path.join(ROOT, 'new_point', 'point_K6_0.260209839070.npy'), 6), 6),
        ('three-set comparison point', *load_base(), 3),
    ]
    for mu in ['0.2400', '0.2375', '0.2350', '0.2325', '0.2300', '0.2275', '0.2250', '0.2200', '0.2175']:
        pts.append((f'memory {mu} (K=3)',
                    *load_npy(os.path.join(ROOT, 'points', f'point_mu{mu}.npy'), 3, float(mu)), 3))
    allres = []
    for name, ev, th, m, K in pts:
        rows, runs = terms_of(ev, th, m, K)
        tot, tfree, tlout = finish(rows, runs)
        allres.append(dict(name=name, feasible=bool(ev.feasible), runs=runs,
                           total=tot, whatif_free=tfree, whatif_lout=tlout, rows=rows))
        print(f'\n== {name}: feasible={ev.feasible} runs={runs:.9f} '
              f'TIME={tot:.10f}  what-if(checking -> Lout)={tlout:.10f}  '
              f'what-if(checking free)={tfree:.10f}')
        for r in rows:
            if r['nofilter']:
                print(f"  join {r['join']}: no filter, time {r['time']:.9f}")
                continue
            lo = 'None' if r['Lout'] is None else f"{r['Lout']:.9f}"
            gp = 'n/a' if r['gap'] is None else f"{r['gap']:+.6f}"
            print(f"  join {r['join']}: bucketL {r['bucketL']:.9f} bucketR {r['bucketR']:.9f} "
                  f"check {r['check']:.9f} Lout {lo} gap(check-Lout) {gp} "
                  f"gap(check-bucket) {r['gap_bucket']:+.2e} time {r['time']:.9f}")
    out = os.path.join(os.path.dirname(__file__), 'results.json')
    json.dump(allres, open(out, 'w'), indent=1, default=float)
    print('\nwrote', out)
