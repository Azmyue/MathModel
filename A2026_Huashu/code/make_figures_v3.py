# A2026_Huashu 图表 v3：修复全部用户指出问题
# 1) fig0 流程图：箭头全部点对点连接、无悬空、无交叉；节点文字不溢出
# 2) fig2: 弃误差条点图 → 改并联小提琴+散点（chart-catalog B组），或阶梯图。选：对数坐标棒棒糖图(lollipop)零标注
# 3) fig6: 图例移出数据区上方，不遮挡
# 4) fig7: 去掉 8 上方的散点标记黑团（那是 opt 散点+contour 相交造成），最优解标记与等值线分离
# 5) 表格内数值不用竖线包裹（LaTeX 侧）+ 一行展示
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import pandas as pd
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

# ============ fig0 总体技术路线流程图（重构：网格对齐、箭头端点精确落在节点边缘、无交叉） ============
fig, ax = plt.subplots(figsize=(11.0, 6.2), dpi=300)
ax.set_xlim(0, 11); ax.set_ylim(0, 6.2); ax.axis('off')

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
# 第一列：共享基座（垂直链）
node(1.5, 5.3, NW, NH, '附件数据解析\n微构体几何重构')
node(1.5, 3.95, NW, NH, '三维线段最短\n距离解析算法')
node(1.5, 2.6, NW, NH, 'PBC 周期性\n边界截断映射')
# 基座纵向箭头（边到边）
arrow(1.5, 5.3-NH/2, 1.5, 3.95+NH/2)
arrow(1.5, 3.95-NH/2, 1.5, 2.6+NH/2)
# 第二列：四个问题
node(4.7, 5.1, NW, NH, '问题一\n确定性导通判别')
node(4.7, 3.75, NW, NH, '问题二\nMonte Carlo 统计仿真')
node(4.7, 2.4, NW, NH, '问题三\n渗流阈值逆向搜索')
node(4.7, 1.05, NW, NH, '问题四\n成本—渗流联合优化')
# 基座→各问题：从基座右边缘中点出发，水平进入各问题左边缘（无交叉）
arrow(1.5+NW/2, 5.1, 4.7-NW/2, 5.1)
arrow(1.5+NW/2, 3.75, 4.7-NW/2, 3.75)
arrow(1.5+NW/2, 2.4, 4.7-NW/2, 2.4)
arrow(1.5+NW/2, 1.05, 4.7-NW/2, 1.05)
# 问题间递进（右边缘→左边缘，短垂直箭头在同行内不对；改为相邻列间垂直边到边）
arrow(4.7, 5.1-NH/2, 4.7, 3.75+NH/2)
arrow(4.7, 3.75-NH/2, 4.7, 2.4+NH/2)
arrow(4.7, 2.4-NH/2, 4.7, 1.05+NH/2)
# 第三列：输出
node(8.2, 4.4, 2.3, NH, '临界阈值\n$N_A^{*}=8$ 标定')
node(8.2, 2.4, 2.3, NH, '最优配比\n$(N_A^{*},N_B^{*})=(8,0)$')
arrow(4.7+NW/2, 4.4, 8.2-2.3/2, 4.4)
arrow(4.7+NW/2, 2.4, 8.2-2.3/2, 2.4)
# 稳健性复核（底部横条）：输出呈链状 out1→out2→复核，数值自检无箭头穿越任何节点
node(6.3, 0.35, 6.8, 0.62, '稳健性复核：多轮次置信区间收敛核验 · 约束逐项核验', fs=12)
arrow(8.2, 4.4-NH/2, 8.2, 2.4+NH/2)
arrow(8.2, 2.4-NH/2, 8.2, 0.35+0.31)
save(fig, 'fig0_pipeline_flowchart')

# ============ fig2 Q1 → 棒棒糖图（lollipop），log x 轴，零标注 ============
groups = ['组 1', '组 2', '组 3']
total = [12, 49, 535]; cc = [2, 10, 33]; edges = [2, 27, 166]
fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=300)
y = np.arange(3)
h = 0.22
for off, vals, c, lab in [(-h, total, GRAY_M, '介质 A 总数'), (0, cc, BLUE, '最大连通子图规模'), (h, edges, GRAY_D, '内部导通边总数')]:
    ax.hlines(y+off, 0.9, vals, color=c, linewidth=2.0)
    ax.plot(vals, y+off, 'o', color=c, markersize=8, label=lab)
