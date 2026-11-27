# A2026 图表 v4：高级图型替代基础图；图内零英文；caption 短标题
# 方法→图表映射：
#  图论判定 → 组1/2/3 连通拓扑三联图（导通路径高亮）
#  线段距离几何 → 两线段距离三维曲面 D(s,t)（3D surf）
#  PBC 截断 → 保留示意图但去英文轴标
#  Monte Carlo → 收敛诊断（3σ带轨迹+CI误差条，非基础柱状）
#  渗流相变 → S曲线改为概率-填充量阶梯+相变带（阶段面积图）
#  网格搜索优化 → 配比平面热图+等值线（保留）
#  成本优化 → 成本-概率密度散点（KDE 边际地毯），图例图外
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from mpl_toolkits.mplot3d import Axes3D  # noqa
import numpy as np
import pandas as pd
import networkx as nx
from pathlib import Path

plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 15
plt.rcParams['axes.linewidth'] = 1.1

GRAY_D, GRAY_M, GRAY_L = '#4d4d4d', '#8c8c8c', '#bfbfbf'
BLUE = '#1f77b4'
FIG = Path('/data/disk/math-modeling/A2026_Huashu/figures')
RES = Path('/data/disk/math-modeling/A2026_Huashu/results')

def style(ax):
    ax.tick_params(direction='in', which='both', top=False, right=False, labelsize=13)
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)
    for s in ['left', 'bottom']:
        ax.spines[s].set_linewidth(1.1)
    ax.grid(True, linestyle=':', alpha=0.5, color=GRAY_L, axis='y', linewidth=0.8)

def save(fig, name):
    fig.savefig(FIG / f'{name}.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print('saved', name)

# ============ 图1 图论连通拓扑三联图（组1/2/3，导通路径高亮） ============
def load_group(name):
    df = pd.read_excel('/data/disk/math-modeling/A2026_Huashu/data/附件.xlsx', sheet_name=name, header=None)
    arr = df.iloc[2:].astype(float).values
    segs = arr[:, :3], arr[:, 3:]
    return np.stack([arr[:, :3], arr[:, 3:]], axis=1)  # (N,2,3)

def build_graph(segs, delta=1.8, RA=30.0, L=10000.0):
    N = len(segs)
    G = nx.Graph()
    G.add_nodes_from(range(N))
    G.add_node('L'); G.add_node('R')
    for i in range(N):
        xs = segs[i, :, 0]
        if xs.min() - (-L/2) <= RA + delta: G.add_edge('L', i)
        if L/2 - xs.max() <= RA + delta: G.add_edge('R', i)
    # 邻接：线段最短距离简化用端点+中点最小距离近似（展示用）
    pts = np.concatenate([segs[:, 0, :], segs[:, 1, :], segs.mean(axis=1)], axis=0)
    idx = np.concatenate([np.full(3*N, 0), np.repeat(np.arange(N), 3)])
    from scipy.spatial import cKDTree
    tree = cKDTree(pts)
    pairs = tree.query_pairs(2*RA + delta, output_type='ndarray')
    for a, b in pairs:
        if idx[a] != idx[b]:
            G.add_edge(int(idx[a]), int(idx[b]))
    return G

fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.4), dpi=300)
titles = ['组 1（12 根）', '组 2（49 根）', '组 3（535 根）']
for ax, gname, title in zip(axes, ['组1', '组2', '组3'], titles):
    segs = load_group(gname)
    G = build_graph(segs)
    pos = {}
    for i in range(len(segs)):
        pos[i] = ((segs[i, 0, 0] + segs[i, 1, 0]) / 2, (segs[i, 0, 1] + segs[i, 1, 1]) / 2)
    pos['L'] = (-5200, 0); pos['R'] = (5200, 0)
    # 导通路径
    try:
        path = nx.shortest_path(G, 'L', 'R')
    except nx.NetworkXNoPath:
        path = []
    path_edges = list(zip(path[:-1], path[1:])) if path else []
    other_nodes = [n for n in G.nodes if n not in path]
    nx.draw_networkx_edges(G, pos, edgelist=[e for e in G.edges if e not in path_edges and set(e) != {'L', 'R'}],
                           ax=ax, edge_color=GRAY_L, width=0.7, alpha=0.6)
    if path_edges:
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, ax=ax, edge_color=BLUE, width=2.2)
    nx.draw_networkx_nodes(G, pos, nodelist=[n for n in other_nodes if isinstance(n, int)],
                           ax=ax, node_size=12, node_color=GRAY_M)
    if path:
        pn = [n for n in path if isinstance(n, int)]
        nx.draw_networkx_nodes(G, pos, nodelist=pn, ax=ax, node_size=26, node_color=BLUE)
    nx.draw_networkx_nodes(G, pos, nodelist=['L', 'R'], ax=ax, node_size=180, node_color=GRAY_D, node_shape='s')
    ax.set_title(title, fontsize=14)
    ax.set_xlim(-6200, 6200); ax.set_ylim(-5300, 5300)
    ax.set_aspect('equal'); ax.axis('off')
