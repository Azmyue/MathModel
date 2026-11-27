# -*- coding: utf-8 -*-
"""Cascade fill: when an edge fills, its net share is handed to unfilled downstream wet edges.

q is dimensionless share (1 = full Q_IN). rem is m^3 remaining gap.

Pinched / 夹击 edges (wet but not on the first-wet tree) are grafted onto the
earlier-reached endpoint as leaf children so their gap volume enters the
share/Vsub budget. Initial q0 is computed from that grafted forest; the net
fill-rate sum is conserved per source (sum q0 = n_src), NOT renormalized to 1.

When a fill event has no local dests with remaining gap, leftover rate is
handed to other unfilled wet edges in the SAME wet-connected component so
flow cannot vanish while the pond still has capacity. Disjoint basins
(separate ponds) do not exchange flow.
"""
import heapq
import sys
import numpy as np


def cascade_fill(mine, t_enter, wet, fdir, share, Vsub, children, Q_IN, t_node=None):
    """Event-driven fill with downstream cascade of freed flow.

    Q_IN is passed in (from flood_core.Q_IN) so this module stays free of circular imports.
    t_node: per-node first-wet times; required to identify pinched edges (both ends finite).
    """
    M = len(mine.u)
    N = len(mine.ids)
    INF = float('inf')
    if t_node is None:
        t_node = np.full(N, INF)

    # --- identify tree / source / pinched ---
    is_tree = np.zeros(M, dtype=bool)
    for cs in children:
        for (_c, ce) in cs:
            is_tree[int(ce)] = True
    is_src = np.asarray(share, dtype=float) >= (1.0 - 1e-12)
    # copy children and graft pinched as leaf children on earlier endpoint
    children_g = [list(cs) for cs in children]
    fake = N
    for e in range(M):
        if (not wet[e]) or is_tree[e] or is_src[e]:
            continue
        u, v = int(mine.u[e]), int(mine.v[e])
        tu, tv = t_node[u], t_node[v]
        if (not np.isfinite(tu)) and (not np.isfinite(tv)):
            continue
        if (not np.isfinite(tv)) or (np.isfinite(tu) and (
                tu < tv - 1e-12 or (abs(tu - tv) <= 1e-12 and u < v))):
            att = u
        else:
            att = v
        children_g[att].append((fake, e))
        fake += 1

    # --- Vsub on grafted forest from wet roots (no tree parent) ---
    Vsub_g = {}

    def calc_vsub(n):
        if n >= N:
            Vsub_g[('n', n)] = 0.0
            return 0.0
        tot = 0.0
        for (c, e) in children_g[n]:
            g = mine.gap_volume(int(e))
            Vsub_g[('e', int(e))] = g
            tot += g + calc_vsub(c)
        Vsub_g[('n', n)] = tot
        return tot

    sys.setrecursionlimit(max(50000, N * 4 + 100))
    # roots: wet nodes with no first-wet-tree parent
    child_nodes = set()
    for cs in children:
        for (c, _ce) in cs:
            child_nodes.add(int(c))
    for n in range(N):
        if np.isfinite(t_node[n]) and n not in child_nodes:
            calc_vsub(n)

    # --- redistribute unit share from each source edge into grafted forest ---
    share_g = np.zeros(M)
    src_edges = [e for e in range(M) if is_src[e] and wet[e]]
    if not src_edges:
        # fallback: keep caller share for tree edges only
        share_g = np.array(share, dtype=float, copy=True)

    def distribute(n, w_in):
        if n >= N or w_in <= 0:
            return
        cs = children_g[n]
        if not cs:
            return
        vols = [Vsub_g[('e', int(e))] + Vsub_g.get(('n', c), 0.0) for (c, e) in cs]
        tot = sum(vols)
        if tot <= 0:
            return
        for (c, e), vv in zip(cs, vols):
            e = int(e)
            share_g[e] = max(share_g[e], w_in * vv / tot)
            if c < N and vv > 0:
                distribute(c, share_g[e] * Vsub_g.get(('n', c), 0.0) / vv)

    for e_src in src_edges:
        share_g[e_src] = max(share_g[e_src], 1.0)
        nu, nv = int(mine.u[e_src]), int(mine.v[e_src])
        gs = mine.gap_volume(e_src)
        if mine.horizontal[e_src]:
            tot2 = Vsub_g.get(('n', nu), 0.0) + Vsub_g.get(('n', nv), 0.0)
            denom = gs + tot2
            if denom > 0 and tot2 > 0:
                distribute(nu, Vsub_g.get(('n', nu), 0.0) / denom)
                distribute(nv, Vsub_g.get(('n', nv), 0.0) / denom)
        else:
            denom = gs + Vsub_g.get(('n', nu), 0.0)
            if denom > 0:
                distribute(nu, Vsub_g.get(('n', nu), 0.0) / denom)

    # downstream volume per edge via grafted child pointer
    down_of = np.zeros(M)
    for n in range(N):
        for (c, e) in children_g[n]:
            down_of[int(e)] = Vsub_g.get(('n', c), 0.0)
    for e_src in src_edges:
        nu, nv = int(mine.u[e_src]), int(mine.v[e_src])
        if mine.horizontal[e_src]:
            down_of[e_src] = Vsub_g.get(('n', nu), 0.0) + Vsub_g.get(('n', nv), 0.0)
        else:
            down_of[e_src] = Vsub_g.get(('n', nu), 0.0)

    gap = np.array([mine.gap_volume(e) for e in range(M)], dtype=float)
    q0 = np.zeros(M)
    for e in range(M):
        if (not wet[e]) or share_g[e] <= 0 or (not np.isfinite(t_enter[e])):
            continue
        denom = gap[e] + down_of[e]
        q0[e] = share_g[e] * (gap[e] / denom) if denom > 0 else share_g[e]
        q0[e] = max(float(q0[e]), 0.0)
    for e_src in src_edges:
        denom = gap[e_src] + down_of[e_src]
        if denom > 0:
            q0[e_src] = max(q0[e_src], gap[e_src] / denom)

    # Conserve per-source inflow: sum q0 = n_src  (NOT 1). Dual sources => 2.
    s_q = float(q0.sum())
    n_src = max(len(src_edges), 1)
    if s_q > 1e-12:
        q0 *= (float(n_src) / s_q)

    # wet-connected components (union-find on nodes via wet edges)
    parent = np.arange(N)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for e in range(M):
        if wet[e]:
            union(int(mine.u[e]), int(mine.v[e]))
    comp_of = np.array([find(int(mine.u[e])) for e in range(M)], dtype=int)

    rem = gap.copy()
    last = np.full(M, INF)
    active = np.zeros(M)
    filled = np.full(M, INF)

    heap = []
    seq = [0]
    REM_EPS = 1e-9

    def push(t, kind, e):
        heapq.heappush(heap, (float(t), kind, seq[0], int(e)))
        seq[0] += 1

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

    def dests_local(e):
        """Tree/graft children + adjacent wet unfilled edges at the flow node(s)."""
        nu, nv = int(mine.u[e]), int(mine.v[e])
        if mine.horizontal[e]:
            nodes = (nu, nv)
        else:
            fd = fdir[e]
            to_node = nv if (fd and fd[1] == nv) else nu
            nodes = (to_node,)
        out = []
        seen = set()
        for to_node in nodes:
            if not (0 <= to_node < N):
                continue
            for (_c, ce) in children_g[to_node]:
                ce = int(ce)
                if wet[ce] and (not np.isfinite(filled[ce])) and ce not in seen and ce != e:
                    out.append(ce)
                    seen.add(ce)
            for ce in mine.adj[to_node]:
                ce = int(ce)
                if ce == e or ce in seen:
                    continue
                if (not wet[ce]) or np.isfinite(filled[ce]):
                    continue
                out.append(ce)
                seen.add(ce)
        return out

    def dests_component(e):
        """Remaining unfilled wet edges in the same wet-connected pond."""
        c0 = int(comp_of[e])
        out = []
        for ce in range(M):
            if ce == e:
                continue
            if (not wet[ce]) or np.isfinite(filled[ce]):
                continue
            if int(comp_of[ce]) != c0:
                continue
            out.append(ce)
        return out

    def dests_of(e, t):
        """Local dests with rem>0; else same-component overflow. Never dump to empty."""
        cand = dests_local(e)
        live = []
        for ce in cand:
            apply(ce, t)
            if rem[ce] > REM_EPS and (not np.isfinite(filled[ce])):
                live.append(ce)
        if live:
            return live
        cand = dests_component(e)
        live = []
        for ce in cand:
            apply(ce, t)
            if rem[ce] > REM_EPS and (not np.isfinite(filled[ce])):
                live.append(ce)
        return live

    for e in range(M):
        if wet[e] and np.isfinite(t_enter[e]) and q0[e] > 0:
            push(t_enter[e], 0, e)

    while heap:
        t, kind, _, e = heapq.heappop(heap)
        if kind == 0:
            if np.isfinite(filled[e]) or active[e] > 0:
                continue
            last[e] = t
            active[e] = q0[e]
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
        filled[e] = t
        xfer = active[e]
        active[e] = 0.0
        rem[e] = 0.0
        if xfer <= 1e-15:
            continue
        dests = dests_of(e, t)
        if not dests:
            continue
        weights = [max(rem[ce], 0.0) for ce in dests]
        s = sum(weights)
        if s <= 1e-9:
            continue  # nothing left to take water; overflow leaves the pond
        for ce, w in zip(dests, weights):
            apply(ce, t)
            if not np.isfinite(last[ce]):
                last[ce] = t
            active[ce] += xfer * (w / s)
            tf = pred(ce)
            if np.isfinite(tf):
                push(tf, 1, ce)

    for e in range(M):
        if wet[e] and not np.isfinite(filled[e]) and rem[e] <= 1e-6:
            if np.isfinite(last[e]):
                filled[e] = last[e]
    return filled, q0
