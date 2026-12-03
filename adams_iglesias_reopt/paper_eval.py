"""Independent evaluator of Adams-Iglesias QRACM cost (Sect. 5, eqs. 9-15 of their paper), written from the paper.
Reads only the parameter block (probability tables, moduli, bottom height) of a verify_qracm-style file; uses none of
its code.  Floats (double precision).

Tree: depth 4, nodes 0..30, children 2v+1, 2v+2.  Implicit path {0,1,3,7,15}.  Two coordinate classes of weight 1/2.
Per internal node v and class: ordered joint law Q_v(X,Y) built from the parent type and the split fractions (groups by
parent sum, pairs ordered by left digit, last = 1 - rest); child types = marginals.  Filter: channel P(Z | X,Y).
h_v = avg H(P_v); f_v = avg [H(Q_v) - H(P_vL) - H(P_vR)]; alpha = avg I(X;Z), beta = avg I(Y;Z), kappa = avg I(XY;Z).
Rates: c_0 = 1; siblings share the modulus c_child(v) given for v = 1..14; c_child(0) solved from l_0 = 0.
l_v = l_vL + l_vR - (c_v - c_child(v)) + f_v; stored bottoms 16..30 have l = BOTTOM_HEIGHT; l_15 = h_15 - c_15.
Costs (eq. 13, 15): stored bottom (l+c)/2 and l; stored merge s_v = max{l_L, l_R, l_v, kappa, l_R+kappa-beta,
(C_v + l_v)/2}, C_v = max{l_L + kappa - alpha, l_L + l_R - D + kappa - alpha - beta}; implicit right source b = h_15/3;
implicit internal: kappa, l_R + kappa - beta.  Search (11, 14): g_15 = [c_15 - b]+/2,
g_v = g_vL + max{kappa - alpha - l_R + D - f, kappa - alpha - beta - f}/2.  T = max(sigma, g_0)."""
import ast, re, sys
from fractions import Fraction
import numpy as np

A = (-1, 0, 1, 2)

def params(path):
    src = open(path).read(); out = {}
    for name in ('BOTTOM_HEIGHT', 'ROOT_SPLITS', 'INTERNAL_SPLITS', 'FILTER_NUMERATORS', 'CHILD_MODULI'):
        m = re.search(r'^' + name + r' = ', src, re.M); i = m.end()
        for j in range(i + 1, len(src) + 1):
            if j < len(src) and src[j] != '\n': continue
            try: node = ast.parse(src[i:j], mode='eval'); break
            except SyntaxError: continue
        out[name] = eval(compile(node, name, 'eval'), {'Fraction': Fraction})
    F = out['FILTER_NUMERATORS']
    if len(F[0]) == 6:                       # original layout: rows for nodes 1..6 only
        F = [[None] + F[c] + [None] * 8 for c in range(2)]
    out['FILTER_NUMERATORS'] = F
    return out

def H(p):
    p = np.array([x for x in p if x > 0], float); return float(-(p * np.log2(p)).sum())

def evaluate(path):
    P = params(path); S = 1e14
    h = np.zeros(31); f = np.zeros(15); al = np.zeros(15); be = np.zeros(15); ka = np.zeros(15)
    for cl in range(2):
        types = [None] * 31; types[0] = {0: 0.5, 1: 0.5}
        for v in range(15):
            row = P['ROOT_SPLITS'][cl] if v == 0 else P['INTERNAL_SPLITS'][cl][v - 1]
            J, k = {}, 0
            for s in ((0, 1) if v == 0 else A):
                pairs = [(x, s - x) for x in A if s - x in A]
                fr = [x / S for x in row[k:k + len(pairs) - 1]]; k += len(pairs) - 1
                fr.append(1 - sum(fr))
                for pr, q in zip(pairs, fr): J[pr] = types[v].get(s, 0.0) * q
            assert k == len(row)
            L = {x: sum(q for (a, b), q in J.items() if a == x) for x in A}
            R = {y: sum(q for (a, b), q in J.items() if b == y) for y in A}
            types[2 * v + 1], types[2 * v + 2] = L, R
            f[v] += (H(J.values()) - H(L.values()) - H(R.values())) / 2
            rows = P['FILTER_NUMERATORS'][cl][v]
            if rows is not None:
                order = ([(x, y) for x in A for y in A if x + y in A] if v else
                         [(x, s - x) for s in (0, 1) for x in A if s - x in A])
                K = len(rows[0]) + 1
                Z = {}
                for pr, nums in zip(order, rows):
                    ch = [x / S for x in nums]; ch.append(1 - sum(ch))
                    for z, q in enumerate(ch): Z[pr + (z,)] = J[pr] * q
                def marg(keep):
                    m = {}
                    for key, q in Z.items():
                        kk = tuple(key[i] for i in keep); m[kk] = m.get(kk, 0.0) + q
                    return m.values()
                Hz = H(marg((2,)))
                al[v] += (H(L.values()) + Hz - H(marg((0, 2)))) / 2
                be[v] += (H(R.values()) + Hz - H(marg((1, 2)))) / 2
                ka[v] += (H(J.values()) + Hz - H(Z.values())) / 2
        for v in range(31): h[v] += H(types[v].values()) / 2
    cm = {v: float(q) for v, q in P['CHILD_MODULI'].items()}
    def rates(c1):
        cm[0] = c1
        c = np.zeros(31); c[0] = 1.0
        for v in range(1, 31): c[v] = cm[(v - 1) // 2]
        l = np.zeros(31); l[16:] = float(P['BOTTOM_HEIGHT']); l[15] = h[15] - c[15]
        for v in reversed(range(15)): l[v] = l[2*v+1] + l[2*v+2] - (c[v] - cm[v]) + f[v]
        return c, l
    _, la = rates(0.0); _, lb = rates(1.0)            # l_0 is affine in c_child(0): solve l_0 = 0
    c1 = -la[0] / (lb[0] - la[0]); c, l = rates(c1)
    implicit = (0, 1, 3, 7, 15); stored = [v for v in range(1, 31) if v not in implicit]
    b = h[15] / 3
    costs = [b] + [l[v] for v in stored] + [(l[v] + c[v]) / 2 for v in stored if v >= 15]
    for v in [v for v in stored if v < 15]:
        lL, lR, D = l[2*v+1], l[2*v+2], c[v] - cm[v]
        C = max(lL + ka[v] - al[v], lL + lR - D + ka[v] - al[v] - be[v])
        costs.append(max(lL, lR, l[v], ka[v], lR + ka[v] - be[v], (C + l[v]) / 2))
    for v in implicit[:-1]: costs += [ka[v], l[2*v+2] + ka[v] - be[v]]
    g = max(0.0, c[15] - b) / 2
    for v in reversed(implicit[:-1]):
        D = c[v] - cm[v]
        g += max(ka[v] - al[v] - l[2*v+2] + D - f[v], ka[v] - al[v] - be[v] - f[v]) / 2
    sigma = max(costs)
    # capacities (eq. 10) and nonnegativity, as a sanity check
    cap = min(min(h[v] - c[v] - l[v] for v in range(1, 31) if v != 15), min(l[1:]), min(c[1:]))
    return max(sigma, g), sigma, g, cap, l[0]

if __name__ == '__main__':
    for p in sys.argv[1:]:
        T, s, g, cap, l0 = evaluate(p)
        print(f'{p.split("/")[-1]}: T = {T:.10f}  (sigma {s:.10f}, search g0 {g:.10f})  min capacity/rate {cap:.2e}  l0 {l0:.1e}')
