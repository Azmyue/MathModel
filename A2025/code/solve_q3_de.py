# -*- coding: utf-8 -*-
"""问题3强化：差分进化全局搜索 + 多策略起点"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import differential_evolution, minimize

DT_COARSE = 0.04


def neg_q3_coarse(x):
    theta, v, t1, f1, t2, f2, t3, f3 = x
    if not (70 <= v <= 140):
        return 100.
    for t, f in ((t1, f1), (t2, f2), (t3, f3)):
        if f < 0.3 or t < 0 or UAVS['FY1'][2] - 0.5*G*f**2 <= R_SMOKE:
            return 90.
    if not (t1 + 0.999 <= t2 and t2 + 0.999 <= t3):
        return 80.
    dh = np.array([np.cos(theta), np.sin(theta), 0.])
    ints = []
    for (td, fu) in ((t1, f1), (t2, f2), (t3, f3)):
        det = UAVS['FY1'] + dh*v*(td+fu)*0  # placeholder
        drop = UAVS['FY1'] + dh * v * td
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        if det[2] <= 0:
            return 70.
        ints += bomb_intervals(det, td+fu, 'M1', dt=DT_COARSE)
    return -union_length(ints)


if __name__ == '__main__':
    bounds = [(np.pi-0.35, np.pi+0.35), (70, 140),
              (0., 6.), (0.5, 12.), (1., 10.), (0.5, 12.), (2., 16.), (0.5, 14.)]

    # DE 全局（有界）
    res = differential_evolution(neg_q3_coarse, bounds, seed=3,
                                 maxiter=120, popsize=28, tol=1e-3,
                                 mutation=(0.4, 1.0), recombination=0.85,
                                 polish=False, workers=1, updating='immediate')
    print(f'DE粗搜: {-res.fun:.3f}s @ {res.x.round(3)}')

    # NM 精化 coarse→fine
    r = minimize(neg_q3_coarse, res.x, method='Nelder-Mead',
                 options={'maxiter': 1500, 'xatol': 1e-3, 'fatol': 1e-4})
    print(f'NM粗精化: {-r.fun:.3f}s')

    def neg_fine(x):
        theta, v, t1, f1, t2, f2, t3, f3 = x
        if not (70 <= v <= 140): return 100.
        for t, f in ((t1, f1), (t2, f2), (t3, f3)):
            if f < 0.3 or t < 0 or UAVS['FY1'][2]-0.5*G*f**2 <= R_SMOKE: return 90.
        if not (t1 + 0.999 <= t2 and t2 + 0.999 <= t3): return 80.
        dh = np.array([np.cos(theta), np.sin(theta), 0.])
        ints = []
        for (td, fu) in ((t1, f1), (t2, f2), (t3, f3)):
            drop = UAVS['FY1'] + dh*v*td
            det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
            ints += bomb_intervals(det, td+fu, 'M1', dt=0.005)
        return -union_length(ints)

    r2 = minimize(neg_fine, r.x, method='Nelder-Mead',
                  options={'maxiter': 2500, 'xatol': 5e-4, 'fatol': 1e-4})
    eff = -r2.fun
    th, v, t1, f1, t2, f2, t3, f3 = r2.x
    print(f'\n=== Q3 最终: {eff:.3f}s ===')
    print(f'theta={np.degrees(th)%360:.2f}° v={v:.2f}m/s')
    dh = np.array([np.cos(th), np.sin(th), 0.])
    tot_int = []
    for i, (td, fu) in enumerate(((t1,f1),(t2,f2),(t3,f3)), 1):
        drop = UAVS['FY1'] + dh*v*td
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        ints = bomb_intervals(det, td+fu, 'M1', dt=0.005)
        tot_int += ints
        print(f'弹{i}: 投放{td:.3f}s 起爆{td+fu:.3f}s@({det[0]:.1f},{det[1]:.1f},{det[2]:.1f}) '
              f'区间{[(round(a,2),round(b,2)) for a,b in ints]}')
    print(f'总遮蔽(并集): {union_length(tot_int):.3f}s')
