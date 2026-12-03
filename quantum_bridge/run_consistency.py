from qbridge import *
import lsf_exponent as S
from math import sqrt
def alpha_bbss(x):
    v = M.unpack(x); b, c = v['b'], v['c']
    return sqrt(c*b/((1-c)*(1-b)))   # |normalized correlation| of a disjoint weight-c / weight-b pair
print(f"BBSS optimum: b={M.unpack(BASE)['b']:.5f} c={M.unpack(BASE)['c']:.5f} alpha={alpha_bbss(BASE):.4f}")
# self-consistent loop: e, pi evaluated at the actual r = m/P and alpha of the re-optimized point
for mode in ["q_cand", "q_all"]:
    for cap in [1.25, 1.5, 2.0]:
        al, r = 0.1675, 1.0
        for it in range(4):
            e, pi = S.pair_e(al, r, mode, cap)
            t, x = best(e, pi, starts=30)
            d = evaluate(x, e, pi)[1]
            al, r = alpha_bbss(x), max(d['m']/d['P'], 0.05)
        print(f"{mode:7s} pi_cap={cap}: alpha={al:.4f} r={r:.3f} e={e:.4f} pi={pi:.4f} T={t:.10f} "
              f"({t-REF:+.2e}) kappa={d['kappa']:.5f}", flush=True)
