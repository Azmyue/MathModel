# -*- coding: utf-8 -*-
"""共享基座: 矿井巷道网络 + 突水水流漫延仿真引擎

模型口径 (论文第4章详述)
--------
A1 断面矩形 宽B=4m 高H=3m; 初始水位 h0=0.1m; 突水量 Q=30 m^3/min=0.5 m^3/s
A2 波前推进速度取 局部供给/重力 双限制:
     v_e = min( v_Q, v_M(e) ),  v_Q = Q/(B*h0) = 1.25 m/s
     v_M(e) = (1/n) h0^{2/3} sqrt(i_e), n=1/60 (Manning, 底坡 i_e)
   水平巷道 i=0 取 v_Q. 前缘由近源集中水流馈给, 推进速度不随下游分流转折衰减;
   分流规则决定各支路分得的水量份额, 进入充满计算 (A4).
A3 节点分流: 下行+水平邻边平均分流; 上行巷道不进水.
A4 充满时刻按"按需分水": 在首湿树上, 节点的来水份额按子树缺口体积比例分配,
     w(c) = w(parent)*V_sub(c)/sum(V_sub);  t_fill = t_enter + B*(H-h0)*L/(w*Q)
   物理含义: 水体优先充填更大的待容空间 (压强驱动), 总流量守恒.
A5 巷道中间突水源: 倾斜巷道全部顺坡下行; 水平巷道向两侧各半.
"""
import numpy as np
import sys
import pandas as pd
import heapq

B_W = 4.0            # 断面宽 m
H_H = 3.0            # 断面高 m
Q_IN = 30.0 / 60.0   # 0.5 m^3/s
H0 = 0.1             # 初始水位 m
H_CRIT = 0.3         # 涉水通行上限水深 m
N_MANNING = 1.0 / 60.0


