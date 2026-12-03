"""Hand check of the plain-containment control (true sides) + exact finite-n binomials (lgamma) + Monte Carlo."""
from math import lgamma, log, log2
import numpy as np
b, c, s = 0.09466, 0.21137, 0.005250
P = 0.034296; kappa = P
def lb(n, k): return (lgamma(n+1) - lgamma(k+1) - lgamma(n-k+1))/log(2)
def h(x): return -x*log2(x) - (1-x)*log2(1-x)
Is = h(s) - b*h(s/b); Iq = h(s) - (1-c)*h(s/(1-c))
print(f"by hand: h(s)={h(s):.6f}  b*h(s/b)={b*h(s/b):.6f}  (1-c)h(s/(1-c))={(1-c)*h(s/(1-c)):.6f}")
print(f"Is={Is:.6f} Iq={Iq:.6f} dec=Is-Iq={Is-Iq:.6f} cand/2=(kappa-Iq)/2={(kappa-Iq)/2:.6f} "
      f"-> Q={max(Is-Iq,(kappa-Iq)/2):.6f}, e = 1/2 + Q/kappa = {0.5+max(Is-Iq,(kappa-Iq)/2)/kappa:.4f}")
for n in [10**4, 10**5, 10**6]:
    S, B, C = round(s*n), round(b*n), round(c*n)
    Is_n = -(lb(B, S) - lb(n, S))/n; Iq_n = -(lb(n-C, S) - lb(n, S))/n
    print(f"n={n}: exact -log2 P(S in y)/n = {Is_n:.6f}, -log2 P(x cap S empty)/n = {Iq_n:.6f}")
# Monte Carlo at n=400: p_both (valid pair) vs p_s, and sanity p_both <= min(p_q,p_s); p_rand ~= p_q p_s
rng = np.random.default_rng(1); n = 400; S, B, C = 3, 38, 85; T = 400000
x = np.zeros(n, bool); x[:C] = True; y = np.zeros(n, bool); y[C:C+B] = True       # disjoint valid pair
yr = np.zeros(n, bool); yr[rng.choice(n, B, replace=False)] = True                  # one random candidate
cq = cs = cb = cr = 0
for _ in range(T):
    u = rng.choice(n, S, replace=False)
    a = not x[u].any(); bb = y[u].all(); br = yr[u].all()
    cq += a; cs += bb; cb += a and bb; cr += a and br
exact_s = 2**(lb(B, S) - lb(n, S)); exact_q = 2**(lb(n-C, S) - lb(n, S))
print(f"MC n=400 |S|=3: p_q={cq/T:.4e} (exact {exact_q:.4e})  p_s={cs/T:.3e} (exact {exact_s:.3e})  "
      f"p_both={cb/T:.3e} (=p_s since S in y => x cap S empty)  p_rand={cr/T:.3e} vs p_q*p_s={exact_q*exact_s:.3e} (one fixed random y, noisy)  check p_both<=min: {cb <= min(cq, cs)}")
