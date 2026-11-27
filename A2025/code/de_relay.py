
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import differential_evolution, minimize

uid, mid = sys.argv[1], sys.argv[2]
t_hit = MISSILE_T_HIT[mid]

def neg(x):
    th, v = x[0], x[1]
    drops = x[2:].reshape(3, 2)
    if not (70 <= v <= 140): return 100.
    P0 = UAVS[uid]
    tds = drops[:, 0]; fus = drops[:, 1]
    if (tds < 0).any() or (fus < 0.2).any(): return 90.
    for i in range(2):
        if tds[i] + 0.999 > tds[i+1]: return 80.
    if P0[2] - 0.5*G*fus.max()**2 <= R_SMOKE: return 70.
    dh = np.array([np.cos(th), np.sin(th), 0.])
    ints = []
    for td, fu in drops:
        drop = P0 + dh*v*td
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        if det[2] <= R_SMOKE: return 60.
        ints += bomb_intervals(det, td+fu, mid, dt=0.02)
    return -union_length(ints)

bounds = [(0, 2*np.pi), (70, 140)] + [(0., min(t_hit-1, 30)), (0.3, 16.)]*3

res = differential_evolution(neg, bounds, seed=int(sys.argv[3]) if len(sys.argv)>3 else 42,
                             maxiter=200, popsize=32, tol=1e-3, polish=False,
                             workers=1, updating='immediate')
r = minimize(neg, res.x, method='Nelder-Mead',
             options={'maxiter':3000, 'xatol':5e-4, 'fatol':1e-4})
print(f'{uid}->{mid}: DE={-res.fun:.3f} NM={-r.fun:.3f}')
print('x=', r.x.tolist())
