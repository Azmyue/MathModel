# -*- coding: utf-8 -*-
"""2025D 四问主求解器
问题1/3: 水流漫延仿真 -> result1-*.xlsx / result3-*.xlsx
问题2/4: 时变最短路逃生 -> result2-*.xlsx / result4-*.xlsx
"""
import sys, os, json
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flood_core import Mine, H_CRIT, H0, B_W, Q_IN
import heapq

BASE = '/mnt/data20g/math-modeling/D2025'
SRC = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/D题/附件/'
OUT = f'{BASE}/results'

V_DRY = 4.0      # 无水 m/s
V_DOWN = 2.0     # 顺水 (与流向同向) m/s
V_UP = 1.0       # 逆水 m/s


# ---------------- 问题 1 & 3: 仿真 + 结果表 ----------------
def solve_flood(mine, sources):
    return mine.simulate(sources)


def export_flood(sim, mine, path):
    import pandas as pd
    INF = float('inf')
    n_rows = [(pid, round(sim['t_node'][i] / 60.0, 2) if np.isfinite(sim['t_node'][i]) else None)
              for i, pid in enumerate(mine.ids)]
    e_rows = []
    for i, hid in enumerate(mine.eid):
        v = sim['t_fill'][i]
        e_rows.append((hid, round(v / 60.0, 2) if np.isfinite(v) else None))
    with pd.ExcelWriter(path, engine='openpyxl') as w:
        pd.DataFrame(n_rows, columns=['端点编号', '水流到达时刻（分钟）']).to_excel(
            w, sheet_name='端点水流到达时刻', index=False)
        pd.DataFrame(e_rows, columns=['巷道编号', '巷道充满水时刻（分钟）']).to_excel(
            w, sheet_name='巷道水流充满时刻', index=False)
    return len(n_rows), len(e_rows)


# ---------------- 问题 2 & 4: 时变最短路逃生 ----------------
def edge_pass(mine, sim, e, t_in_s, from_node, to_node):
    """工人 t_in_s 从 from_node 进入边 e 走向 to_node. 返回 (可行?, 到达秒)"""
    L = mine.L[e]
    te = sim['t_enter'][e]
    tb = mine.block_time(sim, e)
    if t_in_s >= tb:
        return False, None          # 该边已超过 0.3 m 水深
    if t_in_s < te:
        return True, t_in_s + L / V_DRY
    fwd = (to_node == int(mine.v[e]))
    d_u2v = mine.flow_dir(sim, e)
    v = V_DOWN if (fwd == d_u2v) else V_UP
    return True, t_in_s + L / v


def time_dependent_shortest(mine, sim, src_edge, s_dist, start_min, exits, t_notice_min,
                            forbidden_edges=None):
    """返回 (best_arrival_min, legs, exit_idx)
    legs: [(edge, from_node, to_node, t_in_s, t_out_s)] 含首段(从工人位置)和末段(到出口点)
    forbidden_edges: 问题4 中已不可行(被淹)的边集合"""
    INF = float('inf')
    if forbidden_edges is None:
        forbidden_edges = set()
    N = len(mine.ids)
    src_t = start_min * 60.0
    nu, nv = int(mine.u[src_edge]), int(mine.v[src_edge])

    best = (INF, None, -1)

    # 工人初始朝两个方向试探 (若起点边已被禁则直接失败)
    if src_edge in forbidden_edges:
        return best
    for target in (nu, nv):
        dist = {target: None}
        # 首段: 从源点到 target 端 (部分长度)
        seg_len = s_dist if target == nu else (mine.L[src_edge] - s_dist)
        te = sim['t_enter'][src_edge]
        tb = mine.block_time(sim, src_edge)
        if src_t >= tb:
            continue
        if src_t < te:
            tt = seg_len / V_DRY
        else:
            fwd = (target == nv)
            d = mine.flow_dir(sim, src_edge)
            v = V_DOWN if (fwd == d) else V_UP
            tt = seg_len / v
        t0 = src_t + tt
        # 时间依赖 Dijkstra
        D = {target: t0}
        prev = {}
        heap = [(t0, target)]
        settled = set()
        while heap:
            t, nd = heapq.heappop(heap)
            if nd in settled:
                continue
            settled.add(nd)
            for (ce, co) in mine.adj_any[nd]:
                if co in settled or ce in forbidden_edges:
                    continue
                ok, nt = edge_pass(mine, sim, ce, t, nd, co)
                if not ok:
                    continue
                if nt < D.get(co, INF):
                    D[co] = nt
                    prev[co] = (ce, nd, t, nt)
                    heapq.heappush(heap, (nt, co))
        # 各出口尝试
        for k, (ee, sd) in enumerate(exits):
            if ee in forbidden_edges:
                continue
            eu, ev = int(mine.u[ee]), int(mine.v[ee])
            for endn in (eu, ev):
                if endn not in D:
                    continue
                remain = sd if endn == eu else (mine.L[ee] - sd)
                going_to_v = (endn == eu)      # 从 u 端走向出口点 => 向 v 方向
                ok, tt2 = edge_pass_partial(mine, sim, ee, D[endn], endn, remain, going_to_v)
                if not ok:
                    continue
                tot = D[endn] + tt2
                if tot < best[0]:
                    chain = []
                    node = endn
                    while node in prev:
                        ce, fn, ti, to_ = prev[node]
                        chain.append((ce, fn, node, ti, to_))
                        node = fn
                    chain.reverse()
                    legs = ([(src_edge, ('W', 0), target, src_t, t0)] + chain +
                            [(ee, endn, ('EXIT', k), D[endn], tot)])
                    best = (tot, legs, k)
    return best