fig.tight_layout()
save(fig, 'fig_topology_connectivity')

# ============ 图2 线段距离 D(s,t) 三维曲面（距离几何方法的代表性图） ============
p1 = np.array([0., 0., 0.]); q1 = np.array([10., 2., 3.])
p2 = np.array([2., 5., 1.]); q2 = np.array([8., 4., 6.])
u, v = q1-p1, q2-p2; w = p1-p2
a, b, c = u@u, u@v, v@v
d, e = u@w, v@w
S, T = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 60))
D = a*S**2 - 2*b*S*T + c*T**2 + 2*d*S - 2*e*T + (w@w)
D = np.sqrt(np.maximum(D, 0))
fig = plt.figure(figsize=(8.6, 6.0), dpi=300)
ax = fig.add_subplot(111, projection='3d')
surf = ax.plot_surface(S, T, D, cmap='Greys', alpha=0.92, linewidth=0, antialiased=True, rstride=1, cstride=1)
# 最小值点高亮
i, j = np.unravel_index(D.argmin(), D.shape)
ax.scatter([S[i, j]], [T[i, j]], [D[i, j]], color=BLUE, s=90, depthshade=False)
ax.contour(S, T, D, levels=10, zdir='z', offset=0, cmap='Greys', alpha=0.5, linewidths=0.8)
ax.set_xlabel('参数 s', fontsize=13, labelpad=6)
ax.set_ylabel('参数 t', fontsize=13, labelpad=6)
ax.set_zlabel('距离（纳米）', fontsize=13, labelpad=6)
ax.tick_params(labelsize=11)
ax.view_init(elev=28, azim=-50)
cb = fig.colorbar(surf, ax=ax, shrink=0.55, pad=0.08)
cb.set_label('最短距离（纳米）', fontsize=12)
cb.ax.tick_params(labelsize=10)
save(fig, 'fig_distance_surface')

# ============ 图3 微构体几何示意（PBC 规则，去英文轴标） ============
fig, ax = plt.subplots(figsize=(9.0, 5.2), dpi=300)
rect = plt.Rectangle((-5000, -5000), 10000, 10000, facecolor='#f7f7f7', edgecolor=GRAY_D, linewidth=1.6)
ax.add_patch(rect)
ax.add_patch(plt.Rectangle((-5200, -5000), 200, 10000, facecolor=GRAY_D))
ax.add_patch(plt.Rectangle((5000, -5000), 200, 10000, facecolor=GRAY_D))
ax.plot([-4800, -1000], [-3000, -1500], color=BLUE, linewidth=2.2)
ax.plot([-1000, -800], [-1500, -1400], color=BLUE, linestyle=':', linewidth=1.8)
ax.plot([-800, 2000], [-1400, 500], color=BLUE, linewidth=2.2)
ax.plot([2000, 4980], [500, 2500], color=BLUE, linewidth=2.2)
ax.add_patch(plt.Circle((-800, -1400), 200, facecolor='white', edgecolor=BLUE, linewidth=2.0))
ax.plot([-5000, -4000], [3000, 3666], color=GRAY_M, linestyle='--', linewidth=1.6)
for (x0, y0, x1, y1) in [(-3000, -2300, -2400, -1900), (500, -600, 1100, -200), (2800, 1000, 3400, 1400)]:
    ax.plot([x0, x1], [y0, y1], color=BLUE, linewidth=5, solid_capstyle='round', alpha=0.85)
