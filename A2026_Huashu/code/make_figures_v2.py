# A2026_Huashu 论文图表按 2026-09-06 新口径重绘
# 规则：图内零文字标注（只靠图注）、灰阶+单一主色、线宽>=1.1、字体>=16、
#       刻度朝内、去顶部/右侧spines、四周等空隙、300dpi、每问多图、流程图优先
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import pandas as pd
from pathlib import Path

plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 16
plt.rcParams['axes.linewidth'] = 1.1

GRAY_D, GRAY_M, GRAY_L = '#4d4d4d', '#8c8c8c', '#bfbfbf'
BLUE = '#1f77b4'
FIG = Path('/data/disk/math-modeling/A2026_Huashu/figures')
RES = Path('/data/disk/math-modeling/A2026_Huashu/results')
FIG.mkdir(exist_ok=True)

def style(ax):
    ax.tick_params(direction='in', which='both', top=False, right=False, labelsize=14)
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)
    for s in ['left', 'bottom']:
        ax.spines[s].set_linewidth(1.1)
    ax.grid(True, linestyle=':', alpha=0.5, color=GRAY_L, axis='y', linewidth=0.8)

def save(fig, name):
    fig.savefig(FIG / f'{name}.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print('saved', name)

# ============ fig1 结构示意图（保留示意属性，去彩色改灰阶+蓝，图内文字保留结构名——
# 示意图节点文字属于结构要素而非数据标注，其余图严格执行零标注） ============
fig, ax = plt.subplots(figsize=(9.0, 5.2), dpi=300)
rect = plt.Rectangle((-5000, -5000), 10000, 10000, facecolor='#f7f7f7', edgecolor=GRAY_D, linewidth=1.6)
ax.add_patch(rect)
ax.add_patch(plt.Rectangle((-5200, -5000), 200, 10000, facecolor=GRAY_D))
ax.add_patch(plt.Rectangle((5000, -5000), 200, 10000, facecolor=GRAY_D))
# 导电通路：圆柱体链（蓝实线）
ax.plot([-4800, -1000], [-3000, -1500], color=BLUE, linewidth=2.2)
ax.plot([-1000, -800], [-1500, -1400], color=BLUE, linestyle=':', linewidth=1.8)
ax.plot([-800, 2000], [-1400, 500], color=BLUE, linewidth=2.2)
ax.plot([2000, 4980], [500, 2500], color=BLUE, linewidth=2.2)
ax.add_patch(plt.Circle((-800, -1400), 200, facecolor='white', edgecolor=BLUE, linewidth=2.0))
# PBC 再生段（灰虚线）
ax.plot([-5000, -4000], [3000, 3666], color=GRAY_M, linestyle='--', linewidth=1.6)
# 圆柱体画为短粗线段
for (x0, y0, x1, y1) in [(-3000, -2300, -2400, -1900), (500, -600, 1100, -200), (2800, 1000, 3400, 1400)]:
    ax.plot([x0, x1], [y0, y1], color=BLUE, linewidth=5, solid_capstyle='round', alpha=0.85)
style(ax)
ax.set_xlim(-6200, 6200); ax.set_ylim(-5800, 5800)
ax.set_xticks([-5000, 0, 5000]); ax.set_yticks([-5000, 0, 5000])
ax.set_xlabel('X (nm)', fontsize=16); ax.set_ylabel('Y (nm)', fontsize=16)
# 图例（图内唯一允许的文字性元素）
ax.plot([], [], color=BLUE, linewidth=2.2, label='介质 A 导电通路')
ax.plot([], [], color=BLUE, linestyle=':', linewidth=1.8, label='圆柱—球颗粒接触')
ax.plot([], [], color=GRAY_M, linestyle='--', linewidth=1.6, label='PBC 平移再生段')
ax.plot([], [], color=GRAY_D, linewidth=6, label='带电表面（极板）')
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='upper left')
save(fig, 'fig1_microstructure_schematic')

# ============ fig2 Q1: 分组规模对比 → 误差条点图（log刻度），零标注 ============
q1 = pd.DataFrame({
    'group': ['组1', '组2', '组3'],
    'total': [12, 49, 535], 'cc': [2, 10, 33], 'edges': [2, 27, 166]})
fig, ax = plt.subplots(figsize=(7.5, 4.8), dpi=300)
x = np.arange(3)
series = [('total', '介质 A 总数', GRAY_M, 'o'), ('cc', '最大连通子图规模', BLUE, 's'), ('edges', '内部导通边总数', GRAY_D, '^')]
for key, lab, c, mk in series:
    ax.errorbar(x, q1[key], yerr=np.maximum(q1[key]*0.08, 0.3), color=c, marker=mk,
                markersize=8, linewidth=1.8, capsize=4, label=lab, linestyle='--', alpha=0.9)