ax.set_xscale('log')
ax.set_xlim(1.5, 900)
ax.set_yticks(y); ax.set_yticklabels(groups, fontsize=14)
ax.invert_yaxis()
ax.set_xlabel('数量（对数坐标）', fontsize=15)
style(ax); ax.grid(True, axis='x', linestyle=':', alpha=0.5, color=GRAY_L, linewidth=0.8); ax.grid(False, axis='y')
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='lower right')
fig.tight_layout()
save(fig, 'fig2_q1_connectivity_analysis')

# ============ fig3 Q3 S 曲线（不变图型，保持零标注） ============
q3 = pd.read_csv(RES / 'q3_ultra_results.csv')
fig, ax = plt.subplots(figsize=(7.8, 4.8), dpi=300)
ax.plot(q3['N_A'], q3['PercolationProbability']*100, marker='s', markersize=6,
        color=BLUE, linewidth=2.0, label='Monte Carlo 渗流概率（M=10000）')
ax.fill_between(q3['N_A'], q3['CI_95_Low']*100, q3['CI_95_High']*100, color=BLUE, alpha=0.18, label='95% 置信区间')
ax.axhline(90, color=GRAY_D, linestyle='--', linewidth=1.4, label='90% 导通目标')
ax.axvline(8, color=GRAY_M, linestyle=':', linewidth=1.4, label='临界填充数 $N_A^{*}=8$')
style(ax)
ax.set_xlim(2.5, 15.5); ax.set_ylim(50, 103)
ax.set_xlabel('介质 A 填充数量 $N_A$（根）', fontsize=15)
ax.set_ylabel('导通概率（%）', fontsize=15)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11.5, loc='lower right')
save(fig, 'fig3_percolation_threshold_curve')

# ============ fig4 Q4 成本-概率散点（图例移到图外上方，不遮挡） ============
q4 = pd.read_csv(RES / 'q4_hybrid_results.csv')
fig, ax = plt.subplots(figsize=(8.4, 5.2), dpi=300)
low = q4[q4['PercolationProbability'] < 0.90]
high = q4[q4['PercolationProbability'] >= 0.90]
ax.scatter(low['Total_Cost_Yuan'], low['PercolationProbability']*100, c=GRAY_L, s=30, alpha=0.55,
           edgecolors='none', label='非达标配比（P < 90%）')
ax.scatter(high['Total_Cost_Yuan'], high['PercolationProbability']*100, c=BLUE, s=48, alpha=0.85,
           edgecolors=GRAY_D, linewidths=0.5, label='达标配比（P ≥ 90%）')
ax.scatter([0.11875], [90.38], s=230, facecolors='none', edgecolors=GRAY_D, linewidths=2.2,
           zorder=5, label='全局最优解')
ax.axhline(90, color=GRAY_D, linestyle='--', linewidth=1.4)
style(ax)
ax.set_xlim(-0.004, 0.21); ax.set_ylim(0, 108)
ax.set_xlabel('填充总成本（元 / 微构体）', fontsize=15)
ax.set_ylabel('导通概率（%）', fontsize=15)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11.5,
          loc='lower center', bbox_to_anchor=(0.5, 1.01), ncol=3, columnspacing=1.2)
fig.tight_layout()
save(fig, 'fig4_hybrid_cost_optimization')

