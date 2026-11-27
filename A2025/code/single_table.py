# -*- coding: utf-8 -*-
"""逐(无人机,导弹)单弹最优贡献表 —— Q2重做/Q4分解/Q5贪心分配的基础

直接参数化 (theta, v, t_drop, fuse)，起爆点由运动学推出，天然满足一致性。
无等式罚项，只有物理硬约束（v范围、起爆高度>云半径）。
"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import differential_evolution, minimize

UIDS = ['FY1', 'FY2', 'FY3', 'FY4', 'FY5']
MIDS = ['M1', 'M2', 'M3']


def single_bomb_intervals(uid, th, v, td, fu, mid, dt=0.02):
    P0 = UAVS[uid]
    dh = np.array([np.cos(th), np.sin(th), 0.])
    drop = P0 + dh * v * td
    det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
    if det[2] <= R_SMOKE:
        return []
    return bomb_intervals(det, td+fu, mid, dt)


def neg_single(x, uid, mid, dt):
    th, v, td, fu = x
    if not (70 <= v <= 140) or fu < 0.2 or td < 0:
        return 50.
    if UAVS[uid][2] - 0.5*G*fu**2 <= R_SMOKE:
        return 40.
    return -union_length(single_bomb_intervals(uid, th, v, td, fu, mid, dt))


def optimize_single(uid, mid, seed=0, de_maxiter=80, verbose=False):
    """返回 (eff_coarse, x_best)"""
    bounds = [(0, 2*np.pi), (70, 140), (0., 20.), (0.2, 25.)]
    res = differential_evolution(neg_single, bounds, args=(uid, mid, 0.04),
                                 seed=seed, maxiter=de_maxiter, popsize=22,
                                 tol=1e-3, polish=False, workers=1,
                                 updating='immediate')
    r = minimize(neg_single, res.x, args=(uid, mid, 0.01), method='Nelder-Mead',
                 options={'maxiter': 1200, 'xatol': 1e-3, 'fatol': 1e-4})
    if verbose:
        print(f'{uid}-{mid}: {-res.fun:.2f} -> {-r.fun:.3f}s @ '
              f'th={np.degrees(r.x[0])%360:.0f}° v={r.x[1]:.0f} td={r.x[2]:.2f} fu={r.x[3]:.2f}')
    return -r.fun, r.x


if __name__ == '__main__':
    import json, time
    table = {}
    t0 = time.time()
    for uid in UIDS:
        for mid in MIDS:
            eff, x = optimize_single(uid, mid, seed=hash(uid+mid) % 1000, verbose=True)
            table[f'{uid}|{mid}'] = {'eff': round(float(eff), 3),
                                     'theta': float(x[0]), 'v': float(x[1]),
                                     't_drop': float(x[2]), 'fuse': float(x[3])}
    with open('/mnt/data20g/math-modeling/A2025/results/single_bomb_table.json', 'w') as f:
        json.dump(table, f, indent=1, ensure_ascii=False)
    print(f'\n总耗时 {time.time()-t0:.0f}s，已存 single_bomb_table.json')
