# -*- coding: utf-8 -*-
"""论文全部图表 (数据从 results/*.npz 与重跑仿真读取, 禁编造)"""
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from flood_core import Mine, H_CRIT, H0, H_H, B_W, Q_IN

for f in ('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',):
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams['font.family'] = 'WenQuanYi Zen Hei'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'WenQuanYi Zen Hei']
plt.rcParams['mathtext.fontset'] = 'dejavusans'

SRC = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/D题/附件/'
FIG = '/mnt/data20g/math-modeling/D2025/figures'
os.makedirs(FIG, exist_ok=True)

m = {1: Mine(SRC + '附件1.xlsx'), 2: Mine(SRC + '附件2.xlsx')}
A = {1: (5349.03, 4931.90, 10.00), 2: (4143.12, 4376.28, 6.33)}
B = {1: (3760.40, 3808.33, 10.00), 2: (5883.14, 5643.35, 40.37)}
DTB = {1: 4, 2: 5}

sim1, sim3, srcs = {}, {}, {}
for mk in (1, 2):
    eA, sA = m[mk].snap(A[mk])
    eB, sB = m[mk].snap(B[mk])
    srcs[mk] = (eA, sA, eB, sB)
    sim1[mk] = m[mk].simulate([(eA, sA, 0.0)])
    sim3[mk] = m[mk].simulate([(eA, sA, 0.0), (eB, sB, DTB[mk])])


# ---------- 图1: 两矿巷道网络三维结构 ----------
def fig_network():
    fig = plt.figure(figsize=(11, 4.6))
    for i, mk in enumerate((1, 2)):
        ax = fig.add_subplot(1, 2, i + 1, projection='3d')
        mm = m[mk]
        for e in range(len(mm.u)):
            a, b = mm.P[mm.u[e]], mm.P[mm.v[e]]
            ax.plot([a[0], b[0]], [a[1], b[1]], [a[2], b[2]],
                    color='#9db8d2', lw=0.35, alpha=0.55)
        eA, _, _, _ = srcs[mk][0], None, None, None
        eA = srcs[mk][0]; eB = srcs[mk][2]
        pa = mm.coord_of(eA, srcs[mk][1]); pb = mm.coord_of(eB, srcs[mk][3])
        ax.scatter([pa[0]], [pa[1]], [pa[2]], color='red', s=42, label='突水点A')
        ax.scatter([pb[0]], [pb[1]], [pb[2]], color='darkorange', s=42, marker='^',
                   label='第二突水点B')
        ax.set_title(f'矿井{"一" if mk==1 else "二"}巷道网络 ({len(mm.ids)}端点/{len(mm.u)}巷道)',
                     fontsize=11)
        ax.set_xlabel('x/m', fontsize=8); ax.set_ylabel('y/m', fontsize=8)
        ax.set_zlabel('z/m', fontsize=8)
        ax.tick_params(labelsize=7)
        if mk == 1:
            ax.legend(fontsize=8, loc='upper left')
    plt.tight_layout()
    plt.savefig(f'{FIG}/fig1_network.png', dpi=200)
    plt.close()


