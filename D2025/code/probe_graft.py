# -*- coding: utf-8 -*-
import sys, heapq
sys.path.insert(0, "/mnt/data20g/math-modeling/D2025/code")
from flood_core import Mine, Q_IN
import numpy as np

SRC = "/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/D题/附件/"

def graft_and_cascade(mk, A):
    mine = Mine(SRC + f"附件{mk}.xlsx")
    eA, sA = mine.snap(A)
    sim = mine.simulate([(eA, sA, 0.0)])
    M = len(mine.u); N = len(mine.ids); INF = float("inf")
    wet, share0, fdir = sim["wet"], sim["share"].copy(), sim["fdir"]
    t_enter, t_node = sim["t_enter"], sim["t_node"]
    tree_p = sim["tree_p"]
    children = [list(cs) for cs in sim["children"]]
    is_tree = np.zeros(M, dtype=bool)
    for cs in children:
        for c, ce in cs:
            is_tree[int(ce)] = True
    is_src = share0 >= 1 - 1e-12

    fake_id = N
    pinched = [e for e in range(M) if wet[e] and not is_tree[e] and not is_src[e]]
    for e in pinched:
        u, v = int(mine.u[e]), int(mine.v[e])
        if not np.isfinite(t_node[u]) and not np.isfinite(t_node[v]):
            continue
        if (not np.isfinite(t_node[v])) or (np.isfinite(t_node[u]) and (
                t_node[u] < t_node[v] - 1e-12 or (abs(t_node[u] - t_node[v]) <= 1e-12 and u < v))):
            att = u
        else:
            att = v
        children[att].append((fake_id, e))
        fake_id += 1

    Vsub = {}
    def calc_vsub(n):
        if n >= N:
            Vsub[("n", n)] = 0.0
            return 0.0
        tot = 0.0
        for (c, e) in children[n]:
            g = mine.gap_volume(e)
            Vsub[("e", e)] = g
            tot += g + calc_vsub(c)
        Vsub[("n", n)] = tot
        return tot

    sys.setrecursionlimit(100000)
    roots = {n for n in range(N) if np.isfinite(t_node[n]) and tree_p[n] < 0}
    for r in list(roots):
        calc_vsub(r)

    share = np.zeros(M)
    share[eA] = 1.0

    def distribute(n, w_in):
        if n >= N:
            return
        cs = children[n]
        if not cs:
            return
        vols = [Vsub[("e", e)] + Vsub.get(("n", c), 0.0) for (c, e) in cs]
        tot = sum(vols)
        if tot <= 0:
            return
        for (c, e), vv in zip(cs, vols):
            share[e] = max(share[e], w_in * vv / tot)
            if c < N and vv > 0:
                distribute(c, share[e] * Vsub.get(("n", c), 0.0) / vv)

    nu, nv = int(mine.u[eA]), int(mine.v[eA])
    gs = mine.gap_volume(eA)
    if mine.horizontal[eA]:
        tot2 = Vsub.get(("n", nu), 0.0) + Vsub.get(("n", nv), 0.0)
        denom = gs + tot2
        if denom > 0 and tot2 > 0:
            distribute(nu, Vsub.get(("n", nu), 0.0) / denom)
            distribute(nv, Vsub.get(("n", nv), 0.0) / denom)
    else:
        denom = gs + Vsub.get(("n", nu), 0.0)
        if denom > 0:
            distribute(nu, Vsub.get(("n", nu), 0.0) / denom)

    gap = np.array([mine.gap_volume(e) for e in range(M)])
    # map edge -> downstream Vsub via grafted child
    down_of = np.zeros(M)
    for n in range(N):
        for (c, e) in children[n]:
            down_of[int(e)] = Vsub.get(("n", c), 0.0)
    if mine.horizontal[eA]:
        down_of[eA] = Vsub.get(("n", nu), 0.0) + Vsub.get(("n", nv), 0.0)
    else:
        down_of[eA] = Vsub.get(("n", nu), 0.0)

    q0 = np.zeros(M)
    for e in range(M):
        if not wet[e] or share[e] <= 0 or not np.isfinite(t_enter[e]):
            continue
        denom = gap[e] + down_of[e]
        q0[e] = share[e] * (gap[e] / denom) if denom > 0 else share[e]
    # source net share
    if mine.horizontal[eA] or True:
        denom_s = gap[eA] + down_of[eA]
        if denom_s > 0:
            q0[eA] = max(q0[eA], gap[eA] / denom_s)

    print(f"mine{mk}: n_pinch={len(pinched)} sum_q0_raw={q0.sum():.6f} n_q0={int((q0>0).sum())}")
    q0 = q0 / q0.sum() if q0.sum() > 0 else q0

    rem = gap.copy(); last = np.full(M, INF); active = np.zeros(M); filled = np.full(M, INF)
    heap = []; seq = [0]

    def push(t, k, e):
        heapq.heappush(heap, (float(t), k, seq[0], int(e))); seq[0] += 1

    def apply(e, t):
        if active[e] > 0 and np.isfinite(last[e]) and t > last[e] and not np.isfinite(filled[e]):
            rem[e] -= active[e] * Q_IN * (t - last[e])
            if rem[e] < 0:
                rem[e] = 0.0
        last[e] = t

    def pred(e):
        if active[e] <= 1e-15 or rem[e] <= 1e-9 or np.isfinite(filled[e]):
            return INF
        return last[e] + rem[e] / (active[e] * Q_IN)

    def dests_of(e):
        nu_, nv_ = int(mine.u[e]), int(mine.v[e])
        fd = fdir[e]
        to_node = nv_ if (fd and fd[1] == nv_) else nu_
        out = []; seen = set()
        if to_node < N:
            for (c, ce) in children[to_node]:
                ce = int(ce)
                if wet[ce] and not np.isfinite(filled[ce]) and ce not in seen and ce != e:
                    out.append(ce); seen.add(ce)
        for ce in mine.adj[to_node]:
            ce = int(ce)
            if ce == e or ce in seen:
                continue
            if not wet[ce] or np.isfinite(filled[ce]):
                continue
            if is_tree[ce] or is_src[ce]:
                continue
            ou, ov = int(mine.u[ce]), int(mine.v[ce])
            if np.isfinite(t_node[ou]) and np.isfinite(t_node[ov]):
                out.append(ce); seen.add(ce)
        return out

    for e in range(M):
        if wet[e] and np.isfinite(t_enter[e]) and q0[e] > 0:
            push(t_enter[e], 0, e)
    while heap:
        t, kind, _, e = heapq.heappop(heap)
        if kind == 0:
            if np.isfinite(filled[e]) or active[e] > 0:
                continue
            last[e] = t; active[e] = q0[e]
            tf = pred(e)
            if np.isfinite(tf):
                push(tf, 1, e)
            continue
        if np.isfinite(filled[e]):
            continue
        apply(e, t)
        if rem[e] > 1e-6:
            tf = pred(e)
            if np.isfinite(tf):
                push(tf, 1, e)
            continue
        filled[e] = t; xfer = active[e]; active[e] = 0.0; rem[e] = 0.0
        if xfer <= 1e-15:
            continue
        dests = dests_of(e)
        if not dests:
            continue
        weights = []
        for ce in dests:
            apply(ce, t); weights.append(max(rem[ce], 0.0))
        s = sum(weights)
        if s <= 1e-9:
            weights = [1.0] * len(dests); s = float(len(dests))
        for ce, w in zip(dests, weights):
            apply(ce, t)
            if not np.isfinite(last[ce]):
                last[ce] = t
            active[ce] += xfer * (w / s)
            tf = pred(ce)
            if np.isfinite(tf):
                push(tf, 1, ce)
    for e in range(M):
        if wet[e] and not np.isfinite(filled[e]) and rem[e] <= 1e-6 and np.isfinite(last[e]):
            filled[e] = last[e]
    fin = filled[wet]; ninf = int((~np.isfinite(fin)).sum()); fin2 = fin[np.isfinite(fin)]
    Vgap = float(gap[wet].sum())
    print(f"  gapQ={Vgap/Q_IN/86400:.4f} inf={ninf} min={fin2.min()/60:.2f} "
          f"med={np.median(fin2)/60:.2f} max={fin2.max()/60:.2f} maxd={fin2.max()/86400:.2f}")
    st = sim["t_fill_static"][wet]
    st = st[np.isfinite(st)]
    print(f"  static min/med/maxd={st.min()/60:.2f}/{np.median(st)/60:.2f}/{st.max()/86400:.2f}")

graft_and_cascade(1, (5349.03, 4931.90, 10.00))
graft_and_cascade(2, (4143.12, 4376.28, 6.33))