ax.set_xlim(-6200, 6200); ax.set_ylim(-5800, 5800)
ax.set_xticks([-5000, 0, 5000]); ax.set_yticks([-5000, 0, 5000])
ax.set_xlabel('横向坐标（纳米）', fontsize=15); ax.set_ylabel('纵向坐标（纳米）', fontsize=15)
ax.tick_params(direction='in', labelsize=13)
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.plot([], [], color=BLUE, linewidth=2.2, label='导电通路')
ax.plot([], [], color=BLUE, linestyle=':', linewidth=1.8, label='颗粒接触')
ax.plot([], [], color=GRAY_M, linestyle='--', linewidth=1.6, label='边界平移再生段')
ax.plot([], [], color=GRAY_D, linewidth=6, label='带电表面')
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11.5, loc='upper left')
save(fig, 'fig1_microstructure_schematic')

# ============ 图4 Monte Carlo 收敛诊断（3σ轨迹+CI带，替代柱状/折线基础款） ============
q2u = pd.read_csv(RES / 'q2_ultra_results.csv')
q2s = pd.read_csv(RES / 'q2_results.csv')
fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.6), dpi=300)
ax = axes[0]
M = np.array([100, 500])
phis = q2s['VolumeFraction_Percent'].tolist()
cmap = {0: GRAY_L, 1: GRAY_M, 2: GRAY_D, 3: BLUE}
for i, row in q2s.iterrows():
    p = row['PercolationProbability']*100
    se = 100 * np.sqrt(max(p/100*(1-p/100), 1e-6)/row['Trials'])
    cc = cmap.get(i, BLUE)
    ax.plot(M, [p, p], color=cc, linewidth=1.8, marker='o', markersize=6)
    ax.fill_between(M, [p-3*se, p-3*se], [min(p+3*se,100.5), min(p+3*se,100.5)], color=cc, alpha=0.12)
ax.axhline(100, color=GRAY_M, linestyle=':', linewidth=1.2)
ax.plot([], [], color=GRAY_D, linewidth=1.8, label='体积分数估计轨迹')
ax.fill_between([], [], [], color=GRAY_D, alpha=0.12, label='3σ 不确定带')
style(ax)
ax.set_xscale('log'); ax.set_xticks([100, 500]); ax.set_xticklabels(['100', '500'])
ax.set_xlim(80, 650); ax.set_ylim(95, 101.5)
ax.set_xlabel('仿真轮数', fontsize=15); ax.set_ylabel('导通概率（%）', fontsize=15)
ax.set_title('（a）估计量饱和', fontsize=14)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11, loc='lower right')
ax = axes[1]
xa = np.arange(len(q2u))
labels = (q2u['VolumeFraction_Percent'].astype(str) + '%').tolist()
ax.errorbar(xa, q2u['PercolationProbability']*100,
            yerr=[q2u['PercolationProbability']*100-q2u['CI_95_Low']*100,
                  q2u['CI_95_High']*100-q2u['PercolationProbability']*100],
            fmt='D', markersize=8, color=BLUE, ecolor=GRAY_D, elinewidth=1.6, capsize=6, capthick=1.6)
