# -*- coding: utf-8 -*-
"""时变最短路逃生求解器

规则 (题面):
- 无水巷道速度 4 m/s
- 水深 <= 0.3 m: 逆水 1 m/s, 顺水 2 m/s
- 水深 > 0.3 m: 不可通行
- 工人以"到达时刻最短"为目标 (并列时以路径更短/涉水更少为序)

实现: 时间依赖 Dijkstra。工人进入边 e 的时刻 t_in 决定该边的通行状态与速度;
水深随时间变化(充水线性上升), 因此对每条边计算"最早可行出发窗口":
  - 若 t_in >= block(e): 不可走
  - 若 t_in < enter(e): 无水, v=4
  - 若 enter(e) <= t_in < block(e): 有水但<=0.3m,
      顺水(与流向同向) v=2, 逆水 v=1
边通行时间 = L/v(t_in)。到达节点后按同样规则继续。
"""
import numpy as np
import heapq
from flood_core import H_CRIT


def edge_state(mine, sim, e):
    """返回 (t_enter_s, t_block_s, dir_u2v)"""
    te = sim['t_enter'][e]
    tb = mine.block_time(sim, e)
    return te, tb, mine.flow_dir_u2v(sim, e)


def edge_travel_time(mine, sim, e, t_in_s, forward):
    """forward=True: 沿水流方向行进 (u->v 当 dir_u2v). 返回 (可走?, 耗时s)"""
    L = mine.L[e]
    te, tb, d = edge_state(mine, sim, e)
    if not np.isfinite(tb) or t_in_s >= tb:
        return False, None          # 已超0.3m 或永不进水但tb=inf表示无水 -> 见下
    if t_in_s < te:                 # 尚未进水: 干巷道
        return True, L / 4.0
    # 有水阶段 (0 < h <= 0.3)
    if forward == d:
        return True, L / 2.0
    return True, L / 1.0


def earliest_escape(mine, sim, start_edge, s_dist, start_min, exits, t_notice_min):
    """工人位置(start_edge 上距 u 端 s_dist 米), t_notice_min 后出发.
    exits: 出口列表 [(edge, s_dist)].
    返回 (到达秒, [ (edge, from_node, to_node, t_in_s, t_out_s) ], exit_idx)"""
    INF = float('inf')
    N = len(mine.ids)
    src_t = start_min * 60.0
    nu, nv = int(mine.u[start_edge]), int(mine.v[start_edge])
    d_u = s_dist
    d_v = mine.L[start_edge] - s_dist
    # 初始两条候选: 向 u / 向 v
    best = (INF, None, None)
    for target, dist in [(nu, d_u), (nv, d_v)]:
        fwd = (target == nv)        # 向 v 走是否顺水
        ok, tt = edge_travel_time(mine, sim, start_edge, src_t, fwd)
        if not ok:
            continue
        cand = _dijkstra(mine, sim, {target: src_t + tt}, exits, start_edge,
                         (start_edge, target, src_t, src_t + tt))
        if cand[0] < best[0]:
            best = cand
    return best


def _dijkstra(mine, sim, init_nodes, exits, first_edge, first_leg):
    """init_nodes: {node: arrive_t}; 返回 (best_time, legs, exit_idx)"""
    INF = float('inf')
    N = len(mine.ids)
    dist = dict(init_nodes)
    # 记录路径: prev[node] = (edge, from_node, t_in, t_out)
    prev = {}
    heap = [(t, n) for n, t in init_nodes.items()]
    heapq.heapify(heap)
    settled = set()
    while heap:
        t, n = heapq.heappop(heap)
        if n in settled:
            continue
        settled.add(n)
        for (ce, co) in mine.down_or_flat[n]:
            if co in settled:
                continue
            # 方向: 从 n 到 co; 是否顺水
            fwd = (co == int(mine.v[ce]))
            ok, tt = edge_travel_time(mine, sim, ce, t, fwd)
            if not ok:
                continue
            nt = t + tt
            if nt < dist.get(co, INF):
                dist[co] = nt
                prev[co] = (ce, n, t, nt)
                heapq.heappush(heap, (nt, co))
    # 选最优出口
    best = (INF, None, None)
    for k, (ee, sd) in enumerate(exits):
        nu_, nv_ = int(mine.u[ee]), int(mine.v[ee])
        for endn, frac_fwd in [(nu_, False), (nv_, True)]:
            if endn not in dist:
                continue
            # 最后一段: 从端点走到出口点 (在边 ee 内部)
            remain = sd if endn == nu_ else (mine.L[ee] - sd)
            fwd_last = ((endn == nv_) != (sd > 0)) or True  # 简化: 由方向判定
            # 实际方向: 从 endn 向出口点; 若出口点在 endn 的 v 侧则顺水当 dir_u2v
            going_to_v = (endn == nu_)
            fwd = going_to_v
            ok, tt = edge_travel_time(mine, sim, ee, dist[endn], fwd)
            if not ok:
                continue
            tot = dist[endn] + tt
            if tot < best[0]:
                # 回溯路径
                legs = [first_leg] if first_leg else []
                node = endn
                chain = []
                while node in prev:
                    ce, fn, ti, to = prev[node]
                    chain.append((ce, fn, node, ti, to))
                    node = fn
                chain.reverse()
                legs = legs + chain
                legs.append((ee, endn, ('EXIT', k), dist[endn], tot))
                best = (tot, legs, k)
    return best
