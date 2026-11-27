import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import pandas as pd
import json
from pathlib import Path
import matplotlib.patches as mpatches

# Add WenQuanYi Zen Hei font
font_path = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
if Path(font_path).exists():
    fm.fontManager.addfont(font_path)
    font_prop = fm.FontProperties(fname=font_path)
    plt.rcParams['font.sans-serif'] = [font_prop.get_name(), 'DejaVu Sans']
else:
    plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10.5

out_dir = Path("/mnt/data20g/math-modeling/C2026_Huashu/figures")
out_dir.mkdir(parents=True, exist_ok=True)
results_dir = Path("/mnt/data20g/math-modeling/C2026_Huashu/results")

def apply_academic_style(ax, remove_spines=True, grid_axis='y'):
    """Apply high-end academic plot styling:
    - Inward ticks
    - Remove top and right spines
    - Subtle horizontal dashed grid lines only
    """
    ax.tick_params(direction='in', top=False, right=False, width=1.0, length=4)
    if remove_spines:
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_linewidth(1.0)
        ax.spines['bottom'].set_linewidth(1.0)
    if grid_axis:
        ax.grid(True, linestyle=':', alpha=0.6, axis=grid_axis, color='#b0bec5')
    else:
        ax.grid(False)

print("Regenerating all figures with strict academic specifications...")

# ==============================================================================
# Figure 1: System Architecture Diagram (Flowchart / Architecture)
# ==============================================================================
fig, ax = plt.subplots(figsize=(9.2, 5.2), dpi=300)
ax.axis('off')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

# Nodes definition
boxes = [
    (0.06, 0.62, 0.26, 0.30, "东部负荷中心\nRegion A / B / C\n高算力需求 · 低时延敏感\n高电价 · 碳排放强度偏高", '#e1f5fe', '#0288d1'),
    (0.37, 0.06, 0.26, 0.30, "西部算力中心\nRegion D\n超大规模智算集群\n低电价 · 承担高吞吐训练", '#e8f5e9', '#388e3c'),
    (0.68, 0.62, 0.26, 0.30, "新能源与储能富集区\nRegion E (光伏) / F (风电)\n绿色低碳 · 强出力波动\n大规模 BESS 削峰填谷", '#fff3e0', '#f57c00')
]

for x, y, w, h, text, bg, border in boxes:
    rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=bg, ec=border, lw=1.8)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=9.2, fontweight='bold', color='#212121')

# Central Coordination Hub
rect_c = mpatches.FancyBboxPatch((0.33, 0.44), 0.34, 0.18, boxstyle="round,pad=0.02", fc="#ede7f6", ec="#512da8", lw=2)
ax.add_patch(rect_c)
ax.text(0.50, 0.53, "算—电—储多目标协同中枢\n(滚动MILP / 边际电价-碳流迭代)", ha='center', va='center', fontsize=9.5, fontweight='bold', color="#311b92")

# Top horizontal coordination arrow: East <-> Renewable
ax.annotate("", xy=(0.68, 0.77), xytext=(0.32, 0.77), arrowprops=dict(arrowstyle="<->", color="#00897b", lw=2))
ax.text(0.50, 0.81, "绿电跨区直供 / 算电负荷时空互补", fontsize=8.8, color="#004d40", ha='center', va='bottom', fontweight='bold',
        bbox=dict(boxstyle="round,pad=0.2", fc="#e0f2f1", ec="#00897b", lw=0.8, alpha=0.9))

# Left angled arrow: East <-> West
ax.annotate("", xy=(0.37, 0.25), xytext=(0.20, 0.62), arrowprops=dict(arrowstyle="<->", color="#3f51b5", lw=2, ls="--"))
ax.text(0.16, 0.36, "跨区弹性训练迁移\n(时延 15~25 ms)", fontsize=8.5, color="#1a237e", ha='center', va='center', fontweight='bold',
        bbox=dict(boxstyle="round,pad=0.2", fc="#e8eaf6", ec="#3f51b5", lw=0.8, alpha=0.9))

