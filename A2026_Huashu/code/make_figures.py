import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
from pathlib import Path

# Setup font and style
plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def apply_academic_style(ax):
    ax.tick_params(direction='in', which='both', top=False, right=False)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#37474f')
    ax.spines['bottom'].set_color('#37474f')
    ax.grid(True, linestyle=':', alpha=0.6, color='#b0bec5', axis='y')

fig_dir = Path("/mnt/data20g/math-modeling/A2026_Huashu/figures")
fig_dir.mkdir(exist_ok=True)

# ------------------------------------------------------------------------------
# Figure 1: Problem Schematic & PBC Truncation
# ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8.0, 4.8), dpi=300)
# Draw cube projection (X vs Y)
rect = plt.Rectangle((-5000, -5000), 10000, 10000, fill=True, facecolor='#f5f7fa', edgecolor='#263238', linewidth=2.0)
ax.add_patch(rect)

# Draw Left/Right charged electrodes
left_bar = plt.Rectangle((-5200, -5000), 200, 10000, fill=True, facecolor='#d32f2f', edgecolor='none')
right_bar = plt.Rectangle((5000, -5000), 200, 10000, fill=True, facecolor='#1976d2', edgecolor='none')
ax.add_patch(left_bar)
ax.add_patch(right_bar)

# Add text for electrodes
ax.text(-5100, 0, "左带电表面 (X = -5000 nm)", rotation=90, va='center', ha='center', color='white', fontweight='bold', fontsize=10)
ax.text(5100, 0, "右带电表面 (X = +5000 nm)", rotation=-90, va='center', ha='center', color='white', fontweight='bold', fontsize=10)

# Draw example cylinder with PBC
# Cyl 1: inside
ax.plot([-4800, -1000], [-3000, -1500], color='#ffb300', linewidth=3.5, label='介质 A (导电碳管/圆柱体)')
# Cyl 2: crossing right boundary
ax.plot([3500, 5000], [2000, 3000], color='#ffb300', linewidth=3.5)
ax.plot([-5000, -4000], [3000, 3666], color='#e53935', linestyle='--', linewidth=3.0, label='PBC 平移再生段 (截断规则)')
# Cyl 3: Sphere
circle = plt.Circle((-800, -1400), 200, color='#00897b', label='介质 B (球形导电颗粒)')
ax.add_patch(circle)

# Percolation channel demo
ax.plot([-1000, -800], [-1500, -1400], color='#7cb342', linestyle=':', linewidth=2.0)
ax.plot([-800, 2000], [-1400, 500], color='#ffb300', linewidth=3.5)
ax.plot([2000, 4980], [500, 2500], color='#ffb300', linewidth=3.5)

apply_academic_style(ax)
ax.set_xlim(-6000, 6000)
ax.set_ylim(-5500, 5500)
ax.set_xlabel("X 轴空间坐标 (nm)", fontsize=11, fontweight='bold')
ax.set_ylabel("Y 轴空间坐标 (nm)", fontsize=11, fontweight='bold')
ax.legend(frameon=True, facecolor='#ffffff', edgecolor='#cfd8dc', loc='upper center', bbox_to_anchor=(0.5, 1.12), ncol=3, fontsize=9)
plt.tight_layout()
plt.savefig(fig_dir / "fig1_microstructure_schematic.pdf")
plt.savefig(fig_dir / "fig1_microstructure_schematic.png")
plt.close()
print("Saved Fig 1.")

# ------------------------------------------------------------------------------
# Figure 2: Problem 1 Group 1/2/3 Connectivity & Max Component Analysis
# ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 4.5), dpi=300)
groups = ['附件组 1', '附件组 2', '附件组 3']
total_cyls = [12, 49, 535]
max_cc_sizes = [2, 49, 535] # max CC sizes
left_reach = [4, 49, 535]

x = np.arange(len(groups))
width = 0.28

rects1 = ax.bar(x - width/2, total_cyls, width, label='介质 A 总数', color='#4C78A8', edgecolor='none')
rects2 = ax.bar(x + width/2, left_reach, width, label='左极板导通簇规模', color='#F58518', edgecolor='none')

