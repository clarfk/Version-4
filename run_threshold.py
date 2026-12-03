from qbridge import *
# threshold e*: largest e with T < REF - 1e-9, for preprocessing pi. Gain checked over fixed small kappa
# values and free kappa (the problem is non-convex in kappa).
def bestT(e, pi):
    ts = []
    for k in [0.001, 0.003, 0.006, 0.01, 0.015, 0.02, 0.03]:
        o = best(e, pi, kappa=k, starts=8)
        if o: ts.append((o[0], k))
    o = best(e, pi, starts=12)
    if o: ts.append((o[0], evaluate(o[1], e, pi)[1]['kappa']))
    return min(ts)
for pi in [1.0, 1.1, 1.25, 1.5, 2.0]:
    lo, hi = 0.5, 1.0     # T(lo) < REF assumed; find largest e with gain
    if bestT(lo, pi)[0] >= REF - 1e-9:
        print(f"pi={pi}: no gain even at e=0.5"); continue
    for _ in range(14):
        mid = 0.5*(lo + hi)
        if bestT(mid, pi)[0] < REF - 1e-9: lo = mid
        else: hi = mid
    t, k = bestT(lo, pi)
    print(f"pi={pi:4.2f}: gain iff e < {hi:.4f}   (at e={lo:.4f}: T={t:.10f}, kappa={k:.4f})", flush=True)
# marginal analysis at kappa -> 0+, pi = 1: dT/dkappa
for e in [1.0, 0.97, 0.9]:
    t1 = best(e, 1.0, kappa=1e-3, starts=10)[0]
    print(f"slope dT/dkappa at kappa=0+, e={e}: {(t1-REF)/1e-3:+.4f}")
