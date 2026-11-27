# -*- coding: utf-8 -*-
"""按官方模板生成 result2/result4 的工人逃生路径表 (逐段: 坐标/到达时刻/巷道编号)"""
import sys, os
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flood_core import Mine, H_CRIT
from solve_all import time_dependent_shortest

BASE = '/mnt/data20g/math-modeling/D2025'
SRC = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/D题/附件/'
OUT = f'{BASE}/results'

SPEC = {
    1: {'A': (5349.03, 4931.90, 10.00),
        'exits': [(3252.16, 3326.63, 10.00), (3173.10, 2819.97, 10.00)],
        'workers': [(5808.18, 5367.75, 10.00), (5194.00, 4785.31, 10.00),
                    (6190.81, 3434.29, 10.00)],
        'B': (3760.40, 3808.33, 10.00), 'dtB': 4},
    2: {'A': (4143.12, 4376.28, 6.33),
        'exits': [(6336.99, 6073.22, 36.15), (6416.05, 6579.88, 8.69)],
        'workers': [(4395.15, 4614.53, 6.59), (3398.34, 5965.56, 1.31),
                    (3879.44, 4125.47, 6.22)],
        'B': (5883.14, 5643.35, 40.37), 'dtB': 5},
}


def coord_of(mine, e, s):
    a = mine.P[mine.u[e]]; b = mine.P[mine.v[e]]
    return a + (s / mine.L[e]) * (b - a)


def build_legs(mine, legs_raw):
    """把 legs 扩成 [(x,y,z,t_min,hid)] 序列: 起点->每个转折节点->终点"""
    rows = []
    first = legs_raw[0]
    # 起点坐标: 工人位置 (W) 或某端点; 用首段的 from 推坐标不可得 -> 由调用方给起点
    pass


def export_escape(mine, sim, workers_xy, exits_xy, t_start_min, results_list, path):
    """results_list: [(t_arr_s_inf, legs|None, kx)] per worker"""
    with pd.ExcelWriter(path, engine='openpyxl') as w:
        for wi, (P, (t_arr, legs, kx)) in enumerate(zip(workers_xy, results_list),
                                                    start=1):
            sheet = f'工人{wi}逃生路径'
            if legs is None:
                pd.DataFrame([[None]*6], columns=['序号','x (m)','y (m)','z (m)',
                                '到达时刻（分钟）','巷道编号']).to_excel(
                    w, sheet_name=sheet, index=False)
                continue
            x0, y0, z0 = P
            rows = []
            t_in0 = legs[0][3]
            rows.append([0, round(x0,2), round(y0,2), round(z0,2),
                         round(t_in0/60.0, 2), ''])
            seq = 1
            for (e, fn, tn, ti, to_) in legs:
                if isinstance(tn, tuple) and tn[0] == 'EXIT':
                    ee_snap = exits_xy[tn[1]]        # (edge, s_dist)
                    eee, sdd = ee_snap
                    eu, ev = int(mine.u[eee]), int(mine.v[eee])
                    a = mine.P[eu]; b = mine.P[ev]
                    cc = a + (sdd / mine.L[eee]) * (b - a)
                else:
                    cc = mine.P[tn]
                rows.append([seq, round(float(cc[0]),2), round(float(cc[1]),2),
                             round(float(cc[2]),2), round(to_/60.0,2), mine.eid[e]])
                seq += 1
            df = pd.DataFrame(rows, columns=['序号','x (m)','y (m)','z (m)',
                                             '到达时刻（分钟）','巷道编号'])
            df.to_excel(w, sheet_name=sheet, index=False)


def main():
    for mk in (1, 2):
        mine = Mine(SRC + f'附件{mk}.xlsx')
        sp = SPEC[mk]
        eA, sA = mine.snap(sp['A'])
        eB, sB = mine.snap(sp['B'])
        sim1 = mine.simulate([(eA, sA, 0.0)])
        sim3 = mine.simulate([(eA, sA, 0.0), (eB, sB, sp['dtB'])])
        exits_snap = [mine.snap(P) for P in sp['exits']]

        # ---- P2 ----
        res2 = []
        for P in sp['workers']:
            ew, sw_ = mine.snap(P)
            r = time_dependent_shortest(mine, sim1, ew, sw_, 1.0, exits_snap, 1.0)
            res2.append(r)
        export_escape(mine, sim1, sp['workers'], exits_snap, 1.0, res2,
                      f'{OUT}/result2-{mk}.xlsx')

        # ---- P4 ----
        t_pub4 = sp['dtB'] * 60.0 + 60.0
        blocked = {e for e in range(len(mine.u))
                   if mine.depth_at(sim3, e, t_pub4) > H_CRIT}
        res4 = []
        for P in sp['workers']:
            ew, sw_ = mine.snap(P)
            r = time_dependent_shortest(mine, sim3, ew, sw_, t_pub4 / 60.0,
                                        exits_snap, 0.0, forbidden_edges=blocked)
            res4.append(r)
        export_escape(mine, sim3, sp['workers'], exits_snap, t_pub4 / 60.0, res4,
                      f'{OUT}/result4-{mk}.xlsx')
        print(f'mine{mk}: P2/P4 escape sheets written')
        for wi, (t, lg, kx) in enumerate(res2, 1):
            print(f'  P2 W{wi}: {t/60:.1f}min exit{kx+1}')
        for wi, (t, lg, kx) in enumerate(res4, 1):
            print(f'  P4 W{wi}: {t/60:.1f}min exit{kx+1}' if lg else f'  P4 W{wi}: NO ROUTE')


if __name__ == '__main__':
    main()
