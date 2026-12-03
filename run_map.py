from qbridge import *
import json
res = {"free": {}, "grid": {}, "methods": []}
print("== free kappa (optimizer picks bucket size), pi = 1 (preprocessing = storing only) ==")
print(" e      T            gain vs 0.2355   kappa    P=-pf1   l21     search")
for e in [1.0, 0.99, 0.975, 0.95, 0.925, 0.9, 0.875, 0.85, 0.8, 0.75, 0.7, 0.6, 0.5]:
    t, x = best(e, 1.0, starts=40)
    d = evaluate(x, e, 1.0)[1]
    res["free"][e] = dict(T=t, **d)
    print(f"{e:.3f}  {t:.10f}  {t-REF:+.3e}   {d['kappa']:.5f}  {d['P']:.5f}  {d['l21']:.5f}  {d['search']:.5f}", flush=True)
print("\n== fixed kappa x e grid, pi = 1: T - 0.2355004786 (x1e4) ==")
ks = [0.0, 0.005, 0.01, 0.02, 0.03, 0.04, 0.06]
es = [1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.6, 0.5]
print("kappa\\e " + " ".join(f"{e:>7.2f}" for e in es))
for k in ks:
    row = []
    for e in es:
        o = best(e, 1.0, kappa=k, starts=20)
        t = o[0] if o else float('nan'); res["grid"][f"{k}|{e}"] = t
        row.append(f"{(t-REF)*1e4:+7.2f}")
    print(f"{k:6.3f}  " + " ".join(row), flush=True)
print("\n== method points (e, pi from lsf_exponent.py, r = 1), free kappa ==")
L = json.load(open("lsf_exponent.json"))
for key, (e, pi) in L.items():
    al, r, mode, cap = key.split("|")
    if r != "1.0" or al == "0.5": continue
    o = best(e, pi, starts=30)
    d = evaluate(o[1], e, pi)[1]
    res["methods"].append(dict(alpha=al, mode=mode, cap=cap, e=e, pi=pi, T=o[0], **d))
    print(f"alpha={al:6s} {mode:7s} pi_cap={cap:4s}  e={e:.4f} pi={pi:.4f}  T={o[0]:.10f}  {o[0]-REF:+.2e}  "
          f"kappa={d['kappa']:.5f} qracm={d['qracm']:.5f}", flush=True)
json.dump(res, open("map.json", "w"), indent=1, default=float)