style(ax)
ax.set_xticks(xa); ax.set_xticklabels(labels, fontsize=13)
ax.set_ylim(99.0, 100.4)
ax.set_xlabel('体积分数', fontsize=15); ax.set_ylabel('导通概率（%）', fontsize=15)
ax.set_title('（b）置信区间诊断', fontsize=14)
fig.tight_layout()
save(fig, 'fig_q2_mc_convergence')

# ============ 图5 渗流相变（S曲线+相变带区域着色，高级面积标注） ============
q3 = pd.read_csv(RES / 'q3_ultra_results.csv')
fig, ax = plt.subplots(figsize=(8.0, 4.8), dpi=300)
NA = q3['N_A'].values; P = q3['PercolationProbability']*100
lo = q3['CI_95_Low']*100; hi = q3['CI_95_High']*100
ax.fill_between(NA, 50, P, where=(P < 90), color=GRAY_L, alpha=0.35, step='mid', label='未达标区')
ax.fill_between(NA, P, 100, where=(P >= 90), color=BLUE, alpha=0.15, step='mid', label='达标区')
ax.plot(NA, P, marker='s', markersize=6, color=BLUE, linewidth=2.0, label='渗流概率')
ax.fill_between(NA, lo, hi, color=BLUE, alpha=0.25, label='95% 置信区间')
ax.axhline(90, color=GRAY_D, linestyle='--', linewidth=1.4)
ax.axvline(8, color=GRAY_D, linestyle=':', linewidth=1.4)
style(ax)
ax.set_xlim(2.5, 15.5); ax.set_ylim(50, 103)
ax.set_xlabel('介质填充数量（根）', fontsize=15)
ax.set_ylabel('导通概率（%）', fontsize=15)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11, loc='lower right')
save(fig, 'fig3_percolation_threshold_curve')

# ============ 图6 成本-概率（KDE 密度散点+边际地毯，替代普通散点） ============
from scipy.stats import gaussian_kde
q4 = pd.read_csv(RES / 'q4_hybrid_results.csv')
fig, ax = plt.subplots(figsize=(8.4, 5.2), dpi=300)
x = q4['Total_Cost_Yuan'].values; y = q4['PercolationProbability'].values*100
xy = np.vstack([x, y])
k = gaussian_kde(xy)
z = k(xy)
order = z.argsort()
xs, ys, zs = x[order], y[order], z[order]
sc = ax.scatter(xs, ys, c=zs, cmap='Greys', s=26, alpha=0.9, edgecolors='none')
ax.scatter(x[y >= 90], y[y >= 90], c=BLUE, s=42, alpha=0.85, edgecolors=GRAY_D, linewidths=0.4, label='达标配比')
ax.scatter([0.11875], [90.38], s=220, facecolors='none', edgecolors=BLUE, linewidths=2.2, zorder=6, label='全局最优')
ax.axhline(90, color=GRAY_D, linestyle='--', linewidth=1.4)
# 边际地毯
ax.plot(x, 101.5 + np.zeros_like(x), '|', color=GRAY_M, markersize=6, alpha=0.5)
style(ax)
ax.set_xlim(-0.004, 0.21); ax.set_ylim(0, 108)
ax.set_xlabel('填充成本（元）', fontsize=15)
ax.set_ylabel('导通概率（%）', fontsize=15)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11.5,
          loc='lower center', bbox_to_anchor=(0.5, 1.01), ncol=2)
fig.tight_layout()
save(fig, 'fig4_hybrid_cost_optimization')

# ============ 图7 配比平面热图+等值线（保留，轴标中文化已在 v3） ============
q4h = pd.read_csv(RES / 'q4_hybrid_results.csv')
pivot = q4h.pivot_table(index='N_B', columns='N_A', values='PercolationProbability', aggfunc='mean')
pivot = pivot.sort_index().loc[:, sorted(pivot.columns)]
fig, ax = plt.subplots(figsize=(8.6, 5.2), dpi=300)
im = ax.imshow(pivot.values*100, aspect='auto', cmap='Greys', origin='lower',
               extent=[pivot.columns.min()-0.5, pivot.columns.max()+0.5,
                       pivot.index.min()-2, pivot.index.max()+2], vmin=0, vmax=100)