class Mine:
    def __init__(self, xlsx_path):
        pts = pd.read_excel(xlsx_path, sheet_name='端点', header=None, skiprows=2,
                            names=['id', 'x', 'y', 'z'])
        edg = pd.read_excel(xlsx_path, sheet_name='巷道', header=None, skiprows=1,
                            names=['hid', 'p1', 'p2'])
        self.ids = pts['id'].tolist()
        self.nid = {pid: k for k, pid in enumerate(self.ids)}
        P = pts[['x', 'y', 'z']].values.astype(float)
        self.P = P
        self.eid = edg['hid'].tolist()
        u = np.array([self.nid[p] for p in edg['p1']])
        v = np.array([self.nid[p] for p in edg['p2']])
        swap = (P[v, 2] < P[u, 2] - 1e-12) | \
               ((np.abs(P[v, 2] - P[u, 2]) <= 1e-12) & (v < u))
        self.u = np.where(swap, v, u).astype(int)   # 低端点
        self.v = np.where(swap, u, v).astype(int)   # 高端点
        self.L = np.sqrt(((P[u] - P[v]) ** 2).sum(1))
        dz = np.abs(P[v, 2] - P[u, 2])
        self.slope = np.where(dz > 1e-9, dz / self.L, 0.0)
        self.horizontal = dz <= 1e-9
        N, M = len(self.ids), len(u)
        adj = [[] for _ in range(N)]
        for e in range(M):
            adj[self.u[e]].append(e)
            adj[self.v[e]].append(e)
        self.adj = [np.array(a, dtype=int) for a in adj]
        self.down_or_flat = []
        for n in range(N):
            cand = []
            for e in self.adj[n]:
                o = int(self.v[e]) if int(self.u[e]) == n else int(self.u[e])
                if self.P[o, 2] <= self.P[n, 2] + 1e-9:
                    cand.append((e, o))
            self.down_or_flat.append(cand)
        # 全向邻接 (逃生寻路用: 工人可走任何巷道)
        self.adj_any = []
        for n in range(N):
            lst = []
            for e in self.adj[n]:
                o = int(self.v[e]) if int(self.u[e]) == n else int(self.u[e])
                lst.append((e, o))
            self.adj_any.append(lst)

    # ---------------- 几何 ----------------
    def snap(self, P_xyz):
        """坐标 -> (edge_idx, s 沿u->v的距离 m) 最近投影"""
        a = self.P[self.u]; b = self.P[self.v]
        ab = b - a
        t = np.clip(((np.asarray(P_xyz, float) - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
        proj = a + t[:, None] * ab
        d = np.sqrt(((proj - np.asarray(P_xyz, float)) ** 2).sum(1))
        j = int(d.argmin())
        return j, float(t[j]) * float(self.L[j])

    def other(self, e, n):
        return int(self.v[e]) if int(self.u[e]) == n else int(self.u[e])

    def coord_of(self, e, s):
        """边 e 上距 u 端 s 米处的坐标"""
        a = self.P[self.u[e]]; b = self.P[self.v[e]]
        t = s / self.L[e]
        return a + t * (b - a)

    # ---------------- 水力学 ----------------
    def v_supply(self):
        return Q_IN / (B_W * H0)

    def v_manning(self, e):
        if self.horizontal[e]:
            return float('inf')
        return (1.0 / N_MANNING) * H0 ** (2.0 / 3.0) * np.sqrt(self.slope[e])

    def wave_speed(self, e):
        """波前推进速度 m/s (双限制)"""
        return float(min(self.v_supply(), self.v_manning(e)))

    def gap_volume(self, e):
        return B_W * (H_H - H0) * self.L[e]

    def full_volume(self, e):
        return B_W * H_H * self.L[e]

    # ---------------- 主仿真 ----------------
    def simulate(self, sources):
        """sources: [(edge_idx, s_dist_along_uv_m, start_min)] -> sim dict

        返回 (单位: 秒):
          t_node[N]   端点首次到水时刻
          t_enter[M]  巷道首次进水时刻
          t_fill[M]   巷道充满(水面达3m)时刻
          share[M]    按需分水份额
          fdir[M]     首次进水方向 (from,to) 节点对
          tree_p[N]   首湿树父节点; tree_e[N] 对应父边
        """
        INF = float('inf')
        N, M = len(self.ids), len(self.u)
        t_node = np.full(N, INF)
        t_enter = np.full(M, INF)
        fdir = [None] * M           # (from_node, to_node)
        tree_p = -np.ones(N, dtype=int)
        tree_e = -np.ones(N, dtype=int)

        # ---- 多源 Dijkstra (波前推进, 边权 L/v) ----
        heap = []
        cnt = [0]

        def push(t, n, pe, pf):
            heapq.heappush(heap, (t, cnt[0], n, pe, pf)); cnt[0] += 1

        src_edges = {}
        for (e, s, ts_min) in sources:
            ts = ts_min * 60.0
            src_edges[e] = (s, ts)
            if ts < t_enter[e]:
                t_enter[e] = ts
                nu, nv = int(self.u[e]), int(self.v[e])
                if self.horizontal[e]:
                    # 先向哪侧取决于距离? 记录双向, 首末由后续事件定; 这里记源方向
                    fdir[e] = (nv, nu)   # 倾斜/默认: 向低端
                else:
                    fdir[e] = (nv, nu)
        for e, (s, ts) in src_edges.items():
            nu, nv = int(self.u[e]), int(self.v[e])
            ve = self.wave_speed(e)
            if self.horizontal[e]:
                push(ts + (self.L[e] - s) / ve, nv, -1, -1)
                push(ts + s / ve, nu, -1, -1)
            else:
                push(ts + s / ve, nu, -1, -1)   # 全部顺坡流向低端点 u
        # 源点本身: 突水即刻淹没源位置, 把源点也压入堆 (t=ts, 无父)
        # (保证源点所在节点集合完整; 源点在边内部不对应节点, 故跳过)

        # ---- 主循环: 多源 Dijkstra 定首湿树 ----
        settled = np.zeros(N, dtype=bool)
        wet = np.zeros(M, dtype=bool)
        for e in src_edges:
            wet[e] = True
        while heap:
            t, _, nd, pe, pn = heapq.heappop(heap)
            if settled[nd]:
                continue
            settled[nd] = True
            t_node[nd] = t
            tree_p[nd] = pn if pe >= 0 else -1
            tree_e[nd] = pe if pe >= 0 else -1
            if pe >= 0:
                if fdir[pe] is None:
                    fdir[pe] = (pn, nd)
                te_calc = t - self.L[pe] / self.wave_speed(pe)
                if not np.isfinite(t_enter[pe]) or te_calc < t_enter[pe]:
                    t_enter[pe] = te_calc
                wet[pe] = True
            for (ce, co) in self.down_or_flat[nd]:
                if co == pn and ce == pe:
                    continue
                if settled[co]:
                    continue
                if wet[ce]:
                    # 夹击边: 本端此刻也有水渗入, 进水时刻取更早者
                    if t < t_enter[ce]:
                        t_enter[ce] = t
                    continue          # 已湿润巷道不再成为新前缘
                push(t + self.L[ce] / self.wave_speed(ce), co, ce, nd)
                wet[ce] = True

        # ---- 首湿树上的分流与充满时刻 ----
        # 口径 (体积加权按需分水):
        #   节点入流按各支路【子树待容体积】加权分配 → 同一节点下各支路
        #   "同时充满" (体积/流量 = 子树总体积/入流, 对所有支路相同).
        #   该口径满足总流量守恒, 且消除按条数均分在深链上的份额指数衰减.
        children = [[] for _ in range(N)]
        for nd in range(N):
            if tree_e[nd] >= 0 and tree_p[nd] >= 0:
                children[tree_p[nd]].append((nd, tree_e[nd]))

        Vsub = {}          # ('n',n)->子树总缺口; ('e',e)->边自身缺口

        def calc_vsub(n):
            tot = 0.0
            for (c, e) in children[n]:
                g = self.gap_volume(e)
                Vsub[('e', e)] = g
                tot += g + calc_vsub(c)
            Vsub[('n', n)] = tot
            return tot

        sys.setrecursionlimit(50000)
        roots_done = set()
        for e, (s, ts) in src_edges.items():
            for nn in (int(self.u[e]), int(self.v[e])):
                if nn not in roots_done:
                    calc_vsub(nn)
                    roots_done.add(nn)

        share = np.zeros(M)      # 流经边 e 的流量份额

        def node_inflow(e, to_node):
            """流经边 e 的水中到达 to_node 的部分 (其余消耗在本边充水)"""
            denom = self.gap_volume(e) + Vsub[('n', to_node)]
            if denom <= 0:
                return 0.0
            return share[e] * Vsub[('n', to_node)] / denom

        def distribute(n, w_in):
            cs = children[n]
            if not cs:
                return
            vols = [Vsub[('e', e)] + Vsub[('n', c)] for (c, e) in cs]
            tot = sum(vols)
            if tot <= 0:
                return
            for (c, e), vv in zip(cs, vols):
                share[e] = max(share[e], w_in * vv / tot)
                distribute(c, share[e] * Vsub[('n', c)] / vv)

        for e, (s, ts) in src_edges.items():
            nu, nv = int(self.u[e]), int(self.v[e])
            share[e] = max(share[e], 1.0)
            if self.horizontal[e]:
                # 源巷道缺口由两侧来水共同充: 到达每端的份额按端侧子树体积比
                tot2 = Vsub[('n', nu)] + Vsub[('n', nv)]
                distribute(nu, share[e] * Vsub[('n', nu)] / tot2)
                distribute(nv, share[e] * Vsub[('n', nv)] / tot2)
            else:
                distribute(nu, node_inflow(e, nu))

        # 兜底: 所有湿但缺进水时刻的边 (两端夹击), 进水=较早端到水时刻
        for e in range(M):
            if wet[e] and not np.isfinite(t_enter[e]):
                te2 = min(t_node[int(self.u[e])], t_node[int(self.v[e])])
                if np.isfinite(te2):
                    t_enter[e] = te2

        # 夹击边 (非树边但两端皆达水): 由较早端所在支路充水
        w_in = {}     # node -> 树上入流份额

        def collect_w(root, w):
            from collections import deque as _dq2
            dq2 = _dq2([(root, w)])
            while dq2:
                nn, ww = dq2.popleft()
                w_in[nn] = max(w_in.get(nn, 0.0), ww)
                cs = children[nn]
                k = len(cs)
                if k == 0:
                    continue
                for (c, e) in cs:
                    vols = Vsub[('e', e)] + Vsub[('n', c)]
                    dq2.append((c, ww * vols / sum(
                        Vsub[('e', ee)] + Vsub[('n', cc)] for cc, ee in cs)))

        for e, (s, ts) in src_edges.items():
            nu_, nv_ = int(self.u[e]), int(self.v[e])
            if self.horizontal[e]:
                tot2 = Vsub[('n', nu_)] + Vsub[('n', nv_)]
                collect_w(nu_, share[e] * Vsub[('n', nu_)] / tot2)
                collect_w(nv_, share[e] * Vsub[('n', nv_)] / tot2)
            else:
                collect_w(nu_, node_inflow(e, nu_))

        for e in range(M):
            if wet[e] and share[e] <= 0:
                # 双侧夹击: 两侧支路的水都参与本边充水, 取流量之和
                cands_w = [w_in.get(nn, 0.0) for nn in
                           (int(self.u[e]), int(self.v[e]))
                           if np.isfinite(t_node[nn]) and w_in.get(nn, 0) > 0]
                if cands_w:
                    share[e] = sum(cands_w)

        # 充满时刻 (静态按需分水, 保留作对照): 本边缺口 / 净充水流量
        t_fill_static = np.full(M, INF)
        for e in range(M):
            if wet[e] and share[e] > 0:
                nu, nv = int(self.u[e]), int(self.v[e])
                fd = fdir[e]
                to_node = nv if (fd and fd[1] == nv) else nu
                denom = self.gap_volume(e) + Vsub.get(('n', to_node), 0.0)
                q_net = share[e] * (self.gap_volume(e) / denom) if denom > 0 else share[e]
                q_net = max(q_net, 1e-12)
                t_fill_static[e] = t_enter[e] + self.gap_volume(e) / (q_net * Q_IN)

        # 级联充满: 上游充满后净份额转给下游未充满湿边 (Q_IN 传入)
        from cascade_fill import cascade_fill
        t_fill, q0 = cascade_fill(
            self, t_enter, wet, fdir, share, Vsub, children, Q_IN, t_node=t_node)

        return {'t_node': t_node, 't_enter': t_enter, 't_fill': t_fill,
                't_fill_static': t_fill_static, 'q0': q0,
                'share': share, 'fdir': fdir, 'wet': wet,
                'tree_p': tree_p, 'tree_e': tree_e,
                'children': children, 'Vsub': Vsub}

    # ---------------- 水深与可通行性 ----------------
    def depth_at(self, sim, e, t_s):
        te = sim['t_enter'][e]; tf = sim['t_fill'][e]
        if t_s < te:
            return 0.0
        if not np.isfinite(tf) or tf <= te:
            return H_H
        return min(H_H, H0 + (H_H - H0) * (t_s - te) / max(tf - te, 1e-9))

    def block_time(self, sim, e):
        """水深超过 0.3m 的时刻(s); 永不进水=inf"""
        te = sim['t_enter'][e]; tf = sim['t_fill'][e]
        if not np.isfinite(te):
            return float('inf')
        if not np.isfinite(tf) or tf <= te:
            return te + 1e-9
        return te + (H_CRIT - H0) / (H_H - H0) * (tf - te)

    def flow_dir(self, sim, e):
        """水流方向 (from,to): 倾斜边恒为 高->低 (v->u); 水平边取首湿方向"""
        nu, nv = int(self.u[e]), int(self.v[e])
        if not self.horizontal[e]:
            return (nv, nu)
        fd = sim['fdir'][e]
        return fd if fd is not None else (nu, nv)