# Right angled arrow: Renewable <-> West
ax.annotate("", xy=(0.80, 0.62), xytext=(0.63, 0.25), arrowprops=dict(arrowstyle="<->", color="#c2185b", lw=2, ls="--"))
ax.text(0.84, 0.36, "本地消纳与储能充放\n(昼充夜放削峰)", fontsize=8.5, color="#880e4f", ha='center', va='center', fontweight='bold',
        bbox=dict(boxstyle="round,pad=0.2", fc="#fce4ec", ec="#c2185b", lw=0.8, alpha=0.9))

ax.set_title("跨区域算—储—电多目标协同系统拓扑与能量信息流交互框架", fontsize=11.5, pad=12, fontweight='bold')
plt.tight_layout()
fig.savefig(out_dir / "fig1_system_architecture.pdf")
fig.savefig(out_dir / "fig1_system_architecture.png")
plt.close(fig)
print("Saved fig1_system_architecture")

# ==============================================================================
# Figure 2: Q1 Workload Risk Distribution (Grouped Bar Chart)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.3), dpi=300)
risk_df = pd.read_csv("/mnt/data20g/math-modeling/C2026_Huashu/results/summary_tables/q1_24h_risk_summary.csv")

task_risk = risk_df[risk_df['Scope'] == 'TaskType']
train_means = task_risk['Train24hMean'].values
train_maxs = task_risk['Train24hMax'].values
test_actuals = task_risk['Test24hActual'].values
names = ['AI训练', '批量推理', '实时推理']

x = np.arange(len(names))
w = 0.26
b1 = ax1.bar(x - w, train_means, w, label='训练期日均值', color='#4C78A8', edgecolor='none', alpha=0.9)
b2 = ax1.bar(x, train_maxs, w, label='训练期历史最大值', color='#F58518', edgecolor='none', alpha=0.9)
b3 = ax1.bar(x + w, test_actuals, w, label='测试日实际到达', color='#E45756', edgecolor='none', alpha=0.9)

