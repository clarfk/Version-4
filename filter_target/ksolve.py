"""Epigraph solve on KCompiled: min t  s.t. constraints >= 0, t - term >= 0, floor >= 0, tree box bounds.
Exact Jacobians by JAX. Also: KKT prices by NNLS on the active set."""
import numpy as np, time
from scipy.optimize import minimize, nnls
from kmodel import split


class Solver:
    def __init__(self, m, S, theta_box=60.0):
        self.m, self.S = m, S
        nth = len(m.keys) * m.per
        self.low = np.r_[S.low, -theta_box * np.ones(nth)]
        self.high = np.r_[S.high, theta_box * np.ones(nth)]
        self.low[~np.isfinite(self.low)] = -1e3; self.high[~np.isfinite(self.high)] = 1e3

    def parts(self, xf):
        return split(self.m, self.m.rows(xf))

    def time(self, xf):
        c, t, f = self.parts(xf); return float(max(t)), float(min(c.min(), f.min() if len(f) else 0))

    def cons(self, z):
        xf, T = z[:-1], z[-1]
        r = self.m.rows(xf); c, t, f = split(self.m, r)
        return np.r_[c, T - t, f]

    def cjac(self, z):
        xf = z[:-1]
        Jr = self.m.jacobian(xf); nc = len(Jr) - len(self.m.term_names) - getattr(self.m, 'floor_count', 0)
        nt = len(self.m.term_names)
        Jc, Jt, Jf = Jr[:nc], Jr[nc:nc + nt], Jr[nc + nt:]
        z0 = np.zeros((nc, 1)); o = np.ones((nt, 1)); zf = np.zeros((len(Jf), 1))
        return np.block([[Jc, z0], [-Jt, o], [Jf, zf]])

    def solve(self, xf, maxiter=300, ftol=1e-12, quiet=False):
        T0 = self.time(xf)[0]
        z0 = np.r_[np.clip(xf, self.low, self.high), T0]
        bounds = list(zip(np.r_[self.low, -1], np.r_[self.high, 5]))
        t0 = time.time()
        r = minimize(lambda z: z[-1], z0, jac=lambda z: np.r_[np.zeros(len(z) - 1), 1.0], method='SLSQP',
                     bounds=bounds, constraints=[{'type': 'ineq', 'fun': self.cons, 'jac': self.cjac}],
                     options={'maxiter': maxiter, 'ftol': ftol})
        xf = r.x[:-1]; T, worst = self.time(xf)
        if not quiet:
            print(f'  SLSQP {r.nit} it {time.time()-t0:.0f}s: time {T:.9f} worst {worst:.1e} ({r.message})', flush=True)
        return xf, T, worst

    def prices(self, xf, tol=1e-7):
        """grad(time) = sum lambda_k grad(active constraint k): NNLS on the epigraph's active rows."""
        m = self.m
        r = m.rows(xf); c, t, f = split(m, r); T = max(t)
        Jr = m.jacobian(xf); nc = len(c); nt = len(t)
        names = [f'C{k}' for k in range(nc)]
        try:
            from jointtrees.model import Constraint
        except Exception:
            pass
        cn = m.constraint_names + [f'remainder {k}' for k in range(nc - len(m.constraint_names))]
        act_t = [k for k in range(nt) if t[k] > T - tol]
        act_c = [k for k in range(nc) if c[k] < tol]
        act_f = [k for k in range(len(f)) if f[k] < tol]
        # box-active variables
        lo = np.isclose(xf, self.low, atol=1e-9); hi = np.isclose(xf, self.high, atol=1e-9)
        # KKT: sum_t mu_t grad term_t = sum lambda_c grad c + box ; sum mu_t = 1
        free = ~(lo | hi)
        G = [Jr[nc + k][free] for k in act_t]
        A = [-Jr[k][free] for k in act_c] + [-Jr[nc + nt + k][free] for k in act_f]
        M = np.array(G + A).T
        M = np.vstack([M, np.r_[np.ones(len(G)), np.zeros(len(A))] * 1e3])
        rhs = np.r_[np.zeros(free.sum()), 1e3]
        lam, res = nnls(M, rhs, maxiter=5000)
        out = {'terms': {m.term_names[k]: lam[j] for j, k in enumerate(act_t)},
               'constraints': {cn[k]: lam[len(G) + j] for j, k in enumerate(act_c)},
               'floor': {f'floor row {k}': lam[len(G) + len(act_c) + j] for j, k in enumerate(act_f)},
               'residual': res}
        return out


def uno_solve(sv, xf, max_iter=3000, time_limit=None, quiet=False, mu0=None):
    """Interior point (Uno, IPOPT preset) on the epigraph, exact Jacobian and Hessian (JAX)."""
    import unopy, time as _t
    m = sv.m
    T0 = sv.time(xf)[0]
    z0 = np.r_[np.clip(xf, sv.low, sv.high), T0 + 1e-6]
    n = len(z0); nr = len(m.rows(xf)); nt = len(m.term_names); nf = getattr(m, 'floor_count', 0); nc = nr - nt - nf
    rows, cols = np.unravel_index(np.arange(nr * n), (nr, n)); lower = np.tril_indices(n)
    low, high = np.r_[sv.low, -1.0], np.r_[sv.high, 5.0]
    t_start = _t.time()

    def objective(z): return float(z[-1])
    def gradient(z, out): g = np.zeros(n); g[-1] = 1; out[:] = g
    def constraints(z, out):
        r = m.rows(z[:-1]); out[:] = np.r_[r[:nc], z[-1] - r[nc:nc + nt], r[nc + nt:]] if np.all(np.isfinite(r)) else -np.ones(nr)
    def jacobian(z, out):
        out[:] = sv.cjac(z).ravel()
    def hessian(z, of, mult, out):
        w = np.r_[mult[:nc], -mult[nc:nc + nt], mult[nc + nt:]]
        full = np.zeros((n, n)); full[:-1, :-1] = np.nan_to_num(m.hessian(z[:-1], w)); out[:] = full[lower]
    def stop(*s): return time_limit is not None and _t.time() - t_start > time_limit
    model = unopy.Model(unopy.PROBLEM_NONLINEAR, n, unopy.ZERO_BASED_INDEXING)
    model.set_variables_lower_bounds(low.tolist()); model.set_variables_upper_bounds(high.tolist())
    model.set_objective(unopy.MINIMIZE, objective, gradient)
    model.set_constraints(nr, constraints, [0.0] * nr, [np.inf] * nr, nr * n, rows.tolist(), cols.tolist(), jacobian)
    model.set_lagrangian_hessian(len(lower[0]), unopy.LOWER_TRIANGLE, lower[0].tolist(), lower[1].tolist(), hessian)
    model.set_lagrangian_sign_convention(unopy.MULTIPLIER_POSITIVE)
    model.set_initial_primal_iterate(z0.tolist())
    s = unopy.UnoSolver(); s.set_preset('ipopt'); s.set_option('max_iterations', max_iter)
    if mu0 is not None: s.set_option('barrier_initial_parameter', mu0)
    try: s.set_option('print_solution', False)
    except Exception: pass
    s.set_termination_callback(stop)
    out = s.optimize(model)
    z = np.array(out.primal_solution, dtype=float); x = np.clip(z[:-1], sv.low, sv.high)
    T, worst = sv.time(x)
    if not quiet: print(f'  Uno {_t.time()-t_start:.0f}s: time {T:.10f} worst {worst:.1e} {out.optimization_status}', flush=True)
    return x, T, worst
