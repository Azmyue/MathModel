
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import differential_evolution, minimize

UIDS = ['FY1', 'FY2', 'FY3']
DT = 0.02

def neg_q4(x):
    """x = [th1,v1,t1,f1, th2,v2,t2,f2, th3,v3,t3,f3]"""
    ints = []
    for i, uid in enumerate(UIDS):
        th, v, td, fu = x[4*i:4*i+4]
        if not (70 <= v <= 140): return 100.
        P0 = UAVS[uid]
        if fu < 0.3 or td < 0 or P0[2]-0.5*G*fu**2 <= R_SMOKE: return 90.
        dh = np.array([np.cos(th), np.sin(th), 0.])
        drop = P0 + dh*v*td
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        if det[2] <= 0: return 70.
        # 可达性：td >= 0 已查；水平距离/v=td+fu? 不对：t_det = td+fu, dist=v*(td+fu)
        dist = np.hypot(det[0]-P0[0], det[1]-P0[1])
        if abs(dist - v*(td+fu)) > 1: return 60.
        ints += bomb_intervals(det, td+fu, 'M1', dt=DT)
    return -union_length(ints)

bounds = []
for uid in UIDS:
    P0 = UAVS[uid]
    bounds += [(0, 2*np.pi), (70,140), (0.,15.), (0.5,20.)]

res = differential_evolution(neg_q4, bounds, seed=11, maxiter=150,
                             popsize=30, tol=1e-3, polish=False,
                             workers=1, updating='immediate')
print('DE:', -res.fun)

def neg_fine(x):
    ints = []
    for i, uid in enumerate(UIDS):
        th, v, td, fu = x[4*i:4*i+4]
        if not (70 <= v <= 140): return 100.
        P0 = UAVS[uid]
        if fu < 0.3 or td < 0 or P0[2]-0.5*G*fu**2 <= R_SMOKE: return 90.
        dh = np.array([np.cos(th), np.sin(th), 0.])
        drop = P0 + dh*v*td
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        ints += bomb_intervals(det, td+fu, 'M1', dt=0.005)
    return -union_length(ints)

r = minimize(neg_fine, res.x, method='Nelder-Mead',
             options={'maxiter':4000, 'xatol':5e-4,'fatol':1e-4})
eff = -r.fun
print(f'=== Q4 最终: {eff:.3f}s ===')
tot=[]
for i, uid in enumerate(UIDS):
    th, v, td, fu = r.x[4*i:4*i+4]
    P0 = UAVS[uid]
    dh = np.array([np.cos(th), np.sin(th), 0.])
    drop = P0 + dh*v*td
    det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
    ii = bomb_intervals(det, td+fu, 'M1', dt=0.005)
    tot += ii
    print(f'{uid}: theta={np.degrees(th)%360:.1f}° v={v:.1f} 投放{td:.2f}s 起爆{td+fu:.2f}s'
          f'@({det[0]:.0f},{det[1]:.0f},{det[2]:.0f}) 区间{[(round(a,2),round(b,2)) for a,b in ii]}')
print(f'总遮蔽: {union_length(tot):.3f}s')
