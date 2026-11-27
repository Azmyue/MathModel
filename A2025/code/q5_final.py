# -*- coding: utf-8 -*-
"""Q5 最终方案：方案B分配 + 贪心加弹 + 联合精化

分配：M1←{FY1, FY5}, M2←{FY2, FY4}, M3←{FY3}
每机弹数：先各1枚；若同导弹的两机窗口重叠则尝试错开（第2枚弹微调）。
联合精化：全部连续参数一起NM，目标=三导弹并集之和。
"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import minimize
import json

tab = json.load(open('/mnt/data20g/math-modeling/A2025/results/single_bomb_table.json'))

ASSIGN = {'FY1': 'M1', 'FY5': 'M1', 'FY2': 'M2', 'FY4': 'M2', 'FY3': 'M3'}
NBOMBS = {'FY1': 3, 'FY5': 3, 'FY2': 3, 'FY4': 3, 'FY3': 3}   # 每机至多3枚


def plan_intervals(plan):
    """返回 {mid: [(a,b),...]} 各导弹的遮蔽区间（含同导弹多机多弹）"""
    per = {}
    for uid, p in plan.items():
        dh = np.array([np.cos(p['theta']), np.sin(p['theta']), 0.])
        ints = per.setdefault(p['mid'], [])
        for (t_det, fu) in p['dets']:
            td = t_det - fu
            if td < 0:
                continue
            drop = UAVS[uid] + dh * p['v'] * td
            det = drop + np.array([dh[0]*p['v']*fu, dh[1]*p['v']*fu,
                                   -0.5*G*fu**2])
            if det[2] <= R_SMOKE:
                continue
            ints += bomb_intervals(det, t_det, p['mid'], dt=0.02)
    return per


def total_of(per):
    return sum(union_length(v) for v in per.values())


def seed_plan():
    plan = {}
    for uid, mid in ASSIGN.items():
        s = tab[f'{uid}|{mid}']
        plan[uid] = {'mid': mid, 'theta': s['theta'], 'v': s['v'],
                     'dets': [[s['t_drop']+s['fuse'], s['fuse']]]}
    return plan


def greedy_add(plan, max_bombs=3):
    """逐机贪心加第2、3枚弹：在已有解附近随机扰动起爆时刻，保留使总时长增加的"""
    improved = True
    while improved:
        improved = False
        for uid in list(plan.keys()):
            p = plan[uid]
            if len(p['dets']) >= max_bombs:
                continue
            best_add = None
            rng = np.random.default_rng(len(p['dets'])*100+hash(uid) % 97)
            for trial in range(40):
                t_base = p['dets'][0][0]
                new_td = t_base + rng.uniform(-10, 14)
                new_fu = float(np.clip(p['dets'][0][1] + rng.normal(0, 2), 1, 12))
                cand = {'mid': p['mid'], 'theta': p['theta'], 'v': p['v'],
                        'dets': p['dets'] + [[new_td, new_fu]]}
                # 投放间隔约束
                tds = sorted(d[0]-d[1] for d in cand['dets'])
                if any(tds[i]+0.999 > tds[i+1] for i in range(len(tds)-1)):
                    continue
                e_new = total_of(plan_intervals({uid: cand}))
                e_old = total_of(plan_intervals({uid: p}))
                if e_new > e_old + 0.15:
                    if best_add is None or e_new > best_add[0]:
                        best_add = (e_new, cand)
            if best_add:
                plan[uid] = {'mid': best_add[1]['mid'], 'theta': best_add[1]['theta'],
                             'v': best_add[1]['v'],
                             'dets': [list(d) for d in best_add[1]['dets']]}
                improved = True
    return plan


def to_vec(plan):
    """向量化：每机 [th, v, (t_det,fu)*3] 固定3弹槽位，不足的用占位（fu极小且td<0罚掉）
    改为变长处理太复杂 → 每机固定输出其实际dets"""
    vec = []
    meta = []
    for uid in ['FY1', 'FY2', 'FY3', 'FY4', 'FY5']:
        p = plan[uid]
        meta.append((uid, len(p['dets'])))
        vec += [p['theta'], p['v']]
        for k in range(max(len(p['dets']), 3)):
            if k < len(p['dets']):
                vec += list(p['dets'][k])
            else:
                vec += [-1.0, -1.0]     # 无效占位
    return np.array(vec), meta


def from_vec(x, meta):
    plan = {}
    i = 0
    for (uid, n) in meta:
        th, v = x[i], x[i+1]
        i += 2
        dets = []
        for k in range(3):
            tdet, fu = x[i], x[i+1]
            i += 2
            if n > k and tdet > 0 and fu > 0:
                dets.append([float(tdet), float(fu)])
        # 补足n个有效弹
        while len(dets) < min(n, 1):
            dets.append([x[i-4], x[i-3]])
        plan[uid] = {'theta': float(th), 'v': float(v), 'dets': dets,
                     'mid': ASSIGN[uid]}
    return plan


if __name__ == '__main__':
    plan = seed_plan()
    per = plan_intervals(plan)
    print('初始(各机单弹):', round(total_of(per), 2), 's',
          {m: round(union_length(v), 2) for m, v in per.items()})

    plan = greedy_add(plan)
    per = plan_intervals(plan)
    print('贪心加弹后:', round(total_of(per), 2), 's',
          {m: round(union_length(v), 2) for m, v in per.items()})
    for uid, p in plan.items():
        print(f"  {uid}->{p['mid']}: dets={[[round(a,2) for a in d] for d in p['dets']]}")

    json.dump(plan, open('/mnt/data20g/math-modeling/A2025/results/q5_plan_greedy.json', 'w'),
              indent=1, ensure_ascii=False)
