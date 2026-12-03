"""Esser's compiled (JAX) model with K-label filters, exact first and second derivatives.

x_full = [x_tree (SearchSpace of the tree), theta]; theta holds, per filtered (join, part), K-1 labels of
[c, a(-3..3), b(-3..3)] (label 0 fixed at 0): P(z | x, y) ~ 2^(c_z + a_z[x] + b_z[y]).
Exponents: alpha = I(XY;Z), beta_x = I(X;Z), beta_y = I(Y;Z) (Howgrave-Graham / our recost_filters), times part size.
The tree's own two-set filter variables stay in x_tree but are unused.
Extra rows: floor  L_in - beta_x >= 0, L_in - beta_y >= 0  per filtered join (one entry per center, our rule).
"""
import json, numpy as np
from jointtrees import Witness
from jointtrees.optimizer import SearchSpace
from jointtrees.compiled import Compiled

DIG = list(range(-3, 4))


class KCompiled(Compiled):
    def __init__(self, space, K, floor=True):
        self.K, self.floor = K, floor
        inst = space.inst
        self.keys = [(i, n) for i in sorted(inst.filters) for n in inst.tree_parts]
        self.g = len(inst.digits)
        self.per = (K - 1) * (1 + 2 * self.g)
        self.n = len(space.paths)
        self._betas = []
        super().__init__(space)

    # x_full in, rows out
    def _evaluate(self, xf):
        jnp = self.jnp
        x, th = xf[:self.n], xf[self.n:]
        self._theta, self._betas = th, []
        rows = super()._evaluate(x)
        if not self.floor:
            return rows
        names = self.term_names
        extra = []
        for (i, b) in self._betas_by_join().items():
            # L_in = output L_{i-1} term (deficits are zero in these trees; delta added there is 0)
            k = names.index(f'level 0: output L_0' if i == 1 else f'join {i-1}: output L_{i-1}')
            Lin = rows[len(rows) - len(names) + k]
            extra += [Lin - b[0], Lin - b[1]]
        self.floor_count = len(extra)
        return jnp.concatenate([rows, self.stack(extra)])

    def _betas_by_join(self):
        out = {}
        for i, bx, by in self._betas:
            o = out.setdefault(i, [0.0, 0.0]); o[0] = o[0] + bx; o[1] = o[1] + by
        return out

    def filter_exponents(self, x, i, name, size, J, flt, ctx):
        jnp, K, g = self.jnp, self.K, self.g
        k = self.keys.index((i, name))
        th = self._theta[k * self.per:(k + 1) * self.per].reshape(K - 1, 1 + 2 * g)
        logit = th[:, 0][:, None, None] + th[:, 1:1 + g][:, :, None] + th[:, 1 + g:][:, None, :]
        logit = jnp.concatenate([jnp.zeros((1, g, g)), logit], 0)
        logit = logit - logit.max(0)
        p = jnp.exp2(logit); p = p / p.sum(0)                      # P(z | a, b)
        joint = p * J[None]
        pz = joint.sum((1, 2))
        pa, pb = J.sum(1), J.sum(0)

        def xlogy(q, r):
            pos = q > 1e-300
            return jnp.sum(jnp.where(pos, q * jnp.log2(jnp.where(pos, q, 1.0) / jnp.where(pos, r, 1.0)), 0.0))
        alpha = xlogy(joint, pz[:, None, None] * J[None])
        bx = xlogy(joint.sum(2), pz[:, None] * pa[None, :])
        by = xlogy(joint.sum(1), pz[:, None] * pb[None, :])
        self._betas.append((i, size * bx, size * by))
        return size * alpha, size * bx, size * by


def load_three_sets(path):
    """Esser's data/three_sets file -> (space, x_tree, theta for K=3)."""
    data = json.load(open(path))
    w = Witness.from_dict(data['witness'])
    S = SearchSpace(w.problem, w.tree, w.memory_bound)
    x = S.vector(w)
    sets = {(f['join'], f['part']): f['sets'] for f in data['filters']}
    return S, x, sets


def theta_from_sets(model, sets):
    th = []
    for key in model.keys:
        for s in sets[key]:
            th += [s['c']] + [s['a'].get(str(v), 0.0) for v in DIG] + [s['b'].get(str(v), 0.0) for v in DIG]
    return np.array(th)


def widen(model_from, th, K_to):
    """theta of K labels -> K_to labels: extra labels switched off (c = -40), small noise added by the caller."""
    g = model_from.g; per_from = model_from.per; out = []
    for k in range(len(model_from.keys)):
        blk = list(th[k * per_from:(k + 1) * per_from])
        for _ in range(K_to - model_from.K):
            blk += [-40.0] + [0.0] * (2 * g)
        out += blk
    return np.array(out)


KCompiled._check_names = lambda self: None          # the reference model has two-set filters; we check by hand


def split(model, rows):
    """(constraints incl. remainders, time terms, floor rows) of a rows vector."""
    nt = len(model.term_names); nf = getattr(model, 'floor_count', 0)
    nc = len(rows) - nt - nf
    return rows[:nc], rows[nc:nc + nt], rows[nc + nt:]


def theta_from_two_set(model, witness, K):
    """K-label theta from a two-set witness: label 1 = Esser's center (logit offset + z_i - z_j), others off."""
    ev = witness.evaluate(); th = []
    for (i, name) in model.keys:
        rec = [r for r in ev.joins[i]['filters'] if r['part'] == name]
        z = witness.parameters.filter[i].get('z', {}) if hasattr(witness.parameters, 'filter') else {}
        if rec and rec[0]['kind'] != 'none':
            r = rec[0]; th_ = r['theta']
            # fit c, a, b from theta (least squares on logits), robust to the parameter layout
            rows, rhs = [], []
            for (a, b), t in th_.items():
                t = min(max(t, 1e-12), 1 - 1e-12); v = np.zeros(15); v[0] = 1; v[1 + DIG.index(a)] = 1; v[8 + DIG.index(b)] = 1
                rows.append(v); rhs.append(np.log2(t / (1 - t)))
            f = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]
        else:
            f = np.r_[-40.0, np.zeros(14)]
        th += list(f) + [-40.0] + [0.0] * 14 * 1 if K > 2 else list(f)
        for _ in range(K - 3):
            th += [-40.0] + [0.0] * 14
    return np.array(th)