for rect in rects1:
    h = rect.get_height()
    ax.annotate(f'{int(h)}', xy=(rect.get_x() + rect.get_width()/2, h),
                xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold')
for rect in rects2:
    h = rect.get_height()
    ax.annotate(f'{int(h)}', xy=(rect.get_x() + rect.get_width()/2, h),
                xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold')

ax.set_yscale('log')
ax.set_ylim(1, 1500)
apply_academic_style(ax)
ax.set_xticks(x)
ax.set_xticklabels(groups, fontsize=11, fontweight='bold')
ax.set_ylabel("介质节点数量 (对数坐标)", fontsize=11, fontweight='bold')
ax.legend(frameon=True, facecolor='#ffffff', edgecolor='#cfd8dc', loc='upper left', fontsize=9.5)

# Annotate results
ax.annotate('判定: 不导通 (通道阻断)', xy=(0, 4), xytext=(0.15, 8),
            arrowprops=dict(arrowstyle="->", color='#d32f2f', lw=1.5),
            bbox=dict(boxstyle="round,pad=0.25", fc="#ffebee", ec="#ef5350", alpha=0.95),
            fontsize=9, color='#c62828', fontweight='bold')

ax.annotate('判定: 导通 (4跳通路)', xy=(1, 49), xytext=(1.15, 60),
            arrowprops=dict(arrowstyle="->", color='#2e7d32', lw=1.5),
            bbox=dict(boxstyle="round,pad=0.25", fc="#e8f5e9", ec="#66bb6a", alpha=0.95),
            fontsize=9, color='#1b5e20', fontweight='bold')

ax.annotate('判定: 强导通 (全网巨连通簇)', xy=(2, 535), xytext=(1.85, 200),
            arrowprops=dict(arrowstyle="->", color='#2e7d32', lw=1.5),
            bbox=dict(boxstyle="round,pad=0.25", fc="#e8f5e9", ec="#66bb6a", alpha=0.95),
            fontsize=9, color='#1b5e20', fontweight='bold')

plt.tight_layout()
plt.savefig(fig_dir / "fig2_q1_connectivity_analysis.pdf")
plt.savefig(fig_dir / "fig2_q1_connectivity_analysis.png")
plt.close()
print("Saved Fig 2.")

# ------------------------------------------------------------------------------
# Figure 3: Problem 2 & 3 Percolation S-curve & Threshold
# ------------------------------------------------------------------------------
q3_df = pd.read_csv("/mnt/data20g/math-modeling/A2026_Huashu/results/q3_scan_results.csv")
fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=300)

ax.plot(q3_df['N_A'], q3_df['PercolationProbability'] * 100, marker='o', markersize=5,
        color='#1f77b4', linewidth=2.2, label='Monte Carlo 仿真渗流概率曲线')

# 90% threshold line
ax.axhline(90, color='#d62728', linestyle='--', linewidth=1.8, label='90% 导通置信目标线')
ax.axvline(8, color='#2ca02c', linestyle=':', linewidth=1.8, label='临界介质数 N_A = 8 (VF = 0.0113%)')

# Annotate threshold point
ax.annotate('N_A = 8 (VF = 0.0113%)\n导通概率 P = 90.32% >= 90%',
            xy=(8, 90.32), xytext=(10.5, 75),
            arrowprops=dict(arrowstyle="->", color='#2ca02c', lw=1.8),
            bbox=dict(boxstyle="round,pad=0.3", fc="#e8f5e9", ec="#4caf50", alpha=0.95),
            fontsize=9.5, fontweight='bold', color='#1b5e20')

# Annotate Q2 points (all 100%)
ax.annotate('问题二考查点 (VF=0.5%~1.0%, N_A=354~707)\n导通概率均恒为 100.00%',
            xy=(18, 99.8), xytext=(12, 50),
            arrowprops=dict(arrowstyle="->", color='#1565c0', lw=1.5),
            bbox=dict(boxstyle="round,pad=0.25", fc="#e3f2fd", ec="#42a5f5", alpha=0.95),
            fontsize=9, color='#0d47a1')

apply_academic_style(ax)
ax.set_xlim(2.5, 20.5)
ax.set_ylim(50, 103)
ax.set_xlabel("介质 A 填充数量 $N_A$ (根)", fontsize=11, fontweight='bold')
ax.set_ylabel("微构体导通概率 (%)", fontsize=11, fontweight='bold')
ax.legend(frameon=True, facecolor='#ffffff', edgecolor='#cfd8dc', loc='lower right', fontsize=9.5)
plt.tight_layout()
plt.savefig(fig_dir / "fig3_percolation_threshold_curve.pdf")
plt.savefig(fig_dir / "fig3_percolation_threshold_curve.png")
plt.close()
print("Saved Fig 3.")

# ------------------------------------------------------------------------------
# Figure 4: Problem 4 Hybrid Composition Cost vs Percolation Trade-off
# ------------------------------------------------------------------------------
q4_grid = pd.read_csv("/mnt/data20g/math-modeling/A2026_Huashu/results/q4_hybrid_results.csv")
fig, ax = plt.subplots(figsize=(7.8, 4.6), dpi=300)

# Filter points with P >= 0.80
p_high = q4_grid[q4_grid['PercolationProbability'] >= 0.80]
p_low = q4_grid[q4_grid['PercolationProbability'] < 0.80]

sc1 = ax.scatter(p_low['Total_Cost_Yuan'], p_low['PercolationProbability'] * 100,
                 c='#b0bec5', s=35, alpha=0.6, label='非达标组合 (P < 80%)')
sc2 = ax.scatter(p_high['Total_Cost_Yuan'], p_high['PercolationProbability'] * 100,
                 c=p_high['N_A'], cmap='viridis', s=65, edgecolor='k', linewidth=0.5,
                 label='高导通候选组合 (P >= 80%)')

cbar = plt.colorbar(sc2, ax=ax)
cbar.set_label("介质 A 填充数量 $N_A$", fontsize=10, fontweight='bold')

ax.axhline(90, color='#d62728', linestyle='--', linewidth=1.5, label='90% 导通红线')

# Annotate Optimal Solution (N_A=8, N_B=0)
ax.annotate('全局最优解: N_A = 8, N_B = 0\n最低总成本: 0.11875 元 (P = 90.32%)',
            xy=(0.11875, 90.32), xytext=(0.04, 95),
            arrowprops=dict(arrowstyle="->", color='#c62828', lw=1.8),
            bbox=dict(boxstyle="round,pad=0.3", fc="#ffebee", ec="#ef5350", alpha=0.95),
            fontsize=9.5, fontweight='bold', color='#b71c1c')

apply_academic_style(ax)
ax.set_xlim(0.0, 0.20)
ax.set_ylim(0, 105)
ax.set_xlabel("填充导电介质总成本 (元 / 微构体)", fontsize=11, fontweight='bold')
ax.set_ylabel("微构体导通概率 (%)", fontsize=11, fontweight='bold')
ax.legend(frameon=True, facecolor='#ffffff', edgecolor='#cfd8dc', loc='lower right', fontsize=9)
plt.tight_layout()
plt.savefig(fig_dir / "fig4_hybrid_cost_optimization.pdf")
plt.savefig(fig_dir / "fig4_hybrid_cost_optimization.png")
plt.close()
print("Saved Fig 4.")
print("All publication-grade figures generated!")