# ---------- 图2: 波前速度对照 (Manning vs 供给波速) ----------
def fig_wave_speed():
    slopes = np.linspace(1e-5, 0.12, 300)
    v_manning = 60 * H0 ** (2 / 3) * np.sqrt(slopes)
    v_q = Q_IN / (B_W * H0) * np.ones_like(slopes)
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ax.loglog(slopes, v_manning, 'b-', lw=1.8, label='Manning重力流速 $(1/n)h_0^{2/3}i^{1/2}$')
    ax.loglog(slopes, v_q, 'r--', lw=2.0, label='连续性供给波速 $Q/(B h_0)$=1.25 m/s')
    sl_real = [m[mk].slope[m[mk].slope > 0] for mk in (1, 2)]
    sl_all = np.concatenate(sl_real)
    ax.hist(sl_all, bins=30, density=True, alpha=0.25, color='gray',
            label='实际底坡分布 (右轴示意)', zorder=0)
    for q in (0.05, 0.5, 0.95):
        ax.axvline(np.quantile(sl_all, q), color='gray', ls=':', lw=0.8)
    ax.set_xlabel('巷道底坡 $i$', fontsize=10)
    ax.set_ylabel('波前推进速度/(m/s)', fontsize=10)
    ax.legend(fontsize=8.5, loc='upper left')
    ax.grid(alpha=0.25, which='both')
    plt.tight_layout()
    plt.savefig(f'{FIG}/fig2_wavespeed.png', dpi=200)
    plt.close()
    return float(np.median(sl_all)), float(v_manning[len(slopes)//2]), float(np.quantile(sl_all, 0.5))


# ---------- 图3: 矿井一漫延快照 (平面 + 到达时刻色带) ----------
def fig_snapshot():
    mm = m[1]
    times = [(10, 't=10 min'), (30, 't=30 min'), (60, 't=60 min'), (98.64, 't=98.6 min')]
    fig, axes = plt.subplots(1, 4, figsize=(13.5, 4.2))
    tn = sim1[1]['t_node'] / 60.0
    for ax, (tt, ttl) in zip(axes, times):
        for e in range(len(mm.u)):
            a, b = mm.P[mm.u[e]], mm.P[mm.v[e]]
            tu, tv = tn[mm.u[e]], tn[mm.v[e]]
            te_e = sim1[1]['t_enter'][e] / 60.0
            # 边状态: 未湿 / 湿润中 / 已到两端
            if not np.isfinite(te_e) or te_e > tt:
                c = '#c9c9c9'; lw = 0.4; al = 0.45
            elif max(tu, tv) <= tt:
                c = '#1f5fbf'; lw = 0.85; al = 0.9
            else:
                c = '#7fa8e0'; lw = 0.65; al = 0.8
            ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=lw, alpha=al)
        pa = mm.coord_of(srcs[1][0], srcs[1][1])
        ax.scatter([pa[0]], [pa[1]], color='red', s=36, zorder=5)
        ax.set_title(ttl, fontsize=11)
        ax.set_aspect('equal')
        ax.tick_params(labelsize=6.5)
    plt.tight_layout()
    plt.savefig(f'{FIG}/fig3_snapshots.png', dpi=200)
    plt.close()


# ---------- 图4: 端点到达时刻直方图 (两矿对比 P1/P3) ----------
def fig_hist():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9))
    for i, mk in enumerate((1, 2)):
        ax = axes[i]
        t1 = sim1[mk]['t_node'][np.isfinite(sim1[mk]['t_node'])] / 60.0
        t3 = sim3[mk]['t_node'][np.isfinite(sim3[mk]['t_node'])] / 60.0
        bins = np.linspace(0, 160, 41)
        ax.hist(t1, bins=bins, alpha=0.75, label=f'问题一（单源）n={len(t1)}',
                color='#1f5fbf', edgecolor='white', lw=0.3)
        ax.hist(t3, bins=bins, alpha=0.55, label=f'问题三（双源）n={len(t3)}',
                color='#e07b28', edgecolor='white', lw=0.3)
        ax.set_title(f'矿井{"一" if mk==1 else "二"}：端点水流到达时刻分布', fontsize=11)
        ax.set_xlabel('到达时刻/分钟', fontsize=9.5)
        ax.set_ylabel('端点数', fontsize=9.5)
        ax.legend(fontsize=8.5)
        ax.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(f'{FIG}/fig4_hist.png', dpi=200)
    plt.close()


# ---------- 图5: 矿井二纵剖面 (高程-到达时刻散点, 显示盆地淹没) ----------
def fig_cross_section():
    mm = m[2]
    tn = sim1[2]['t_node']
    z = mm.P[:, 2]
    fig, ax = plt.subplots(figsize=(6.8, 4.1))
    mask_fin = np.isfinite(tn)
    sc = ax.scatter(z[mask_fin], tn[mask_fin] / 60.0, c=tn[mask_fin] / 60.0,
                    cmap='viridis_r', s=16, alpha=0.85)
    ax.scatter(z[~mask_fin], np.full((~mask_fin).sum(), 165), marker='x',
               color='#bbbbbb', s=14, label='未被淹没端点 (绘于上界)')
    ax.axhline(150.4, color='red', ls='--', lw=1,
               label='最远到达时刻 150.4 min')
    ax.set_xlabel('端点高程 z/m', fontsize=10)
    ax.set_ylabel('水流到达时刻/分钟', fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.25)
    plt.colorbar(sc, ax=ax, label='到达时刻/分钟')
    plt.tight_layout()
    plt.savefig(f'{FIG}/fig5_basin.png', dpi=200)
    plt.close()


