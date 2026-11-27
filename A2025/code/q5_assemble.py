# -*- coding: utf-8 -*-
"""Q5 全局分配+联合优化

阶段1（贪心构造）：用单弹表+接力解做导弹→(机,弹数)分配
阶段2（联合NM精化）：固定分配下，全部15维连续参数一起优化
约束：每机至多3枚弹、同机投放间隔≥1s、同机共享航向速度
"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import minimize
import json

relays = json.load(open('/mnt/data20g/math-modeling/A2025/results/q5_relays.json'))


def build_plan():
    """从接力结果组装：每机一个(mid, [(t_det,fu)×n])方案"""
    plan = {}
    for key, r in relays.items():
        uid, mid = key.split('|')
        x = np.array(r['x'])
        dets = x[2:].reshape(3, 2)
        plan[uid] = {'mid': mid, 'theta': float(x[0]), 'v': float(x[1]),
                     'dets': dets.tolist(), 'eff': r['eff']}
    return plan


def eval_plan_total(plan, dt=0.02):
    """总遮蔽 = 各导弹遮蔽区间并集之和（不同导弹的遮蔽分开计）"""
    total = 0.0
    per_mid = {}
    for uid, p in plan.items():
        dh = np.array([np.cos(p['theta']), np.sin(p['theta']), 0.])
        ints = []
        for (t_det, fu) in p['dets']:
            td = t_det - fu
            if td < 0:
                continue
            drop = UAVS[uid] + dh * p['v'] * td
            det = drop + np.array([dh[0]*p['v']*fu, dh[1]*p['v']*fu,
                                   -0.5*G*fu**2])
            if det[2] <= R_SMOKE:
                continue
            ints += bomb_intervals(det, t_det, p['mid'], dt=dt)
        L = union_length(ints)
        per_mid[p['mid']] = per_mid.get(p['mid'], 0.0) + L
        total += L
    return total, per_mid


if __name__ == '__main__':
    plan = build_plan()
    for uid, p in plan.items():
        print(f"{uid}→{p['mid']}: 接力{p['eff']:.2f}s "
              f"起爆时刻={[round(d[0],2) for d in p['dets']]}")
    total, per = eval_plan_total(plan)
    print(f'\n初始总遮蔽: {total:.2f}s  分导弹: {per}')
