"""Build the K=3 start vector of the three-set comparison point (base/ file) and save it."""
import numpy as np
from ftmodel import R
from kmodel import load_three_sets, theta_from_sets, KCompiled
from ftmodel import build
S, m = build(3, None, 'aug')
S2, x, sets = load_three_sets(R + '/base/subsetsum_digits-3to3_d6_parts2.json')
th = theta_from_sets(m, sets)
z = np.r_[x, th]; np.save('k3_start.npy', z)
from ksolve import Solver
print('K3 start time', Solver(m, S).time(z))