# ---------- 图6: 充满时刻 vs 巷道长度/份额 ----------
def fig_fill():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9))
    for i, mk in enumerate((1, 2)):
        ax = axes[i]
        tf = sim1[mk]['t_fill'][np.isfinite(sim1[mk]['t_fill'])] / 3600.0
        L = m[mk].L[np.isfinite(sim1[mk]['t_fill'])]
        sh = sim1[mk]['share'][np.isfinite(sim1[mk]['t_fill'])]
        hb = ax.hexbin(L, tf, gridsize=32, cmap='YlGnBu', mincnt=1, xscale='log', yscale='log')
        ax.set_title(f'矿井{"一" if mk==1 else "二"}：充满时刻与巷道长度、流量份额',
                     fontsize=11)
        ax.set_xlabel('巷道长度/m (对数)', fontsize=9.5)
        ax.set_ylabel('充满时刻/h (对数)', fontsize=9.5)
        plt.colorbar(hb, ax=ax, label='巷道数')
    plt.tight_layout()
    plt.savefig(f'{FIG}/fig6_fill.png', dpi=200)
    plt.close()


# ---------- 图7: 问题二逃生路径图 (矿井一平面) ----------
def fig_escape():
    from solve_all import time_dependent_shortest
    mm = m[1]
    exits_xy = [(3252.16, 3326.63, 10.00), (3173.10, 2819.97, 10.00)]
    workers = [(5808.18, 5367.75, 10.00), (5194.00, 4785.31, 10.00),
               (6190.81, 3434.29, 10.00)]
    exits = [mm.snap(P) for P in exits_xy]
    wsnaps = [mm.snap(P) for P in workers]
    cols = ['#d62728', '#2ca02c', '#9467bd']
    fig, ax = plt.subplots(figsize=(7.6, 6.2))
    for e in range(len(mm.u)):
        a, b = mm.P[mm.u[e]], mm.P[mm.v[e]]
        ax.plot([a[0], b[0]], [a[1], b[1]], color='#d4d4d4', lw=0.4, zorder=0)
    for wi, ((ew, sw), P) in enumerate(zip(wsnaps, workers)):
        t_arr, legs, kx = time_dependent_shortest(mm, sim1[1], ew, sw, 1.0, exits, 1.0)
        pts = [P[:2]]
        for (e, fn, tn_, ti, to_) in legs:
            if isinstance(tn_, tuple) and tn_[0] == 'EXIT':
                ee, sd = exits[tn_[1]]
                a = mm.P[int(mm.u[ee])]; b = mm.P[int(mm.v[ee])]
                pc = a + (sd / mm.L[ee]) * (b - a)
                pts.append(pc[:2])
            else:
                pts.append(mm.P[int(tn_)][:2])
        pts = np.array(pts)
        arr_min = t_arr / 60.0
        ax.plot(pts[:, 0], pts[:, 1], color=cols[wi], lw=2.0,
                label=f'工人{wi+1}：{arr_min:.1f} min（{len(legs)-1}段）', zorder=3)
        ax.scatter(*pts[0], color=cols[wi], marker='*', s=140, zorder=4)
    for k, ex in enumerate(exits_xy):
        ax.scatter([ex[0]], [ex[1]], color='black', marker='s', s=70, zorder=4)
        ax.annotate(f'出入口{k+1}', (ex[0], ex[1]), textcoords='offset points',
                    xytext=(-30, -14), fontsize=9, weight='bold')
    pa = mm.coord_of(srcs[1][0], srcs[1][1])
    ax.scatter([pa[0]], [pa[1]], color='red', marker='o', s=90, zorder=4, label='突水点A₁')
    ax.annotate('A₁', (pa[0], pa[1]), textcoords='offset points', xytext=(6, 6),
                fontsize=10, weight='bold', color='red')
    ax.set_title('矿井一：问题二最佳逃生路径（通知后出发）', fontsize=12)
    ax.set_xlabel('x/m', fontsize=10); ax.set_ylabel('y/m', fontsize=10)
    ax.legend(fontsize=9, loc='lower left')
    ax.set_aspect('equal')
    ax.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(f'{FIG}/fig7_escape.png', dpi=200)
    plt.close()


if __name__ == '__main__':
    fig_network(); print('fig1 ok')
    med_slope, vm_mid, med_sl = fig_wave_speed(); print('fig2 ok median slope=%.4f manning@med=%.2f'%(med_sl,vm_mid))
    fig_snapshot(); print('fig3 ok')
    fig_hist(); print('fig4 ok')
    fig_cross_section(); print('fig5 ok')
    fig_fill(); print('fig6 ok')
    fig_escape(); print('fig7 ok')