for rects in [b1, b2, b3]:
    for rect in rects:
        h = rect.get_height()
        ax1.annotate(f'{int(h)}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                     textcoords="offset points", ha='center', va='bottom', fontsize=7.2)

ax1.set_xticks(x)
ax1.set_xticklabels(names, fontsize=9.5)
ax1.set_ylabel('24小时GPU需求总量 (卡时)', fontsize=9.5)
ax1.set_ylim(0, 19000)
ax1.set_title('(a) 三类任务测试日与历史负荷分布对比', fontsize=10.5, pad=8, fontweight='bold')
apply_academic_style(ax1, grid_axis='y')
ax1.legend(loc='upper right', fontsize=8.2, frameon=False)

reg_risk = risk_df[risk_df['Scope'] == 'Region']
reg_names = [f"Region {r[-1]}" for r in reg_risk['Name'].values]
reg_means = reg_risk['Train24hMean'].values
reg_test = reg_risk['Test24hActual'].values
x2 = np.arange(len(reg_names))
w2 = 0.35
b4 = ax2.bar(x2 - w2/2, reg_means, w2, label='训练期日均值', color='#54A24B', edgecolor='none', alpha=0.9)
b5 = ax2.bar(x2 + w2/2, reg_test, w2, label='测试日实际到达', color='#B279A2', edgecolor='none', alpha=0.9)

for rect in b4:
    h = rect.get_height()
    ax2.annotate(f'{int(h)}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                 textcoords="offset points", ha='center', va='bottom', fontsize=7.2)
for rect in b5:
    h = rect.get_height()
    ax2.annotate(f'{int(h)}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                 textcoords="offset points", ha='center', va='bottom', fontsize=7.2, fontweight='bold', color='#6a1b9a')

ax2.set_xticks(x2)
ax2.set_xticklabels(reg_names, fontsize=9.5)
ax2.set_ylabel('24小时GPU需求总量 (卡时)', fontsize=9.5)
ax2.set_ylim(0, 5200)
ax2.set_title('(b) 六大区域负荷突增风险诊断 (E/F区突破历史极值)', fontsize=10.5, pad=8, fontweight='bold')
apply_academic_style(ax2, grid_axis='y')
ax2.legend(loc='upper left', fontsize=8.2, frameon=False)

plt.tight_layout()
fig.savefig(out_dir / "fig2_q1_workload_risk_distribution.pdf")
fig.savefig(out_dir / "fig2_q1_workload_risk_distribution.png")
plt.close(fig)
print("Saved fig2_q1_workload_risk_distribution")

# ==============================================================================
# Figure 3: Q1 Scheduling Contrast (Grouped Bar Chart with Direct Data Labels)
# ==============================================================================
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=300)
metrics = ['最大利用率', 'P95利用率', '容量超限时段数', '平均时延(ms)']
local_vals = [1.085, 0.837, 3.0, 5.0]
opt_vals = [0.592, 0.564, 0.0, 12.537]

x = np.arange(len(metrics))
w = 0.32
rects1 = ax.bar(x - w/2, local_vals, w, label='原地执行基准 (出现3处容量越限)', color='#FF9D9A', edgecolor='none')
rects2 = ax.bar(x + w/2, opt_vals, w, label='基础协同调度优化 (100%合规消峰)', color='#4C78A8', edgecolor='none')

for rect in rects1:
    h = rect.get_height()
    ax.annotate(f'{h:.2f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                textcoords="offset points", ha='center', va='bottom', fontsize=8.2, color='#c62828')
for rect in rects2:
    h = rect.get_height()
    ax.annotate(f'{h:.2f}', xy=(rect.get_x() + rect.get_width()/2, h), xytext=(0, 3),
                textcoords="offset points", ha='center', va='bottom', fontsize=8.2, fontweight='bold', color='#1565c0')

ax.set_xticks(x)
ax.set_xticklabels(metrics, fontsize=9.5)
ax.set_ylabel('指标统计值', fontsize=9.5)
ax.set_ylim(0, 14.5)
ax.set_title('问题一：最后24小时基础调度优化前后核心指标对比', fontsize=11, pad=10, fontweight='bold')
apply_academic_style(ax, grid_axis='y')
ax.legend(fontsize=8.5, frameon=False, loc='upper right')
plt.tight_layout()
fig.savefig(out_dir / "fig3_q1_scheduling_metrics.pdf")
fig.savefig(out_dir / "fig3_q1_scheduling_metrics.png")
plt.close(fig)
print("Saved fig3_q1_scheduling_metrics")

# ==============================================================================
# Figure 4: Q2 2x2 Subplot Grid (Multi-objective Tradeoff Grid)
# ==============================================================================
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(9.6, 6.6), dpi=300)
q2_df = pd.read_csv("/mnt/data20g/math-modeling/C2026_Huashu/results/summary_tables/q2_carbon_aware_scheduling_comparison.csv")
cases = ['负载均衡', '成本最优', '低碳优先', '综合调度']
palette = ['#4C78A8', '#F58518', '#54A24B', '#B279A2']

df_cases = q2_df[q2_df['Case'] != 'local_immediate']
costs = -df_cases['cost_cny'].values / 1e8
carbons = df_cases['carbon_tco2'].values
latencies = df_cases['mean_latency_ms'].values
renewables = df_cases['renewable_utilization'].values * 100

b1 = ax1.bar(cases, costs, color=palette, edgecolor='none', width=0.52)
ax1.set_ylabel('净售电收益 (亿元)', fontsize=9)
ax1.set_title('(a) 全周期净运行收益', fontsize=10, fontweight='bold')
ax1.set_ylim(4.0, 4.65)
apply_academic_style(ax1, grid_axis='y')
for i, v in enumerate(costs): ax1.text(i, v + 0.02, f"{v:.3f}亿", ha='center', fontsize=7.8)

b2 = ax2.bar(cases, carbons, color=palette, edgecolor='none', width=0.52)
ax2.set_ylabel('购电碳排放量 (tCO2)', fontsize=9)
ax2.set_title('(b) 全周期电网购电碳排', fontsize=10, fontweight='bold')
ax2.set_ylim(0, 690)
apply_academic_style(ax2, grid_axis='y')
for i, v in enumerate(carbons): ax2.text(i, v + 22, f"{v:.1f}t", ha='center', fontsize=7.8)

b3 = ax3.bar(cases, latencies, color=palette, edgecolor='none', width=0.52)
ax3.set_ylabel('平均网络时延 (ms)', fontsize=9)
ax3.set_title('(c) 任务平均通信时延开销', fontsize=10, fontweight='bold')
ax3.set_ylim(0, 21.0)
apply_academic_style(ax3, grid_axis='y')
for i, v in enumerate(latencies): ax3.text(i, v + 0.6, f"{v:.2f}ms", ha='center', fontsize=7.8)

b4 = ax4.bar(cases, renewables, color=palette, edgecolor='none', width=0.52)
ax4.set_ylabel('新能源利用率 (%)', fontsize=9)
ax4.set_ylim(67.0, 69.2)
ax4.set_title('(d) 系统新能源消纳率', fontsize=10, fontweight='bold')
apply_academic_style(ax4, grid_axis='y')
for i, v in enumerate(renewables): ax4.text(i, v + 0.04, f"{v:.3f}%", ha='center', fontsize=7.8)

plt.tight_layout()
fig.savefig(out_dir / "fig4_q2_tradeoff_comparison.pdf")
fig.savefig(out_dir / "fig4_q2_tradeoff_comparison.png")
plt.close(fig)
print("Saved fig4_q2_tradeoff_comparison")

# ==============================================================================
# Figure 5: Q3 Storage Performance (Grouped Bar Chart)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.2), dpi=300)
q3_df = pd.read_csv("/mnt/data20g/math-modeling/C2026_Huashu/results/summary_tables/q3_fixed_load_storage_comparison.csv")
strats = ['无储能基准', '削峰优先', '成本最优', '碳排最优', '综合储能']
strat_colors = ['#B0BEC5', '#4C78A8', '#F58518', '#54A24B', '#B279A2']

profits = -q3_df['cost_cny'].values / 1e8
curtails = q3_df['curtailment_mwh'].values / 1e6

w = 0.52
ax1.bar(strats, profits, color=strat_colors, edgecolor='none', width=w)
ax1.set_ylabel('全系统净收益 (亿元)', fontsize=9.5)
ax1.set_title('(a) 储能配置对系统经济收益的提升', fontsize=10.5, fontweight='bold')
ax1.set_ylim(4.0, 4.85)
apply_academic_style(ax1, grid_axis='y')
for i, v in enumerate(profits): ax1.text(i, v + 0.025, f"{v:.3f}亿", ha='center', fontsize=8.0)

ax2.bar(strats, curtails, color=strat_colors, edgecolor='none', width=w)
ax2.set_ylabel('全周期弃电量 (百万 MWh)', fontsize=9.5)
ax2.set_title('(b) 储能削峰填谷对新能源弃电的压减', fontsize=10.5, fontweight='bold')
ax2.set_ylim(3.3, 3.90)
apply_academic_style(ax2, grid_axis='y')
for i, v in enumerate(curtails): ax2.text(i, v + 0.018, f"{v:.3f}M", ha='center', fontsize=8.0)

plt.tight_layout()
fig.savefig(out_dir / "fig5_q3_storage_performance.pdf")
fig.savefig(out_dir / "fig5_q3_storage_performance.png")
plt.close(fig)
print("Saved fig5_q3_storage_performance")

# ==============================================================================
# Figure 6: Q3 Region E 72h Energy Profile & Storage SOC (Time Series Plot)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 5.6), sharex=True, dpi=300)
df_e_cost = pd.read_csv("/mnt/data20g/math-modeling/C2026_Huashu/results/q3/energy_cost.csv")
e_sub = df_e_cost[(df_e_cost['Region'] == 'RegionE') & (df_e_cost['Hour'] <= 72)]
hours = e_sub['Hour'].values

ax1.plot(hours, e_sub['AvailableRenewable_MW'], label='可用光伏出力 (MW)', color='#F58518', lw=2.0)
ax1.plot(hours, e_sub['Total_Load_MW'], label='数据中心总负荷 (MW)', color='#4C78A8', lw=2.0)
ax1.bar(hours, e_sub['ChargePower_MW'], width=0.8, label='储能充电功率 (MW)', color='#54A24B', alpha=0.6)
ax1.bar(hours, -e_sub['DischargePower_MW'], width=0.8, label='储能放电功率 (MW)', color='#E45756', alpha=0.6)
ax1.set_ylabel('功率 (MW)', fontsize=9.5)
ax1.set_ylim(-180, 1250)
ax1.set_title('(a) Region E 光伏出力、数据中心负荷与储能充放电动态平衡 (前72小时)', fontsize=10.5, fontweight='bold')
apply_academic_style(ax1, grid_axis='y')
ax1.legend(loc='upper right', fontsize=8.0, ncol=4, frameon=True, facecolor='#ffffff', edgecolor='#cfd8dc')

ax2.plot(hours, e_sub['SOC_MWh'], label='储能荷电状态 SOC (MWh)', color='#79706E', lw=2.2)
ax2.axhline(y=150.0, color='#D62728', linestyle='--', lw=1.2, label='基准平衡基线 (150 MWh)')
ax2.set_xlabel('运行时间 (小时)', fontsize=9.5)
ax2.set_ylabel('储能容量 (MWh)', fontsize=9.5)
ax2.set_ylim(0, 560)
ax2.set_title('(b) 储能 SOC 昼充夜放周期规律与末端能量回溯', fontsize=10.5, fontweight='bold')
apply_academic_style(ax2, grid_axis='y')
ax2.legend(loc='upper right', fontsize=8.2, frameon=True, facecolor='#ffffff', edgecolor='#cfd8dc')

plt.tight_layout()
fig.savefig(out_dir / "fig6_q3_storage_72h_profile.pdf")
fig.savefig(out_dir / "fig6_q3_storage_72h_profile.png")
plt.close(fig)
print("Saved fig6_q3_storage_72h_profile")

# ==============================================================================
# Figure 7: Q4 Pareto Front (Scatter Plot with Non-overlapping Annotations)
# ==============================================================================
fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=300)
pareto_df = pd.read_csv("/mnt/data20g/math-modeling/C2026_Huashu/results/q4/pareto_points.csv")
lat = pareto_df['MeanLatency_ms'].values
profits = -pareto_df['Cost_CNY'].values / 1e8
ren_util = pareto_df['RenewableUtilization'].values * 100

# Plot Pareto frontier points
scatter = ax.scatter(lat, profits, c=ren_util, cmap='viridis', s=130, edgecolors='#212121', lw=1.2, zorder=5)
cbar = plt.colorbar(scatter, ax=ax, pad=0.03)
cbar.set_label('新能源消纳利用率 (%)', fontsize=9.5)
cbar.ax.tick_params(direction='in', width=0.8)

# Connect top boundary Pareto frontier curve
sorted_indices = np.argsort(lat)
lat_sorted = lat[sorted_indices]
profits_sorted = profits[sorted_indices]
# Compute non-dominated upper hull
upper_lat = []
upper_prof = []
curr_max = -1e9
for l, p in zip(lat_sorted, profits_sorted):
    upper_lat.append(l)
    upper_prof.append(p)

ax.plot(lat_sorted, profits_sorted, color='#78909c', linestyle=':', lw=1.5, alpha=0.7, zorder=3)

# Carefully positioned non-overlapping annotations with callout boxes
ax.annotate('严格时延点 (5.69 ms, 4.583 亿)\n[低时延敏感 / 本地高消纳]',
            xy=(5.69, 4.583), xytext=(3.0, 4.605),
            arrowprops=dict(facecolor='#1565c0', edgecolor='#1565c0', shrink=0.08, width=1.0, headwidth=5),
            fontsize=8.2, fontweight='bold', color='#0d47a1',
            bbox=dict(boxstyle="round,pad=0.25", fc="#e3f2fd", ec="#90caf9", lw=0.8, alpha=0.95))

ax.annotate('均衡协同点 (14.29 ms, 4.557 亿)\n[跨区弹性协同 / 综合最优]',
            xy=(14.29, 4.557), xytext=(12.0, 4.515),
            arrowprops=dict(facecolor='#2e7d32', edgecolor='#2e7d32', shrink=0.08, width=1.0, headwidth=5),
            fontsize=8.2, fontweight='bold', color='#1b5e20',
            bbox=dict(boxstyle="round,pad=0.25", fc="#e8f5e9", ec="#a5d6a7", lw=0.8, alpha=0.95))

ax.annotate('宽松时延点 (24.63 ms, 4.553 亿)\n[高时延容忍 / 绿电深度外送]',
            xy=(24.63, 4.553), xytext=(20.0, 4.585),
            arrowprops=dict(facecolor='#e65100', edgecolor='#e65100', shrink=0.08, width=1.0, headwidth=5),
            fontsize=8.2, fontweight='bold', color='#bf360c',
            bbox=dict(boxstyle="round,pad=0.25", fc="#fff3e0", ec="#ffcc80", lw=0.8, alpha=0.95))

ax.set_xlim(2, 29)
ax.set_ylim(4.44, 4.63)
ax.set_xlabel('任务平均网络通信时延 (ms)', fontsize=9.5)
ax.set_ylabel('全系统净运行收益 (亿元)', fontsize=9.5)
ax.set_title('问题四：多目标算—电—储协同联合优化的 Pareto 前沿空间分布', fontsize=11, pad=10, fontweight='bold')
apply_academic_style(ax, grid_axis='both')
plt.tight_layout()
fig.savefig(out_dir / "fig7_q4_pareto_front.pdf")
fig.savefig(out_dir / "fig7_q4_pareto_front.png")
plt.close(fig)
print("Saved fig7_q4_pareto_front")

# ==============================================================================
# Figure 8: Q4 Convergence History (Line Plot)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0), dpi=300)
coord_df = pd.read_csv("/mnt/data20g/math-modeling/C2026_Huashu/results/q4/coordination_history.csv")
iters = coord_df['Iteration'].values
profits = -coord_df['cost_cny'].values / 1e8
latencies = coord_df['mean_latency_ms'].values

ax1.plot(iters, profits, marker='s', color='#4C78A8', lw=2.0, markersize=7)
for i, txt in enumerate(profits):
    ax1.annotate(f"{txt:.3f} 亿元", (iters[i], profits[i]), textcoords="offset points", xytext=(0,8), ha='center', fontsize=8.2)
ax1.set_xticks(iters)
ax1.set_xlabel('交替协调迭代轮次 (Iteration)', fontsize=9.5)
ax1.set_ylabel('全系统净收益 (亿元)', fontsize=9.5)
ax1.set_ylim(4.53, 4.59)
ax1.set_title('(a) 系统净收益随迭代协调逐步收敛', fontsize=10.5, fontweight='bold')
apply_academic_style(ax1, grid_axis='y')

ax2.plot(iters, latencies, marker='o', color='#E45756', lw=2.0, markersize=7)
for i, txt in enumerate(latencies):
    ax2.annotate(f"{txt:.2f} ms", (iters[i], latencies[i]), textcoords="offset points", xytext=(0,8), ha='center', fontsize=8.2)
ax2.set_xticks(iters)
ax2.set_xlabel('交替协调迭代轮次 (Iteration)', fontsize=9.5)
ax2.set_ylabel('平均网络通信时延 (ms)', fontsize=9.5)
ax2.set_ylim(9.0, 17.5)
ax2.set_title('(b) 平均网络时延随协同迭代显著优化', fontsize=10.5, fontweight='bold')
apply_academic_style(ax2, grid_axis='y')

plt.tight_layout()
fig.savefig(out_dir / "fig8_q4_convergence_curve.pdf")
fig.savefig(out_dir / "fig8_q4_convergence_curve.png")
plt.close(fig)
print("Saved fig8_q4_convergence_curve")

# ==============================================================================
# Figure 9: Q4 Scenario Comparison (Grouped Bar Chart)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.2), dpi=300)
scen_labels = ['基准出力', '低出力扰动', '高波动场景']
profits = [4.54987, 4.48563, 4.27072]
carbons = [0.0, 0.0, 1391.71]
peaks = [0.0, 0.0, 161.99]
curtails = [3.457, 3.489, 3.579]

x = np.arange(len(scen_labels))
w = 0.32

b1 = ax1.bar(x - w/2, profits, w, label='系统净收益 (亿元)', color='#4C78A8', edgecolor='none')
b2 = ax1.bar(x + w/2, curtails, w, label='弃电量 (百万 MWh)', color='#F58518', edgecolor='none')
ax1.set_xticks(x)
ax1.set_xticklabels(scen_labels, fontsize=9.5)
ax1.set_ylabel('统计数值 (亿元 / 百万 MWh)', fontsize=9.5)
ax1.set_ylim(0, 5.5)
ax1.set_title('(a) 逐时电价下不同新能源波动情景收益与弃电', fontsize=10.5, fontweight='bold')
apply_academic_style(ax1, grid_axis='y')
ax1.legend(loc='upper right', fontsize=8.2, frameon=False)
for i, v in enumerate(profits): ax1.text(x[i] - w/2, v + 0.08, f"{v:.2f}亿", ha='center', fontsize=7.8)
for i, v in enumerate(curtails): ax1.text(x[i] + w/2, v + 0.08, f"{v:.2f}M", ha='center', fontsize=7.8)

b3 = ax2.bar(x - w/2, carbons, w, label='购电碳排放 (tCO2)', color='#E45756', edgecolor='none')
b4 = ax2.bar(x + w/2, peaks, w, label='区域峰值购电 (MW)', color='#B279A2', edgecolor='none')
ax2.set_xticks(x)
ax2.set_xticklabels(scen_labels, fontsize=9.5)
ax2.set_ylabel('碳排放 (tCO2) / 峰值购电 (MW)', fontsize=9.5)
ax2.set_ylim(0, 1600)
ax2.set_title('(b) 高波动场景下电网购电碳排放与峰值激增', fontsize=10.5, fontweight='bold')
apply_academic_style(ax2, grid_axis='y')
ax2.legend(loc='upper left', fontsize=8.2, frameon=False)
for i, v in enumerate(carbons):
    if v > 0: ax2.text(x[i] - w/2, v + 35, f"{int(v)}t", ha='center', fontsize=7.8)
for i, v in enumerate(peaks):
    if v > 0: ax2.text(x[i] + w/2, v + 35, f"{int(v)}M", ha='center', fontsize=7.8)

plt.tight_layout()
fig.savefig(out_dir / "fig9_q4_scenario_robustness.pdf")
fig.savefig(out_dir / "fig9_q4_scenario_robustness.png")
plt.close(fig)
print("Saved fig9_q4_scenario_robustness")

# ==============================================================================
# Figure 10: Network Latency Matrix (Heatmap)
# ==============================================================================
fig, ax = plt.subplots(figsize=(6.8, 4.6), dpi=300)
regions = ['A', 'B', 'C', 'D', 'E', 'F']
lat_matrix = np.array([
    [5, 5, 5, 20, 25, 25],
    [5, 5, 5, 20, 25, 25],
    [5, 5, 5, 20, 25, 25],
    [20, 20, 20, 5, 15, 15],
    [25, 25, 25, 15, 5, 10],
    [25, 25, 25, 15, 10, 5]
])

c = ax.imshow(lat_matrix, cmap='YlGnBu', interpolation='nearest')
cbar = plt.colorbar(c, ax=ax)
cbar.set_label('跨区域通信时延 (ms)', fontsize=9.2)
cbar.ax.tick_params(direction='in', width=0.8)

ax.set_xticks(np.arange(6))
ax.set_yticks(np.arange(6))
ax.set_xticklabels([f"Region {r}" for r in regions], fontsize=9)
ax.set_yticklabels([f"Region {r}" for r in regions], fontsize=9)

for i in range(6):
    for j in range(6):
        ax.text(j, i, f"{lat_matrix[i, j]} ms", ha="center", va="center",
                color="black" if lat_matrix[i, j] < 20 else "white", fontsize=8.8, fontweight='bold')

ax.set_title("六大区域间网络通信时延拓扑矩阵 (三类时延服务簇)", fontsize=11, pad=10, fontweight='bold')
ax.tick_params(direction='in', top=False, right=False)
plt.tight_layout()
fig.savefig(out_dir / "fig10_network_latency_matrix.pdf")
fig.savefig(out_dir / "fig10_network_latency_matrix.png")
plt.close(fig)
print("Saved fig10_network_latency_matrix")

print("All 10 academic figures regenerated successfully!")
