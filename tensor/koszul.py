"""Rigorous border-rank lower bounds by Koszul flattenings (Landsberg–Ottaviani).

Project factor A to an n-dim space A' with a random integer matrix, build
  T^{∧p}: Λ^p A' ⊗ B* -> Λ^{p+1} A' ⊗ C,
and use  border rank(T) >= rank(T^{∧p}) / C(n-1, p).
Rank is computed exactly over F_q (q prime); rank over Q is >= rank mod q,
so the bound is rigorous. We try all three factor roles and keep the best.
"""
import sys, itertools, numpy as np
from math import comb
from eps_finder import M7, MM, kron, W_state

Q = 2**31 - 1

def rank_mod(M, q=Q):
    M = M.copy() % q; r = 0; rows, cols = M.shape
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i, c]: piv = i; break
        if piv is None: continue
        M[[r, piv]] = M[[piv, r]]
        inv = pow(int(M[r, c]), q-2, q)
        M[r] = (M[r]*inv) % q
        nz = np.nonzero(M[:, c])[0]; nz = nz[nz != r]
        if len(nz): M[nz] = (M[nz] - (M[nz, c][:, None] * M[r][None, :]) % q) % q
        r += 1
        if r == rows: break
    return r

def koszul_bound(T, n, p, rng):
    a, b, c = T.shape
    P = rng.integers(-50, 51, size=(n, a))
    Tp = np.einsum('ia,abc->ibc', P, T).astype(object)
    Sp = list(itertools.combinations(range(n), p)); Sq = list(itertools.combinations(range(n), p+1))
    rix = {S: t for t, S in enumerate(Sq)}
    M = np.zeros((len(Sq)*c, len(Sp)*b), dtype=object)
    for s, Sc in enumerate(Sp):
        for i in range(n):
            if i in Sc: continue
            S = tuple(sorted(Sc + (i,))); sign = (-1)**sum(1 for x in Sc if x < i)
            R = rix[S]
            for j in range(b):
                col = s*b + j
                for k in range(c):
                    v = Tp[i, j, k]
                    if v: M[R*c + k, col] += sign*v
    r = rank_mod(np.array(M % Q, dtype=np.int64))
    return r, comb(n-1, p)

PERMS = [(0,1,2), (1,2,0), (2,0,1), (0,2,1), (1,0,2), (2,1,0)]
def best_bound(T, configs, seed=0):
    rng = np.random.default_rng(seed); best = 0; info = None
    for perm in PERMS:
        Tt = np.transpose(T, perm)
        for n, p in configs:
            if n > Tt.shape[0]: continue
            r, d = koszul_bound(Tt, n, p, rng)
            lb = -(-r // d)
            if lb > best: best, info = lb, (perm, n, p, r, d)
    return best, info

if __name__ == "__main__":
    name = sys.argv[1]
    if len(sys.argv) > 3: PERMS[:] = PERMS[:int(sys.argv[3])]
    T = {'W': W_state, 'MM222': lambda: MM(2,2,2), 'M7': M7, 'MM333': lambda: MM(3,3,3),
         'M7sq': lambda: kron(M7(), M7()), 'M7cube': lambda: kron(kron(M7(), M7()), M7()), 'MM222cube': lambda: kron(kron(MM(2,2,2), MM(2,2,2)), MM(2,2,2)), 'MM222sq': lambda: kron(MM(2,2,2), MM(2,2,2))}[name]()
    cfg = [tuple(int(x) for x in s.split(':')) for s in sys.argv[2].split(',')]
    print(name, "border rank >=", *best_bound(T, cfg), flush=True)
