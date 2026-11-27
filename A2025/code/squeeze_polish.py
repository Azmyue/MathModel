# -*- coding: utf-8 -*-
"""最后一轮压榨：Q4/Q5 从当前最优解出发做多起点扰动 NM 精化（细判定步长）"""
import sys, json
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import minimize

rng = np.random.default_rng(7)

# ---------------- Q4 ----------------
q4 = json.load(open('/mnt/data20g/math-modeling/A2025/results/q4_solution.json'))
UIDS4 = ['FY1', 'FY2', 'FY3']


def q4_total(x, dt=0.004):
    tot = []
    for i, uid in enumerate(UIDS4):
        th, v, td, fu = x[4*i:4*i+4]
        if not (70 <= v <= 140) or td < 0 or fu < 0.3:
            return -1.
        dh = np.array([np.cos(th), np.sin(th), 0.])
        det = UAVS[uid] + dh*v*td + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        if det[2] <= R_SMOKE:
            return -1.
        tot += bomb_intervals(det, td+fu, 'M1', dt=dt)
    return union_length(tot)


x0 = np.array(q4['x'])
print('Q4 起点:', round(q4_total(x0), 4))
best4, bx4 = q4_total(x0), x0.copy()
for k in range(24):
    xs = bx4 * (1 + rng.normal(0, 0.03, len(bx4))) + rng.normal(0, [0.02]*3*0 + [1.5]*(len(bx4)//1), len(bx4))*0
    xs = bx4 + rng.normal(0, np.array([0.03, 2., 0.3, 0.3]*3), len(bx4))
    r = minimize(lambda z: -q4_total(z), xs, method='Nelder-Mead',
                 options={'maxiter': 3000, 'xatol': 1e-4, 'fatol': 1e-4})
    if -r.fun > best4:
        best4, bx4 = -r.fun, r.x
        print(f'  Q4 improved -> {best4:.4f}')
print('Q4 最终:', round(best4, 4))

# ---------------- Q5 ----------------
ASSIGN = {'FY1': 'M1', 'FY5': 'M1', 'FY2': 'M2', 'FY4': 'M2', 'FY3': 'M3'}
plan = json.load(open('/mnt/data20g/math-modeling/A2025/results/q5_plan_final.json'))
UIDS5 = ['FY1', 'FY2', 'FY3', 'FY4', 'FY5']
meta, vec = [], []
for uid in UIDS5:
    p = plan[uid]
    n = len(p['dets'])
    meta.append((uid, n))
    vec += [p['theta'], p['v']]
    for k in range(n):
        vec += [p['dets'][k][0], p['dets'][k][1]]
y0 = np.array(vec)


def q5_total(y, dt=0.004):
    i = 0
    tot = {}
    for (uid, n) in meta:
        th, v = y[i], y[i+1]
        i += 2
        if not (70 <= v <= 140):
            return -1.
        dh = np.array([np.cos(th), np.sin(th), 0.])
        ints = tot.setdefault(ASSIGN[uid], [])
        for kk in range(n):
            t_det, fu = y[i+2*kk], y[i+2*kk+1]
            if t_det - fu < 0 or fu < 0.3:
                return -1.
            det = UAVS[uid] + dh*v*(t_det-fu) + np.array(
                [dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
            if det[2] <= R_SMOKE:
                return -1.
            ints += bomb_intervals(det, t_det, ASSIGN[uid], dt=dt)
        i += 2*n
    return sum(union_length(vv) for vv in tot.values())


print('Q5 起点:', round(q5_total(y0), 4))
best5, by5 = q5_total(y0), y0.copy()
scale = np.array([[0.03, 2.] + [0.3, 0.3]*n for (uid, n) in meta]).ravel()
for k in range(24):
    ys = by5 + rng.normal(0, scale)
    r = minimize(lambda z: -q5_total(z), ys, method='Nelder-Mead',
                 options={'maxiter': 4000, 'xatol': 1e-4, 'fatol': 1e-4})
    if -r.fun > best5:
        best5, by5 = -r.fun, r.x
        print(f'  Q5 improved -> {best5:.4f}')
print('Q5 最终:', round(best5, 4))
json.dump({'q4': float(best4), 'q5': float(best5),
           'q4_x': list(map(float, bx4))},
          open('/mnt/data20g/math-modeling/A2025/results/squeeze_check.json', 'w'), indent=1)
print('saved squeeze_check.json')