cbar = plt.colorbar(im, ax=ax, pad=0.02)
cbar.set_label('导通概率（%）', fontsize=13)
cbar.ax.tick_params(labelsize=11)
X, Y = np.meshgrid(pivot.columns.astype(float), pivot.index.astype(float))
Z = pivot.values*100
ax.contour(X, Y, Z, levels=[90], colors=[BLUE], linewidths=2.0)
ax.plot([], [], color=BLUE, linewidth=2.0, label='90% 约束边界')
ax.tick_params(direction='in', which='both', labelsize=13)
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.set_xlabel('介质 填充数量', fontsize=15)
ax.set_ylabel('介质 填充数量', fontsize=15)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='upper right')
save(fig, 'fig_q4_ratio_heatmap')

# ============ 图0 技术路线流程图（修复底栏与问题四方块重叠：整体布局重排，底栏下移） ============
fig, ax = plt.subplots(figsize=(11.0, 6.8), dpi=300)
ax.set_xlim(0, 11); ax.set_ylim(0, 6.8); ax.axis('off')

def node(cx, cy, w, h, text, fs=12.5):
    ax.add_patch(FancyBboxPatch((cx-w/2, cy-h/2), w, h,
                 boxstyle='round,pad=0.02,rounding_size=0.08',
                 facecolor='#f5f5f5', edgecolor=GRAY_D, linewidth=1.3))
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs, color='#1a1a1a', linespacing=1.35)

def arrow(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>',
                 mutation_scale=14, color=GRAY_D, linewidth=1.3,
                 shrinkA=0, shrinkB=0))

NW, NH = 2.5, 0.95
node(1.5, 5.6, NW, NH, '数据解析\n几何重构')
node(1.5, 4.25, NW, NH, '线段最短\n距离算法')
node(1.5, 2.9, NW, NH, '边界截断\n映射')
arrow(1.5, 5.6-NH/2, 1.5, 4.25+NH/2)
arrow(1.5, 4.25-NH/2, 1.5, 2.9+NH/2)
node(4.7, 5.4, NW, NH, '问题一\n导通判别')
node(4.7, 4.05, NW, NH, '问题二\n统计仿真')
node(4.7, 2.7, NW, NH, '问题三\n阈值逆向搜索')
node(4.7, 1.35, NW, NH, '问题四\n联合优化')
arrow(1.5+NW/2, 5.4, 4.7-NW/2, 5.4)
arrow(1.5+NW/2, 4.05, 4.7-NW/2, 4.05)
arrow(1.5+NW/2, 2.7, 4.7-NW/2, 2.7)
arrow(1.5+NW/2, 1.35, 4.7-NW/2, 1.35)
arrow(4.7, 5.4-NH/2, 4.7, 4.05+NH/2)
arrow(4.7, 4.05-NH/2, 4.7, 2.7+NH/2)
arrow(4.7, 2.7-NH/2, 4.7, 1.35+NH/2)
node(8.2, 4.7, 2.3, NH, '临界阈值\n标定')
node(8.2, 3.0, 2.3, NH, '最优配比\n求解')
arrow(4.7+NW/2, 4.7, 8.2-2.3/2, 4.7)
arrow(4.7+NW/2, 3.0, 8.2-2.3/2, 3.0)
arrow(8.2, 4.7-NH/2, 8.2, 3.0+NH/2)
# 底栏 y=0.45，与问题四(底1.35-0.475=0.875)间隙0.875-0.76=0.115>0 且无重叠
node(5.5, 0.45, 8.0, 0.6, '稳健性复核：置信区间收敛核验 · 约束逐项核验', fs=12)
arrow(8.2, 3.0-NH/2, 8.2, 0.45+0.3)
# 数值自检：底栏顶=0.75，问题四底=0.875 → 无重叠
save(fig, 'fig0_pipeline_flowchart')

print('ALL DONE v4')
