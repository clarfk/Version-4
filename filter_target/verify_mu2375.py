"""μ=0.2375 (K=3 memory point) per-join dump, frozen what-ifs, optional re-opt.
usage: /workspace/subsetsum/jt5venv/bin/python verify_mu2375.py [reopt]
  default: dump + frozen tests only
  reopt: also re-optimise selected bonuses (slow)
"""
import sys, os, json, time, tempfile, numpy as np
sys.path.insert(0, '/tmp/v4check/checking_vs_output')
sys.path.insert(0, '/tmp/v4check/scripts')
import cvo
from ftmodel import build
from ksolve import Solver
from jointtrees import Witness
from jointtrees.optimizer import SearchSpace
from kmodel import KCompiled

MU = 0.2375
D = 1e-4
XF = np.load('/tmp/v4check/points/point_mu0.2375.npy')
ROOT = '/tmp/v4check'

def model_terms(xf, joins, floor='aug'):
    bonus = {j: (D, D, 0.0) for j in joins}
    S, m = build(3, bonus, floor, mu=MU)
    sv = Solver(m, S)
    c, t, f = sv.parts(xf)
    return dict(zip(m.term_names, map(float, t))), float(max(t)), float(min(c.min(), f.min() if len(f) else 0)), float(c.min()), float(f.min() if len(f) else 0)

def decomp(xf):
    d = json.load(open(ROOT + '/base/subsetsum_digits-3to3_d6_parts2.json'))
    w6 = Witness.from_dict(d['witness'])
    S = SearchSpace(w6.problem, w6.tree, MU)
    m = KCompiled(S, 3)
    x, th = xf[:m.n], xf[m.n:]
    w = Witness(w6.problem, w6.tree, MU, S.paper(x)[0], None, {'note': 'x'})
    p = os.path.join(tempfile.mkdtemp(), 'w.json'); w.save(p)
    ev = Witness.load(p).evaluate()
    rows, runs = cvo.terms_of(ev, th, m, 3)
    mem = max(ev.L[:-1])
    return rows, runs, ev.feasible, mem

def join_max_from_terms(terms):
    out = {}
    for j in range(1, 7):
        keys = [k for k in terms if k.startswith(f'join {j}:') and 'output' not in k]
        # include Lout as it can bind
        allk = [k for k in terms if k.startswith(f'join {j}:')]
        out[j] = {k.split(': ',1)[1]: terms[k] for k in allk}
        out[j]['max'] = max(terms[k] for k in allk)
        out[j]['max_no_Lout'] = max(terms[k] for k in keys)
    return out

print('== 0. baseline model terms and decomposition (μ=0.2375, K=3)')
terms0, T0, w0, c0, f0 = model_terms(XF, [])
print(f'baseline TIME={T0:.12f} worst={w0:.3e} cons={c0:.3e} floor={f0:.3e}')
for n, v in terms0.items():
    print(f'  {n:40s} {v:.10f}')
rows, runs, feas, mem = decomp(XF)
print(f'decomp: feasible={feas} runs={runs} max L (memory)={mem:.10f} bound={MU}')
print('join |      L        ell        a          bx         by     slack(L-bx) | bucketL    bucketR    check      Lout      | join max')
dec_rows = []
for r in rows:
    if r.get('nofilter'):
        print(f"  {r['join']}  | no filter, time {r['time']:.10f}")
        continue
    slack = min(r['L']-r['bx'], r['L']-r['by'])
    lo = 'n/a' if r['Lout'] is None else f"{r['Lout']:.8f}"
    mx = max(r['bucketL'], r['bucketR'], r['check'], r['Lout'] if r['Lout'] is not None else -1e9) + r['delta']
    print(f"  {r['join']}  | {r['L']:.8f} {r['ell']:.8f} {r['a']:.8f} {r['bx']:.8f} {r['by']:.8f} {slack:+.2e} | {r['bucketL']:.10f} {r['bucketR']:.10f} {r['check']:.10f} {lo:>10s} | {mx:.10f}")
    dec_rows.append(r)

