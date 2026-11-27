# -*- coding: utf-8 -*-
"""逐(机,导弹)单弹贡献表 —— 构造法两级加速版

第一级：粗网格扫(t_det, x_frac)直接构造解，用dt=0.05快速评估，只留top-K
第二级：对top-K做NM精化(dt=0.01)
"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import minimize
import time, json


def construct_candidates(uid, mid):
    P0 = UAVS[uid]
    q = TRUE_BASE + [0, 0, H_T / 2]
    t_hit = MISSILE_T_HIT[mid]
    cands = []
    for t_det in np.arange(max(2.5, t_hit * 0.06), t_hit * 0.8, 1.0):
        m = MISSILES[mid] + MISSILE_DIRS[mid] * V_M * t_det
        for fx in np.arange(0.10, 0.62, 0.08):
            s = (m[0] - (m[0] + fx * (q[0] - m[0]))) / (m[0] - q[0])
            x_l = m[0] + s * (q[0] - m[0])
            y_l = m[1] + s * (q[1] - m[1])
            z_l = m[2] + s * (q[2] - m[2])
            for dz in (-3., 0., 4.):
                z_det = z_l + dz
                h = P0[2] - z_det
                if h <= 1:
                    continue
                fu = np.sqrt(2 * h / G)
                td = t_det - fu
                if td < 0:
                    continue
                dist = np.hypot(x_l - P0[0], y_l - P0[1])
                v = dist / t_det
                if not (70 <= v <= 140):
                    continue
                th = np.arctan2(y_l - P0[1], x_l - P0[0])
                cands.append([th, v, td, fu])
    return cands


def neg_single(x, uid, mid, dt):
    th, v, td, fu = x
    if not (70 <= v <= 140) or fu < 0.2 or td < 0:
        return 50.
    if UAVS[uid][2] - 0.5 * G * fu ** 2 <= R_SMOKE:
        return 40.
    dh = np.array([np.cos(th), np.sin(th), 0.])
    drop = UAVS[uid] + dh * v * td
    det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
    if det[2] <= R_SMOKE:
        return 30.
    return -union_length(bomb_intervals(det, td+fu, mid, dt))


def optimize_pair(uid, mid, topk=6):
    cands = construct_candidates(uid, mid)
    # 一级：粗评
    scored = []
    for c in cands:
        sc = -neg_single(np.array(c), uid, mid, 0.05)
        scored.append((sc, c))
    scored.sort(key=lambda t: -t[0])
    # 二级：精化top-K
    best = (0., None)
    for sc, c in scored[:topk]:
        r = minimize(neg_single, np.array(c), args=(uid, mid, 0.01),
                     method='Nelder-Mead',
                     options={'maxiter': 900, 'xatol': 1e-3, 'fatol': 1e-4})
        if -r.fun > best[0]:
            best = (-r.fun, r.x)
    return best


if __name__ == '__main__':
    t0 = time.time()
    table = {}
    for uid in ['FY1', 'FY2', 'FY3', 'FY4', 'FY5']:
        for mid in ['M1', 'M2', 'M3']:
            eff, x = optimize_pair(uid, mid)
            th, v, td, fu = x
            table[f'{uid}|{mid}'] = {'eff': round(float(eff), 3),
                                     'theta': float(th), 'v': float(v),
                                     't_drop': float(td), 'fuse': float(fu)}
            print(f'{uid}-{mid}: {eff:.3f}s  th={np.degrees(th)%360:.0f}° '
                  f'v={v:.0f} td={td:.2f} fu={fu:.2f}', flush=True)
    json.dump(table, open('/mnt/data20g/math-modeling/A2025/results/single_bomb_table.json', 'w'),
              indent=1, ensure_ascii=False)
    print(f'总耗时 {time.time()-t0:.0f}s')
