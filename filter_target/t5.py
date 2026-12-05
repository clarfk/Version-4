import numpy as np, sys
from ftmodel import build
from ksolve import Solver
z = np.load('/tmp/v4check/new_point/point_K6_0.260209839070.npy')
for tag,bonus in [('base',None),('j456 1e-4',{4:(1e-4,1e-4,0),5:(1e-4,1e-4,0),6:(1e-4,1e-4,0)})]:
    S,m = build(6,bonus,'aug'); sv=Solver(m,S)
    x,T,w = sv.solve(z, maxiter=300, ftol=1e-14)
    print(tag, 'T=%.10f worst=%.1e'%(T,w), flush=True)