# Frozen tests
configs = [
    ('frozen j5 only (our numbering)', [5]),
    ('frozen j6 only (Claude join 5, if 0-based offset)', [6]),
    ('frozen our {4,5,6} = Claude {3,4,5}', [4,5,6]),
    ('frozen our {3,4,5,6} = Claude {2,3,4,5} four tied', [3,4,5,6]),
    ('frozen our {2,3,4,5} literal', [2,3,4,5]),
]
print('\n== 1. FROZEN what-if (same x, bonus on, no re-opt). Time = max of model terms.')
print(f'{"case":55s} {"TIME":>14s} {"cut":>12s} {"worst":>10s} {"floor":>10s}')
frozen = {}
for name, js in configs:
    terms, T, w, c, f = model_terms(XF, js)
    cut = T0 - T
    print(f'{name:55s} {T:14.12f} {cut:12.3e} {w:10.2e} {f:10.2e}')
    jm = join_max_from_terms(terms)
    frozen[name] = dict(joins=js, time=T, cut=cut, worst=w, cons=c, floor=f,
                        join_max={str(j): jm[j]['max'] for j in jm}, terms=terms)
    print('    join maxes:', ' '.join(f'{j}:{jm[j]["max"]:.10f}' for j in range(1,7)))

out = dict(baseline=dict(time=T0, worst=w0, cons=c0, floor=f0, terms=terms0, memory=mem, feasible=feas, runs=runs),
           frozen=frozen)
json.dump(out, open('verify_mu2375.json', 'w'), indent=1, default=float)

if 'reopt' not in sys.argv:
    print('\n(skipping re-opt; pass "reopt" to run)')
    sys.exit(0)

def reopt(joins, tag, floor='aug', rounds=5):
    bonus = {j: (D, D, 0.0) for j in joins}
    S, m = build(3, bonus, floor, mu=MU)
    sv = Solver(m, S)
    z = XF.copy(); best = None; hist = []; t0 = time.time()
    Tstart, wstart = sv.time(z)
    for rnd in range(rounds):
        z, T, w = sv.solve(z, maxiter=300, ftol=1e-15, quiet=True)
        hist.append((T, w))
        print(f'  {tag} rnd {rnd}: T={T:.12f} worst={w:.2e} {time.time()-t0:.0f}s', flush=True)
        if w >= -5e-8 and (best is None or T < best[0]):
            best = (T, w, z.copy())
        if len(hist) > 1 and abs(hist[-1][0] - hist[-2][0]) < 2e-9:
            break
    Tbest = None if best is None else best[0]
    wbest = None if best is None else best[1]
    if best is not None:
        np.save(f'ladders/mu2375_{tag}.npy', best[2])
        terms, Tm, wm, cm, fm = model_terms(best[2], joins, floor)
        jm = join_max_from_terms(terms)
    else:
        terms, Tm, wm, cm, fm, jm = None, None, None, None, None, None
    res = dict(joins=joins, floor=floor, start_time=Tstart, start_worst=wstart, hist=hist,
               best_time=Tbest, best_worst=wbest, cut=None if Tbest is None else T0-Tbest,
               secs=time.time()-t0, join_max=None if jm is None else {str(j): jm[j]['max'] for j in jm})
    print(f'  {tag} DONE best={Tbest} cut={res["cut"]} {res["secs"]:.0f}s', flush=True)
    return res

print('\n== 2. RE-OPT (SLSQP, whole tree + K=3 labels, μ=0.2375, floor aug, κ=0, Δ=1e-4)')
reopt_res = {}
for name, js, tag in [
    ('reopt j5 only', [5], 'j5_b0_aug'),
    ('reopt j6 only', [6], 'j6_b0_aug'),
    ('reopt {4,5,6}', [4,5,6], 'j456_b0_aug'),
    ('reopt {3,4,5,6} four tied', [3,4,5,6], 'j3456_b0_aug'),
]:
    print(f'-- {name}', flush=True)
    reopt_res[name] = reopt(js, tag)
out['reopt'] = reopt_res
json.dump(out, open('verify_mu2375.json', 'w'), indent=1, default=float)
print('wrote verify_mu2375.json')