def edge_pass_partial(mine, sim, e, t_in_s, from_node, remain_len, going_to_v):
    """部分边长通行 (最后一段到出口点)"""
    te = sim['t_enter'][e]
    tb = mine.block_time(sim, e)
    if t_in_s >= tb:
        return False, None
    if t_in_s < te:
        return True, t_in_s + remain_len / V_DRY
    d = mine.flow_dir(sim, e)
    v = V_DOWN if (going_to_v == d) else V_UP
    return True, t_in_s + remain_len / v


# ---------------- 主流程 ----------------
def main():
    import pandas as pd
    results = {}

    mines = {}
    mines[1] = Mine(SRC + '附件1.xlsx')
    mines[2] = Mine(SRC + '附件2.xlsx')

    spec = {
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

    for mk in (1, 2):
        mine = mines[mk]
        sp = spec[mk]
        eA, sA = mine.snap(sp['A'])
        eB, sB = mine.snap(sp['B'])

        # ---- 问题1: A 单源 t=0 ----
        sim1 = mine.simulate([(eA, sA, 0.0)])
        n_r, e_r = export_flood(sim1, mine, f'{OUT}/result1-{mk}.xlsx')
        print(f'P1-mine{mk}: exported {n_r} nodes, {e_r} edges')
        results[f'p1_{mk}'] = {
            'reached': int(np.isfinite(sim1['t_node']).sum()),
            'wet': int(sim1['wet'].sum()),
            't_node_max_min': float(np.nanmax(np.where(np.isfinite(sim1['t_node']),
                                                       sim1['t_node'] / 60, np.nan))),
        }
        # 保存仿真供复用
        np.savez(f'{OUT}/sim1_{mk}.npz', **{k: v for k, v in sim1.items()
                                            if isinstance(v, np.ndarray)})

        # ---- 问题3: A(t=0) + B(t=dtB) 双源 ----
        sim3 = mine.simulate([(eA, sA, 0.0), (eB, sB, sp['dtB'])])
        export_flood(sim3, mine, f'{OUT}/result3-{mk}.xlsx')
        print(f'P3-mine{mk}: exported')
        results[f'p3_{mk}'] = {
            'reached': int(np.isfinite(sim3['t_node']).sum()),
            'wet': int(sim3['wet'].sum()),
        }
        np.savez(f'{OUT}/sim3_{mk}.npz', **{k: v for k, v in sim3.items()
                                            if isinstance(v, np.ndarray)})

        # ---- 问题2: 各矿工在 t=1min 出发 ----
        exits = [mine.snap(P) for P in sp['exits']]
        esc2 = []
        for wi, P in enumerate(sp['workers']):
            ew, sw = mine.snap(P)
            t_arr, legs, kx = time_dependent_shortest(
                mine, sim1, ew, sw, 0.0, exits, 1.0)
            # 注意: 出发时刻=通知后即刻; 全局钟以突水为零, 通知在第1分钟末
            t_start = 60.0
            # 重算一遍带出发延迟
            t_arr2, legs2, kx2 = time_dependent_shortest(
                mine, sim1, ew, sw, 1.0, exits, 1.0)
            arr_min = t_arr2 / 60.0
            route = [mine.eid[l[0]] for l in legs2 if l[1] != ('W', 0)]
            esc2.append({'worker': wi + 1, 'arrival_min': round(arr_min, 2),
                         'exit_idx': kx2, 'route': route})
            print(f'  P2-mine{mk} worker{wi+1}: arrive {arr_min:.1f} min via exit {kx2}, '
                  f'{len(route)} edges')
        results[f'p2_{mk}'] = esc2

        # ---- 问题4: 第二突水后调整 (方案发布于 B 突水后 1 分钟) ----
        tB = sp['dtB'] * 60.0
        t_pub4 = tB + 60.0
        # 冻结 t_pub4 时刻的水情: 已超 0.3m 的巷道不可通行
        blocked = set()
        for e in range(len(mine.u)):
            if mine.depth_at(sim3, e, t_pub4) > H_CRIT:
                blocked.add(e)
        esc4 = []
        for wi, P in enumerate(sp['workers']):
            ew, sw = mine.snap(P)
            t_arr4, legs4, kx4 = time_dependent_shortest(
                mine, sim3, ew, sw, t_pub4 / 60.0, exits, 0.0,
                forbidden_edges=blocked)
            if legs4 is None:
                esc4.append({'worker': wi + 1, 'arrival_min': None, 'exit_idx': -1,
                             'route': [], 'note': 'NO_ROUTE'})
                print(f'  P4-mine{mk} worker{wi+1}: NO ROUTE!')
                continue
            arr_min = t_arr4 / 60.0
            route = [mine.eid[l[0]] for l in legs4 if l[1] != ('W', 0)]
            esc4.append({'worker': wi + 1, 'arrival_min': round(arr_min, 2),
                         'exit_idx': kx4, 'route': route})
            print(f'  P4-mine{mk} worker{wi+1}: arrive {arr_min:.1f} min via exit {kx4}')
        results[f'p4_{mk}'] = esc4

    with open(f'{OUT}/summary.json', 'w') as f:
        json.dump(results, f, ensure_ascii=False, indent=1, default=str)
    print('ALL DONE')


if __name__ == '__main__':
    main()
