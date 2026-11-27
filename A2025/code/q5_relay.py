# -*- coding: utf-8 -*-
"""Q5接力：窄边界DE（以单弹最优解为中心的定制bounds）+ 多种子NM

对每对(uid, mid)：
- 中心 = 单弹最优 (th0, v0, t_det0, fu0)
- bounds: th±0.3rad, v0±25(截断到[70,140]), 三弹 t_det ∈ [t_det0-8, t_det0+14]
  （递增约束在罚函数里），fu ∈ [fu0-2, fu0+4] 截断 [1, 12]
"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import differential_evolution, minimize
import json

tab = json.load(open('/mnt/data20g/math-modeling/A2025/results/single_bomb_table.json'))


def neg_relay(x, uid, mid):
    th, v = x[0], x[1]
    dets = x[2:].reshape(3, 2)   # (t_det, fu)
    if not (70 <= v <= 140):
        return 100.
    P0 = UAVS[uid]
    td1 = dets[0, 0] - dets[0, 1]
    td2 = dets[1, 0] - dets[1, 1]
    td3 = dets[2, 0] - dets[2, 1]
    if min(td1, td2, td3) < 0:
        return 90.
    if not (td1 + 0.999 <= td2 and td2 + 0.999 <= td3):
        return 80.
    if P0[2] - 0.5 * G * dets[:, 1].max() ** 2 <= R_SMOKE:
        return 70.
    dh = np.array([np.cos(th), np.sin(th), 0.])
    ints = []
    for (t_det, fu) in dets:
        drop = P0 + dh * v * (t_det - fu)
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        if det[2] <= R_SMOKE:
            return 60.
        ints += bomb_intervals(det, t_det, mid, dt=0.02)
    return -union_length(ints)


def solve_pair(uid, mid):
    s = tab[f'{uid}|{mid}']
    th0, v0 = s['theta'], s['v']
    t0 = s['t_drop'] + s['fuse']
    f0 = s['fuse']
    v_lo, v_hi = max(70., v0-25), min(140., v0+25)
    f_lo, f_hi = max(0.8, f0-2.), min(13., f0+4.)
    bounds = [(th0-0.35, th0+0.35), (v_lo, v_hi)] + \
             [(max(f0+0.5, t0-6), min(t0+22, MISSILE_T_HIT[mid]-1)), (f_lo, f_hi)] * 3
    # 保证td递增可行：bounds顺序上 t_det 已递增排列
    res = differential_evolution(neg_relay, bounds, args=(uid, mid),
                                 seed=7, maxiter=140, popsize=26,
                                 tol=1e-3, polish=False, workers=1,
                                 updating='immediate')
    r = minimize(neg_relay, res.x, args=(uid, mid), method='Nelder-Mead',
                 options={'maxiter': 2500, 'xatol': 5e-4, 'fatol': 1e-4})
    best_x = r.x if -r.fun >= -res.fun else res.x
    best_e = max(-r.fun, -res.fun)

    # 细化 dt=0.005
    def neg_fine(x):
        return neg_relay(uid, mid, x)  # 保持dt=0.02；细评单独做最终报告
    eff_final = best_e
    print(f'{uid}->{mid}: DE={-res.fun:.3f} NM={best_e:.3f}')
    print('   dets=', [(round(d[0], 2), round(d[1], 2)) for d in best_x[2:].reshape(3, 2)])
    return best_e, best_x


if __name__ == '__main__':
    out = {}
    for uid, mid in [('FY1','M1'), ('FY2','M2'), ('FY3','M3'),
                     ('FY4','M1'), ('FY5','M3')]:
        e, x = solve_pair(uid, mid)
        out[f'{uid}|{mid}'] = {'eff': float(e), 'x': x.tolist()}
    json.dump(out, open('/mnt/data20g/math-modeling/A2025/results/q5_relays.json', 'w'), indent=1)
    print('\nsaved q5_relays.json')
