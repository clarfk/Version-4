"""Standalone re-cost of a K-label filter at one join (needs only numpy and scipy).

Usage:  python3 recost_filters.py top_joins_champion.json 6 3
        (file, join number, number of labels K)

Definition being checked (write your own version from this text if you can):
  X, Y = digits of the left and right piece at one position, with joint shares J(a,b) per group.
  Filter = a label Z in {0..K-1} drawn per position with P(Z=z | X=a, Y=b) proportional to
           2^(c_z + A_z[a] + B_z[b]), z=0 fixed at 0.
  Costs (bits per n, summed over groups, each weighted by its size):
      alpha = I(X,Y;Z)   beta_x = I(X;Z)   beta_y = I(Y;Z)
  Join cost = max( L + alpha - beta_x,  L + alpha - beta_y,  2L - ell + alpha - beta_x - beta_y )
  with the floor beta_x <= L and beta_y <= L (at least one list element per center).
  K = 2 is Esser's two-label filter. Expected for the champion: K=2 -> about 0.261947 at joins 4-6;
  K=3 -> join 4: 0.261947, join 5: about 0.26175, join 6: about 0.25967.
"""
import json, sys
import numpy as np
from scipy.optimize import minimize


def channel_info(J, theta, K):
    n = J.shape[0]
    th = theta.reshape(K - 1, 1 + 2 * n)
    logit = np.zeros((K, n, n))
    for z in range(1, K):
        logit[z] = th[z - 1, 0] + th[z - 1, 1:1 + n][:, None] + th[z - 1, 1 + n:][None, :]
    logit -= logit.max(0)
    pz_ab = np.exp2(logit)
    pz_ab /= pz_ab.sum(0)
    joint = pz_ab * J[None]                      # P(z, a, b)
    pz, pa, pb = joint.sum((1, 2)), J.sum(1), J.sum(0)

    def mi(pzx, px):
        m = pzx > 1e-300
        return float((pzx[m] * np.log2(pzx[m] / (pz[:, None] * px[None, :])[m])).sum())

    m = joint > 1e-300
    alpha = float((joint[m] * np.log2(joint[m] / (pz[:, None, None] * J[None])[m])).sum())
    return alpha, mi(joint.sum(2), pa), mi(joint.sum(1), pb)


def recost(data, join, K, starts=8, seed=int(__import__("os").environ.get("SEED", 0))):
    j = data['joins'][str(join)]
    L, ell = j['L_child'], j['ell']
    groups = [(data['group_sizes'][g], np.array(Jg)) for g, Jg in sorted(j['J'].items())]
    n = groups[0][1].shape[0]
    m = (K - 1) * (1 + 2 * n)

    def costs(x):
        tot = np.zeros(3)
        for k, (size, Jg) in enumerate(groups):
            tot += size * np.array(channel_info(Jg, x[k * m:(k + 1) * m], K))
        return tot

    def terms(x):
        a, bx, by = costs(x)
        return [L + a - bx, L + a - by, 2 * L - ell + a - bx - by, a]

    cons = [{'type': 'ineq', 'fun': lambda x: np.array([x[-1] - t for t in terms(x)])},
            {'type': 'ineq', 'fun': lambda x: np.array([L - costs(x)[1], L - costs(x)[2]])}]
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(starts):
        x0 = np.append(rng.normal(0, 2, m * len(groups)), 0.5)
        r = minimize(lambda x: x[-1], x0, method='SLSQP', constraints=cons,
                     options={'maxiter': 800, 'ftol': 1e-12})
        a, bx, by = costs(r.x)
        if min(L - bx, L - by) < -1e-9:
            continue
        t = max(terms(r.x))
        if best is None or t < best[0]:
            best = (t, a, bx, by, r.x[:-1].tolist())
    return best


def check_saved(data, join, K, theta):
    """Evaluate a saved filter exactly (no search): any filter that is found gives a valid cost, so this is
    the number to check."""
    j = data['joins'][str(join)]
    L, ell = j['L_child'], j['ell']
    groups = [(data['group_sizes'][g], np.array(Jg)) for g, Jg in sorted(j['J'].items())]
    m = (K - 1) * (1 + 2 * groups[0][1].shape[0])
    tot = np.zeros(3)
    for k, (size, Jg) in enumerate(groups):
        tot += size * np.array(channel_info(Jg, np.array(theta[k * m:(k + 1) * m]), K))
    a, bx, by = tot
    assert bx <= L + 1e-12 and by <= L + 1e-12, 'floor broken'
    return max(L + a - bx, L + a - by, 2 * L - ell + a - bx - by, a), a, bx, by


if __name__ == '__main__':
    data = json.load(open(sys.argv[1]))
    if sys.argv[2] == 'saved':          # python3 recost_filters.py top_joins_champion.json saved filters_found.json
        for key, f in json.load(open(sys.argv[3])).items():
            t, a, bx, by = check_saved(data, f['join'], f['K'], f['theta'])
            print(f'{key}: exact cost {t:.7f}  (alpha {a:.7f}, beta_x {bx:.7f}, beta_y {by:.7f})')
        sys.exit()
    join, K = int(sys.argv[2]), int(sys.argv[3])
    starts = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    t, a, bx, by, theta = recost(data, join, K, starts=starts)
    if len(sys.argv) > 5:
        found = json.load(open(sys.argv[5])) if __import__('os').path.exists(sys.argv[5]) else {}
        found[f'join{join}_K{K}'] = dict(join=join, K=K, theta=theta, cost=t)
        json.dump(found, open(sys.argv[5], 'w'), indent=1)
    print(f'join {join}, {K} labels: cost {t:.6f}   (alpha {a:.6f}, beta_x {bx:.6f}, beta_y {by:.6f})')
    print('Esser two-label cost at this join:', round(max(data["joins"][str(join)]["esser_terms"].values()), 6))
