"""Per-join bx, by, a, L, ell for K=6 vs K=3 (from checking_vs_output/results.json) and their ratios."""
import json
R = json.load(open('/workspace/subsetsum/checking_vs_output/results.json'))
k6 = R[0]; k3 = R[1]
out = []
print('join |   K3: L   a   bx   by   a-bx |   K6: L   a   bx   by   a-bx | d(bx)  d(by)  d(a)  d(L)')
for j in (1, 2, 3, 4, 5, 6):
    r3 = [r for r in k3['rows'] if r['join'] == j][0]; r6 = [r for r in k6['rows'] if r['join'] == j][0]
    print(j, '|', *[f"{r3[k]:.6f}" for k in ('L', 'a', 'bx', 'by')], f"{r3['a']-r3['bx']:.6f}", '|',
          *[f"{r6[k]:.6f}" for k in ('L', 'a', 'bx', 'by')], f"{r6['a']-r6['bx']:.6f}", '|',
          f"{r6['bx']-r3['bx']:+.6f} {r6['by']-r3['by']:+.6f} {r6['a']-r3['a']:+.6f} {r6['L']-r3['L']:+.6f}")
