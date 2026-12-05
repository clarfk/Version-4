"""K-label model of Esser's depth-6 tree with an injected filter bonus.

At each join i in `bonus` (dict i -> (dbx, dby, da)) the first filtered part of that join gets extra information
    beta_x += dbx,  beta_y += dby,  alpha += da      (exponent units, i.e. already multiplied by part size)
Nothing else is changed: list sizes L, label bits ell, representations, deficits, Lout, the tree constraints.
join cost = max(L+a-bx, L+a-by, 2L-ell+a-bx-by, Lout) + delta  -> all three filter terms see the bonus.

floor modes (the model's 'one element per centre' rows  L_in - beta >= 0):
  'aug'  : floor rows use beta INCLUDING the bonus (conservative: the new filter must also respect one element per centre)
  'orig' : floor rows use beta WITHOUT the bonus (the bonus is exempt from the floor)
  'off'  : no floor rows at all
"""
import sys, json, numpy as np
R = '/tmp/v4check'; sys.path.insert(0, R + '/scripts')
from kmodel import KCompiled
from jointtrees import Witness
from jointtrees.optimizer import SearchSpace


class BonusModel(KCompiled):
    def __init__(self, space, K, bonus=None, floor_mode='aug'):
        self.bonus = bonus or {}
        self.floor_mode = floor_mode
        self._seen = set()
        super().__init__(space, K, floor=(floor_mode != 'off'))

    def filter_exponents(self, x, i, name, size, J, flt, ctx):
        al, bx, by = super().filter_exponents(x, i, name, size, J, flt, ctx)   # appends (i, bx, by) to _betas
        if i in self.bonus:
            dbx, dby, da = self.bonus[i]
            first = ('first', i)
            # bonus goes on the first filtered part seen for this join in this evaluation
            if not getattr(self, '_given', None) or self._given_id != id(self._betas):
                self._given = set(); self._given_id = id(self._betas)
            if i not in self._given:
                self._given.add(i)
                if self.floor_mode == 'aug':
                    ii, b0, b1 = self._betas.pop(); self._betas.append((ii, b0 + dbx, b1 + dby))
                return al + da, bx + dbx, by + dby
        return al, bx, by


def build(K, bonus=None, floor_mode='aug', mu=None):
    d = json.load(open(R + '/base/subsetsum_digits-3to3_d6_parts2.json'))
    w6 = Witness.from_dict(d['witness'])
    S = SearchSpace(w6.problem, w6.tree, mu)
    m = BonusModel(S, K, bonus, floor_mode)
    return S, m
