"""Per-join cost dump: baseline vs join-5-only boost (delta=1e-4, kappa=0, floor 'aug').
usage: /workspace/subsetsum/jt5venv/bin/python verify_join5.py   (run in filter_target/, needs /tmp/v4check clone)
Prints (and writes verify_join5.json):
  A. model terms (ftmodel, bonus included) for baseline, boosted, plus two no-reoptimisation counterfactuals
  B. decomposition L, ell, a, bx, by, bucketL, bucketR, check, Lout per join (bonus added at join 5 as injected)
  C. which tree / label parameters moved, grouped by join
"""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/v4check/checking_vs_output'); sys.path.insert(0, '/tmp/v4check/scripts')
import cvo
from ftmodel import build
from ksolve import Solver

D = 1e-4
base = np.load('ladders/j5_b0_aug_d0.npy'); boost = np.load('ladders/j5_b0_aug_d0.0001.npy')

def terms(xf, bonus):
    S, m = build(6, bonus, 'aug'); sv = Solver(m, S)
    c, t, f = sv.parts(xf)
    return dict(zip(m.term_names, map(float, t))), float(max(t)), float(min(c.min(), f.min()))

cases = {
 'A baseline (no boost)':              (base,  {}),
 'B boosted + re-optimised':           (boost, {5: (D, D, 0.0)}),
 'C baseline x + boost, NOT re-opt':   (base,  {5: (D, D, 0.0)}),
 'D boosted x, boost REMOVED':         (boost, {}),
}
res = {}
for k, (xf, b) in cases.items():
    res[k] = terms(xf, b)
names = list(res['A baseline (no boost)'][0])
print('== A. model terms (exponent), time = max over all terms')
hdr = list(res)
print(f"{'term':34s}" + ''.join(f'{h[:1]:>13s}' for h in hdr) + '   B-A')
for n in names:
    if n.startswith('join') or n.startswith('level'):
        print(f'{n:34s}' + ''.join(f'{res[h][0][n]:13.9f}' for h in hdr) + f"{res[hdr[1]][0][n]-res[hdr[0]][0][n]:+.2e}")
for h in hdr: print(h, 'time = %.10f  worst constraint %.2e' % (res[h][1], res[h][2]))

print('\n== B. decomposition per join (bonus added to bx,by at join 5 in boosted case)')
dec = {}
for tag, xf, bonus in (('baseline', base, 0.0), ('boosted', boost, D)):
    import tempfile, os
    from jointtrees import Witness
    from jointtrees.optimizer import SearchSpace
    d = json.load(open('/tmp/v4check/base/subsetsum_digits-3to3_d6_parts2.json'))
    w6 = Witness.from_dict(d['witness']); S = SearchSpace(w6.problem, w6.tree, None)
    from kmodel import KCompiled
    m = KCompiled(S, 6)
    x, th = xf[:m.n], xf[m.n:]
    w = Witness(w6.problem, w6.tree, None, S.paper(x)[0], None, {'note': 'x'})
    p = os.path.join(tempfile.mkdtemp(), 'w.json'); w.save(p)
    ev = Witness.load(p).evaluate()
    rows, runs = cvo.terms_of(ev, th, m, 6)
    for r in rows:
        if r['nofilter']: continue
        if r['join'] == 5 and bonus:
            r['bx'] += bonus; r['by'] += bonus
            r['bucketL'] -= bonus; r['bucketR'] -= bonus; r['check'] -= 2 * bonus
        r['time'] = max(r['bucketL'], r['bucketR'], r['check'], r['Lout'] if r['Lout'] is not None else -1e9) + r['delta']
    rows = [r for r in rows if not r['nofilter']]
    dec[tag] = rows
    print(f'-- {tag}: feasible={ev.feasible}')
    print('join |      L        ell        a          bx         by       | bucketL    bucketR    check      Lout     | join max   (a-bx)')
    for r in rows:
        lo = 'n/a' if r['Lout'] is None else f"{r['Lout']:.7f}"
        print(f"  {r['join']}  | {r['L']:.7f} {r['ell']:.7f} {r['a']:.7f} {r['bx']:.7f} {r['by']:.7f} | {r['bucketL']:.8f} {r['bucketR']:.8f} {r['check']:.8f} {lo:>9s} | {r['time']:.9f} {r['a']-r['bx']:+.6f}")
print('\n== B2. boosted minus baseline per join (L, ell, a, bx, by, bucketL, check, Lout, max)')
for rb, rn in zip(dec['baseline'], dec['boosted']):
    lo = '   n/a   ' if rb['Lout'] is None else f"{rn['Lout']-rb['Lout']:+.2e}"
    print(f"  join {rb['join']}: " + ' '.join(f"{k}={rn[k]-rb[k]:+.2e}" for k in ('L','ell','a','bx','by','bucketL','bucketR','check','time')) + f' Lout={lo}')

print('\n== C. parameter shifts, boosted - baseline (max abs change per group)')
n = 247
dx = boost[:n] - base[:n]; dth = boost[n:] - base[n:]
S, m = build(6, {}, 'aug')
grp = {}
for p, v in zip(S.paths, dx):
    g = f'ell(join {p[1]})' if p[0] == 'ell' else (f'join {p[1]}' if p[0] == 'joins' else 'parts/other')
    grp.setdefault(g, []).append(abs(v))
for g in sorted(grp): print(f'  tree vars  {g:12s} n={len(grp[g]):3d} max|d|={max(grp[g]):.3e}')
per = m.per
for k, key in enumerate(m.keys):
    print(f'  K-label theta join {key[0]} {key[1]}: max|d|={abs(dth[k*per:(k+1)*per]).max():.3e}')
json.dump(dict(model_terms={k: dict(terms=v[0], time=v[1], worst=v[2]) for k, v in res.items()}, decomposition=dec),
          open('verify_join5.json', 'w'), indent=1, default=float)