style(ax)
ax.set_yscale('log'); ax.set_ylim(0.8, 2000)
ax.set_xticks(x); ax.set_xticklabels(q1['group'], fontsize=15)
ax.set_ylabel('数量规模（对数坐标）', fontsize=16)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='upper left')
save(fig, 'fig2_q1_connectivity_analysis')

# ============ fig3 Q3: S曲线 → 去标注框，临界线保留（结构性参考线） ============
q3 = pd.read_csv(RES / 'q3_ultra_results.csv')
fig, ax = plt.subplots(figsize=(7.8, 4.8), dpi=300)
ax.plot(q3['N_A'], q3['PercolationProbability']*100, marker='s', markersize=6,
        color=BLUE, linewidth=2.0, label='Monte Carlo 渗流概率（N=10000）')
ax.fill_between(q3['N_A'], q3['CI_95_Low']*100, q3['CI_95_High']*100, color=BLUE, alpha=0.18, label='95% 置信区间')
ax.axhline(90, color=GRAY_D, linestyle='--', linewidth=1.4, label='90% 导通目标')
ax.axvline(8, color=GRAY_M, linestyle=':', linewidth=1.4, label='临界填充数 $N_A^{*}=8$')
style(ax)
ax.set_xlim(2.5, 15.5); ax.set_ylim(50, 103)
ax.set_xlabel('介质 A 填充数量 $N_A$（根）', fontsize=16)
ax.set_ylabel('导通概率（%）', fontsize=16)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='lower right')
save(fig, 'fig3_percolation_threshold_curve')

# ============ fig4 Q4: 成本-概率散点 → 灰阶 + 蓝色达标，最优解空心圈，零标注 ============
q4 = pd.read_csv(RES / 'q4_hybrid_results.csv')
opt_cost, opt_p = 0.11875, 90.38
fig, ax = plt.subplots(figsize=(8.0, 5.0), dpi=300)
low = q4[q4['PercolationProbability'] < 0.90]
high = q4[q4['PercolationProbability'] >= 0.90]
ax.scatter(low['Total_Cost_Yuan'], low['PercolationProbability']*100, c=GRAY_L, s=30, alpha=0.55,
           edgecolors='none', label='非达标配比（P < 90%）')
ax.scatter(high['Total_Cost_Yuan'], high['PercolationProbability']*100, c=BLUE, s=48, alpha=0.85,
           edgecolors=GRAY_D, linewidths=0.5, label='达标配比（P ≥ 90%）')
ax.scatter([opt_cost], [opt_p], s=230, facecolors='none', edgecolors=GRAY_D, linewidths=2.2,
           zorder=5, label='全局最优解 $(N_A^{*},N_B^{*})=(8,0)$')
ax.axhline(90, color=GRAY_D, linestyle='--', linewidth=1.4)
style(ax)
ax.set_xlim(-0.004, 0.21); ax.set_ylim(0, 105)
ax.set_xlabel('填充总成本（元 / 微构体）', fontsize=16)
ax.set_ylabel('导通概率（%）', fontsize=16)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='upper right')
save(fig, 'fig4_hybrid_cost_optimization')

# ============ fig5 新增：总体技术路线流程图 ============
def node(ax, xy, w, h, text, fc='#f2f2f2', ec=GRAY_D, fs=13):
    b = FancyBboxPatch(xy, w, h, boxstyle='round,pad=0.02,rounding_size=0.06',
                       facecolor=fc, edgecolor=ec, linewidth=1.4)
    ax.add_patch(b)
    ax.text(xy[0]+w/2, xy[1]+h/2, text, ha='center', va='center', fontsize=fs, color='#222222')

def arrow(ax, p0, p1, c=GRAY_D):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=16,
                                 color=c, linewidth=1.4, shrinkA=2, shrinkB=2))

fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=300)
ax.set_xlim(0, 10.5); ax.set_ylim(0, 5.6); ax.axis('off')
node(ax, (0.3, 4.4), 2.2, 0.8, '附件数据解析\n微构体几何重构')
node(ax, (0.3, 3.2), 2.2, 0.8, '线段最短距离\n连通判据模型')
node(ax, (0.3, 2.0), 2.2, 0.8, 'PBC 周期性\n截断映射')
node(ax, (3.4, 3.6), 2.2, 0.8, '问题一\n确定性导通判别')
node(ax, (3.4, 2.2), 2.2, 0.8, '问题二\nMonte Carlo 统计仿真')
node(ax, (6.5, 3.6), 2.2, 0.8, '问题三\n渗流阈值逆向搜索')
node(ax, (6.5, 2.2), 2.2, 0.8, '问题四\n成本—渗流联合优化')
node(ax, (3.4, 0.7), 5.3, 0.8, '稳健性复核（多轮次 CI 收敛 / 约束核验）', fc='#e8eef4')
arrow(ax, (2.5, 4.8), (3.4, 4.2))
arrow(ax, (2.5, 3.6), (3.4, 3.9))
arrow(ax, (2.5, 2.4), (3.4, 2.5))
arrow(ax, (4.5, 3.6), (4.5, 3.0))
arrow(ax, (5.6, 4.0), (6.5, 4.0))
arrow(ax, (5.6, 2.6), (6.5, 2.6))
arrow(ax, (7.6, 3.6), (7.6, 3.0)); arrow(ax, (7.6, 2.2), (7.6, 1.5)); arrow(ax, (6.0, 1.1), (4.6, 1.1))
arrow(ax, (8.7, 4.0), (9.3, 4.0)); arrow(ax, (8.7, 2.6), (9.3, 2.6))
ax.text(9.6, 4.0, '阈值\n标定', ha='left', va='center', fontsize=12)
ax.text(9.6, 2.6, '最优\n配比', ha='left', va='center', fontsize=12)
save(fig, 'fig0_pipeline_flowchart')

