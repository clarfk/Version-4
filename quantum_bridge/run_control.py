from qbridge import *
# control 1: kappa = 0 (no reshaping) must give 0.2355004786 for any e, pi
for e in [1.0, 0.8, 0.5]:
    t, x = best(e, 1.0, kappa=0.0, starts=30)
    print(f"control kappa=0, e={e}: T = {t:.10f}  (ref {REF})  diff {t-REF:+.2e}")
# control 2: e = 1 (Grover over pairs), free kappa must not go below the baseline
t, x = best(1.0, 1.0, kappa=None, starts=30)
print(f"control e=1, free kappa: T = {t:.10f}  kappa = {evaluate(x,1.0,1.0)[1]['kappa']:.5f}")
# control 3: base point evaluated directly
print(f"control direct eval of BBSS point: {evaluate(BASE,1.0,1.0)[0]:.10f}")
