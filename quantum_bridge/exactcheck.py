"""Hand/exact check of the optimal K=2 filter at pi<=1.22 (true sides, q_cand, r=1): exact finite-n multinomials."""
import json, numpy as np
from math import lgamma, log
from zfilt import costs, h2
b, c = 0.09466, 0.21137; P = -((1-c)*h2(b/(1-c)) - h2(b))
from zopt import best_e2
d, rho, _ = best_e2(b, c, P, 1.22, 2, "q_cand", starts=12, seed=2); lab = int(np.argmin(rho.sum(0)))    # filter label = the rarer label (u_i = 1)
a, be, g = rho[0, lab], rho[1, lab], rho[2, lab]                # u-density on x-only, y-only, neither positions
print("rho (rows x-only, y-only, neither; cols labels):\n", np.round(rho, 6))
print(f"filter u (subset): density on x-positions {a/c:.4f}, on y-positions {be/b:.4f}, elsewhere {g/(1-b-c):.4f};"
      f" |u|/n = {a+be+g:.6f}")
print(f"formula: Iq={d['Iq']:.6f} Is={d['Is']:.6f} Ib={d['Ib']:.6f} e={d['e_raw']:.4f} pi={d['pi']:.4f}")
def lb(n, k): return (lgamma(n+1) - lgamma(k+1) - lgamma(n-k+1))/log(2)
for n in [10**4, 10**5, 10**6, 10**7]:
    C, B = round(c*n), round(b*n); A, Bt, G = round(a*n), round(be*n), round(g*n); U = A + Bt + G
    tot = lb(n, U)
    Ib = -(lb(C, A) + lb(B, Bt) + lb(n-B-C, G) - tot)/n           # |u cap x|=A and |u cap y|=Bt, fixed disjoint x,y
    Iq = -(lb(C, A) + lb(n-C, U-A) - tot)/n
    Is = -(lb(B, Bt) + lb(n-B, U-Bt) - tot)/n
    kappa = P; dec = Ib-Iq; cand = kappa+Ib-Iq-Is
    print(f"n={n:>8}: Iq={Iq:.6f} Is={Is:.6f} Ib={Ib:.6f}  Ib>=max(Iq,Is): {Ib >= max(Iq,Is)}  "
          f"e={0.5+max(dec,cand/2)/kappa:.4f} pi={1+(Ib-Is)/kappa:.4f}")