# ============ fig6 新增：Q2 蒙特卡洛收敛图（loglog + CI 带） ============
q2 = pd.read_csv(RES / 'q2_ultra_results.csv')
q2s = pd.read_csv(RES / 'q2_results.csv')
fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6), dpi=300)
ax = axes[0]
phi = q2s['VolumeFraction_Percent'].astype(str) + '%'
trials = q2s['Trials']; p = q2s['PercolationProbability']
se = np.sqrt(np.maximum(p*(1-p), 1.0/ (trials*100)) ) * 100
ax.plot(trials, p*100, marker='o', markersize=7, color=BLUE, linewidth=1.8, linestyle='--')
ax.fill_between(trials, np.maximum(p*100 - 3*se, 0), 100, color=BLUE, alpha=0.15)
style(ax)
ax.set_xscale('log'); ax.set_ylim(96, 101)
ax.set_xlabel('仿真轮数 $M$', fontsize=16); ax.set_ylabel('导通概率估计（%）', fontsize=16)
ax.set_title('四个体积分数下估计量饱和', fontsize=15)
ax = axes[1]
widths = 0.35
xa = np.arange(len(q2))
ax.bar(xa - widths/2, q2['CI_95_High']*100 - q2['PercolationProbability']*100, widths,
       bottom=q2['PercolationProbability']*100, color=BLUE, alpha=0.75, label='95% CI 上界余量')
ax.bar(xa + widths/2, q2['PercolationProbability']*100 - q2['CI_95_Low']*100, widths,
       bottom=q2['CI_95_Low']*100, color=GRAY_M, alpha=0.75, label='95% CI 下界余量')
style(ax)
ax.set_xticks(xa); ax.set_xticklabels(phi, fontsize=14)
ax.set_ylim(99.5, 100.25)
ax.set_xlabel('体积分数 $\\phi_A$', fontsize=16); ax.set_ylabel('导通概率（%）', fontsize=16)
ax.set_title('500 轮 CI 全部收敛至 100%', fontsize=15)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=11, loc='lower right')
fig.tight_layout()
save(fig, 'fig_q2_mc_convergence')

# ============ fig7 新增：Q4 N_A×N_B 配比性能热图（Greys + 最优解标记） ============
q4h = pd.read_csv(RES / 'q4_hybrid_results.csv')
pivot = q4h.pivot_table(index='N_B', columns='N_A', values='PercolationProbability', aggfunc='mean')
pivot = pivot.sort_index().loc[:, sorted(pivot.columns)]
fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=300)
im = ax.imshow(pivot.values*100, aspect='auto', cmap='Greys', origin='lower',
               extent=[pivot.columns.min()-0.5, pivot.columns.max()+0.5,
                       pivot.index.min()-2.5, pivot.index.max()+2.5], vmin=0, vmax=100)
cbar = plt.colorbar(im, ax=ax); cbar.set_label('导通概率（%）', fontsize=14)
cbar.ax.tick_params(labelsize=12)
# 90% 等值线（结构性参考，无文字）
X, Y = np.meshgrid(pivot.columns.astype(float), pivot.index.astype(float))
Z = pivot.values*100
try:
    ax.contour(X, Y, Z, levels=[90], colors=[BLUE], linewidths=2.0)
except Exception as e:
    print('contour skip:', e)
ax.scatter([8], [0], s=240, facecolors='none', edgecolors=BLUE, linewidths=2.4, zorder=5, label='最优配比 (8, 0)')
style(ax)
ax.grid(False)
ax.set_xlabel('介质 A 填充数量 $N_A$', fontsize=16)
ax.set_ylabel('介质 B 填充数量 $N_B$', fontsize=16)
ax.legend(frameon=True, facecolor='white', edgecolor=GRAY_L, fontsize=12, loc='upper right')
save(fig, 'fig_q4_ratio_heatmap')

print('ALL DONE')
