# -*- coding: utf-8 -*-
"""Q5 联合精化 + 输出 result1/2/3.xlsx"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import minimize
import json
import pandas as pd

ASSIGN = {'FY1': 'M1', 'FY5': 'M1', 'FY2': 'M2', 'FY4': 'M2', 'FY3': 'M3'}
plan = json.load(open('/mnt/data20g/math-modeling/A2025/results/q5_plan_greedy.json'))

# ---------- 向量化 ----------
UIDS = ['FY1', 'FY2', 'FY3', 'FY4', 'FY5']
vec, meta = [], []
for uid in UIDS:
    p = plan[uid]
    n = len(p['dets'])
    meta.append((uid, n))
    vec += [p['theta'], p['v']]
    for k in range(n):
        vec += [p['dets'][k][0], p['dets'][k][1]]
x0 = np.array(vec)


def unpack(x):
    plan = {}
    i = 0
    for (uid, n) in meta:
        th, v = x[i], x[i+1]
        i += 2
        dets = []
        for k in range(n):
            dets.append([float(x[i+2*k]), float(x[i+2*k+1])])
        i += 2*n
        plan[uid] = {'mid': ASSIGN[uid], 'theta': float(th), 'v': float(v),
                     'dets': dets}
    return plan


def neg_total(x, dt=0.02):
    plan = unpack(x)
    per = {}
    for uid, p in plan.items():
        # 约束检查
        if not (70 <= p['v'] <= 140):
            return 200.
        tds = sorted(d[0]-d[1] for d in p['dets'])
        if any(tds[j]+0.999 > tds[j+1] for j in range(len(tds)-1)):
            return 150.
        if any(d[0]-d[1] < 0 or d[1] < 0.3 for d in p['dets']):
            return 120.
        if UAVS[uid][2] - 0.5*G*max(d[1] for d in p['dets'])**2 <= R_SMOKE:
            return 100.
        dh = np.array([np.cos(p['theta']), np.sin(p['theta']), 0.])
        ints = per.setdefault(p['mid'], [])
        for (t_det, fu) in p['dets']:
            drop = UAVS[uid] + dh*p['v']*(t_det-fu)
            det = drop + np.array([dh[0]*p['v']*fu, dh[1]*p['v']*fu,
                                   -0.5*G*fu**2])
            if det[2] <= R_SMOKE:
                return 80.
            ints += bomb_intervals(det, t_det, p['mid'], dt=dt)
    return -sum(union_length(v) for v in per.values())


print('起点:', -neg_total(x0))
r = minimize(neg_total, x0, method='Nelder-Mead',
             options={'maxiter': 6000, 'xatol': 5e-4, 'fatol': 1e-4})
print('联合NM(dt=0.02):', -r.fun)
plan = unpack(r.x)

# 细评
per = {}
for uid, p in plan.items():
    dh = np.array([np.cos(p['theta']), np.sin(p['theta']), 0.])
    ints = per.setdefault(p['mid'], [])
    for (t_det, fu) in p['dets']:
        drop = UAVS[uid] + dh*p['v']*(t_det-fu)
        det = drop + np.array([dh[0]*p['v']*fu, dh[1]*p['v']*fu,
                               -0.5*G*fu**2])
        ints += bomb_intervals(det, t_det, p['mid'], dt=0.004)
total = sum(union_length(v) for v in per.values())
print(f'\n=== Q5 最终: {total:.3f}s ===')
for m in ['M1', 'M2', 'M3']:
    print(f'{m}: {union_length(per[m]):.3f}s')

json.dump(plan, open('/mnt/data20g/math-modeling/A2025/results/q5_plan_final.json', 'w'),
          indent=1, ensure_ascii=False)

# ---------- 生成 result xlsx ----------
def heading(theta):
    """航向角：以x轴正方向为0°逆时针，输出平面方位角度数"""
    return round(float(np.degrees(theta)) % 360, 1)


# result1: FY1 三弹打 M1
q3 = json.load(open('/mnt/data20g/math-modeling/A2025/results/q3_solution.json'))
th3, v3 = q3['x'][0], q3['x'][1]
dh3 = np.array([np.cos(th3), np.sin(th3), 0.])
rows = []
bombs3 = [(0.304, 4.143), (3.594, 8.970), (5.537, 11.515)]
for k, (td, te) in enumerate(bombs3, 1):
    fu = te - td
    drop = UAVS['FY1'] + dh3*v3*td
    det = drop + np.array([dh3[0]*v3*fu, dh3[1]*v3*fu, -0.5*G*fu**2])
    eff = union_length(bomb_intervals(det, te, 'M1', dt=0.002))
    rows.append({'无人机运动方向(°)': round(float(np.degrees(th3)) % 360, 1),
                 '无人机运动速度(m/s)': round(v3, 1),
                 '烟幕干扰弹编号': k,
                 '烟幕干扰弹投放点的x坐标(m)': round(drop[0], 2),
                 '烟幕干扰弹投放点的y坐标(m)': round(drop[1], 2),
                 '烟幕干扰弹投放点的z坐标(m)': round(drop[2], 2),
                 '烟幕干扰弹起爆点的x坐标(m)': round(det[0], 2),
                 '烟幕干扰弹起爆点的y坐标(m)': round(det[1], 2),
                 '烟幕干扰弹起爆点的z坐标(m)': round(det[2], 2),
                 '有效干扰时长(s)': round(eff, 2)})
df1 = pd.DataFrame(rows).sort_values('烟幕干扰弹编号')
df1.to_excel('/mnt/data20g/math-modeling/A2025/results/result1.xlsx', index=False)
print('result1 saved:', df1['有效干扰时长(s)'].sum())

# result2: FY1/FY2/FY3 各一弹打 M1
q4 = json.load(open('/mnt/data20g/math-modeling/A2025/results/q4_solution.json'))
rows = []
for i, uid in enumerate(['FY1', 'FY2', 'FY3']):
    th, v, td, fu = q4['x'][4*i:4*i+4]
    dh = np.array([np.cos(th), np.sin(th), 0.])
    drop = UAVS[uid] + dh*v*td
    det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
    te = td+fu
    eff = union_length(bomb_intervals(det, te, 'M1', dt=0.002))
    rows.append({'无人机编号': uid,
                 '无人机运动方向(°)': round(float(np.degrees(th)) % 360, 1),
                 '无人机运动速度(m/s)': round(v, 1),
                 '烟幕干扰弹投放点的x坐标(m)': round(drop[0], 2),
                 '烟幕干扰弹投放点的y坐标(m)': round(drop[1], 2),
                 '烟幕干扰弹投放点的z坐标(m)': round(drop[2], 2),
                 '烟幕干扰弹起爆点的x坐标(m)': round(det[0], 2),
                 '烟幕干扰弹起爆点的y坐标(m)': round(det[1], 2),
                 '烟幕干扰弹起爆点的z坐标(m)': round(det[2], 2),
                 '有效干扰时长(s)': round(eff, 2)})
pd.DataFrame(rows).to_excel('/mnt/data20g/math-modeling/A2025/results/result2.xlsx',
                            index=False)
print('result2 saved:', sum(r['有效干扰时长(s)'] for r in rows))

# result3: Q5 方案
rows = []
bomb_no = {'FY1': 0, 'FY2': 0, 'FY3': 0, 'FY4': 0, 'FY5': 0}
for uid in UIDS:
    p = plan[uid]
    dh = np.array([np.cos(p['theta']), np.sin(p['theta']), 0.])
    for (t_det, fu) in sorted(p['dets'], key=lambda d: d[0]-d[1]):
        td = t_det - fu
        drop = UAVS[uid] + dh*p['v']*td
        det = drop + np.array([dh[0]*p['v']*fu, dh[1]*p['v']*fu,
                               -0.5*G*fu**2])
        eff = union_length(bomb_intervals(det, t_det, p['mid'], dt=0.002))
        bomb_no[uid] += 1
        rows.append({'无人机编号': uid,
                     '无人机运动方向(°)': round(float(np.degrees(p['theta'])) % 360, 1),
                     '无人机运动速度(m/s)': round(p['v'], 1),
                     '烟幕干扰弹编号': bomb_no[uid],
                     '烟幕干扰弹投放点的x坐标(m)': round(drop[0], 2),
                     '烟幕干扰弹投放点的y坐标(m)': round(drop[1], 2),
                     '烟幕干扰弹投放点的z坐标(m)': round(drop[2], 2),
                     '烟幕干扰弹起爆点的x坐标(m)': round(det[0], 2),
                     '烟幕干扰弹起爆点的y坐标(m)': round(det[1], 2),
                     '烟幕干扰弹起爆点的z坐标(m)': round(det[2], 2),
                     '有效干扰时长(s)': round(eff, 2),
                     '干扰的导弹编号': p['mid']})
pd.DataFrame(rows).to_excel('/mnt/data20g/math-modeling/A2025/results/result3.xlsx',
                            index=False)
print('result3 saved')
print(pd.DataFrame(rows)[['无人机编号', '烟幕干扰弹编号', '有效干扰时长(s)', '干扰的导弹编号']].to_string())