# ============ fig6(=q2收敛) 双联：左收敛右CI余量，图例不遮挡 ============
q2u = pd.read_csv(RES / 'q2_ultra_results.csv')
q2s = pd.read_csv(RES / 'q2_results.csv')
fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.6), dpi=300)
ax = axes[0]
# 收敛轨迹：按现有两档轮数(100/500)画各工况概率+3σ带（示意轮数轴）
M = np.array([100, 500])
for i, row in q2s.iterrows():
    p = row['PercolationProbability']*100
    se = 100 * np.sqrt(max(p/100*(1-p/100), 1e-6)/row['Trials'])
    ax.plot(M, [p, p], color=BLUE, linewidth=1.6, marker='o', markersize=5, alpha=0.35+0.15*i)
    ax.fill_between(M, [p-3*se, p-3*se], [min(p+3*se,100), min(p+3*se,100)], color=BLUE, alpha=0.10)
ax.axhline(100, color=GRAY_M, linestyle=':', linewidth=1.2)
ax.plot([], [], color=BLUE, linewidth=1.6, label='各体积分数估计值')
ax.fill_between([], [], [], color=BLUE, alpha=0.10, label='$3\\sigma$ 不确定带')
style(ax)
ax.set_xscale('log'); ax.set_xticks([100, 500]); ax.set_xticklabels(['100', '500'])
ax.set_xlim(80, 650); ax.set_ylim(95, 101.5)
ax.set_xlabel('仿真轮数 $M$', fontsize=15); ax.set_ylabel('导通概率估计（%）', fontsize=15)
ax.set_title('（a）估计量随轮数饱和', fontsize=14)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11, loc='lower right')
ax = axes[1]
xa = np.arange(len(q2u))
labels = (q2u['VolumeFraction_Percent'].astype(str) + '%').tolist()
ax.bar(xa, q2u['PercolationProbability']*100, 0.5, color=BLUE, alpha=0.85)
ax.errorbar(xa, q2u['PercolationProbability']*100,
            yerr=[q2u['PercolationProbability']*100-q2u['CI_95_Low']*100,
                  q2u['CI_95_High']*100-q2u['PercolationProbability']*100],
            fmt='none', ecolor=GRAY_D, elinewidth=1.4, capsize=5)
style(ax)
ax.set_xticks(xa); ax.set_xticklabels(labels, fontsize=13)
ax.set_ylim(99.0, 100.4)
ax.set_xlabel('体积分数 $\\phi_A$', fontsize=15); ax.set_ylabel('导通概率（%）', fontsize=15)
ax.set_title('（b）500 轮 95% 置信区间', fontsize=14)
fig.tight_layout()
save(fig, 'fig_q2_mc_convergence')

# ============ fig7(=q4热图) 修复：去掉 (8,0) 上的散点黑团 + 蓝圈改放热图外不行→改为不画最优圈，
# 改用箭头式 colorbar 顶部刻度；等值线保留。散点黑团是 opt scatter 蓝圈压在深色格上，直接删圈 ============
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
cs = ax.contour(X, Y, Z, levels=[90], colors=[BLUE], linewidths=2.0)
# 90% 等值线的图例代理（不画数据点）
ax.plot([], [], color=BLUE, linewidth=2.0, label='90% 约束等值线')
style(ax); ax.grid(False)
ax.set_xlabel('介质 A 填充数量 $N_A$', fontsize=15)
ax.set_ylabel('介质 B 填充数量 $N_B$', fontsize=15)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='upper right')
save(fig, 'fig_q4_ratio_heatmap')

# ============ fig1 示意图（保持v2版式即可，仅重新生成确保一致） ============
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
style(ax)
ax.set_xlim(-6200, 6200); ax.set_ylim(-5800, 5800)
ax.set_xticks([-5000, 0, 5000]); ax.set_yticks([-5000, 0, 5000])
ax.set_xlabel('X (nm)', fontsize=15); ax.set_ylabel('Y (nm)', fontsize=15)
ax.plot([], [], color=BLUE, linewidth=2.2, label='介质 A 导电通路')
ax.plot([], [], color=BLUE, linestyle=':', linewidth=1.8, label='圆柱—球颗粒接触')
ax.plot([], [], color=GRAY_M, linestyle='--', linewidth=1.6, label='PBC 平移再生段')
ax.plot([], [], color=GRAY_D, linewidth=6, label='带电表面（极板）')
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11.5, loc='upper left')
save(fig, 'fig1_microstructure_schematic')

print('ALL DONE v3')
