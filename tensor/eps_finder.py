"""ε-degeneration (border rank) finder.

Border rank <= R means T is a limit of rank-R tensors: the fit error can be pushed
to 0, usually with factor norms growing like 1/ε. We detect this by continuation:
minimise ||T - S(p)||^2 + lam*||p||^2 for a decreasing sequence of lam, and record
(error, factor norm) along the path.
  * border rank <= R : error keeps falling as lam -> 0 (norm may grow)
  * border rank >  R : error plateaus at a positive floor
Verdict uses the error at the smallest lam and whether it is still falling.
"""
import sys, numpy as np, jax, jax.numpy as jnp
from scipy.optimize import minimize
jax.config.update("jax_enable_x64", True)

def unpack(p, shape, R):
    a, b, c = shape
    return (p[:a*R].reshape(a, R), p[a*R:(a+b)*R].reshape(b, R), p[(a+b)*R:].reshape(c, R))

def make_fns(T, R):
    shape = T.shape; Tj = jnp.array(T)
    def err(p):
        U, V, W = unpack(p, shape, R)
        return jnp.sum((jnp.einsum('ir,jr,kr->ijk', U, V, W) - Tj)**2)
    def loss(p, lam):
        return err(p) + lam*jnp.sum(p**2)
    return jax.jit(err), jax.jit(loss), jax.jit(jax.grad(loss))

LAMS = [0.0] + [10.0**(-k) for k in range(4, 13)] + [0.0]

def path(T, R, rng, iters=20000):
    err, loss, grad = make_fns(T, R); nrm = float(np.linalg.norm(T)); a, b, c = T.shape
    p = rng.normal(size=(a+b+c)*R)*(nrm/R)**(1/3)/np.sqrt(max(a,b,c))*1.5; out = []
    for lam in LAMS:
        r = minimize(lambda q: float(loss(q, lam)), p, jac=lambda q: np.asarray(grad(q, lam)),
                     method='L-BFGS-B', options={'maxiter': iters, 'ftol': 1e-20, 'gtol': 1e-14})
        p = r.x
        out.append((lam, float(np.sqrt(err(p)))/nrm, float(np.max(np.abs(p)))))
    return out

def finder(T, R, restarts=8, seed=0, verbose=False):
    rng = np.random.default_rng(seed); best = None
    for _ in range(restarts):
        pth = path(T, R, rng)
        if best is None or pth[-1][1] < best[-1][1]: best = pth
        if best[-1][1] < 1e-6: break
    e_end = best[-1][1]
    verdict = "BORDER RANK <= R" if e_end < 1e-4 else "no (error floor)"
    if verbose:
        for lam, e, m in best: print(f"   lam {lam:.0e}  err {e:.2e}  max|factor| {m:.1f}")
    return verdict, e_end, best[-1][2]

# ---- test tensors ----
def W_state():
    T = np.zeros((2, 2, 2)); T[1,0,0] = T[0,1,0] = T[0,0,1] = 1; return T
def MM(n, m, p):
    T = np.zeros((n*m, m*p, p*n))
    for i in range(n):
        for j in range(m):
            for k in range(p): T[i*m+j, j*p+k, k*n+i] = 1
    return T
def M7():
    T = np.zeros((4, 4, 4))
    for i in range(2):
        for j in range(2):
            for k in range(2):
                if (i, j, k) != (1, 1, 1): T[2*i+k, 2*k+j, 2*i+j] = 1
    return T
def kron(A, B):
    a, b, c = A.shape; d, e, f = B.shape
    return np.einsum('abc,def->adbecf', A, B).reshape(a*d, b*e, c*f)

if __name__ == "__main__":
    name = sys.argv[1]; Rs = [int(v) for v in sys.argv[2].split(',')]
    rs = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    T = {'W': W_state, 'MM222': lambda: MM(2,2,2), 'M7': M7,
         'M7sq': lambda: kron(M7(), M7()), 'MM222sq': lambda: kron(MM(2,2,2), MM(2,2,2))}[name]()
    for R in Rs:
        v, e, m = finder(T, R, rs, verbose=True)
        print(f"{name} R={R}: {v}   final err {e:.1e}  max|factor| {m:.0f}", flush=True)
