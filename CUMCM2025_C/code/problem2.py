"""
CUMCM2025 C题 - 问题2：BMI分组与NIPT时点优化

输入：男胎检测数据
输出：
  - BMI分组方案
  - 各组最佳NIPT时点
  - 风险评估结果
  - 敏感性分析
"""

import sys
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import re
import json

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100

def parse_gestational_week(week_str):
    if pd.isna(week_str):
        return np.nan
    match = re.match(r'(\d+)w\+(\d+)', str(week_str))
    if match:
        weeks = int(match.group(1))
        days = int(match.group(2))
        return weeks + days / 7.0
    return np.nan

def risk_weight(t, w_达标):
    """计算风险权重"""
    if t < w_达标:
        if w_达标 <= 12:
            return 1
        elif w_达标 < 28:
            return 3
        else:
            return 10
    return 0

def calculate_group_risk(group_data, t):
    """计算组的总风险"""
    risk = 0
    for w in group_data['达标时间'].values:
        risk += risk_weight(t, w)
    return risk

def calculate_compliance_rate(group_data, t):
    """计算达标比例"""
    return (group_data['达标时间'] <= t).mean()

def main():
    print("="*80)
    print("问题2：BMI分组与NIPT时点优化")
    print("="*80)
    
    # 1. 读取和预处理
    print("\n[1/5] 读取数据并计算达标时间...")
    data_path = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/C题/附件.xlsx'
    df = pd.read_excel(data_path, sheet_name='男胎检测数据')
    df['孕周_数值'] = df['检测孕周'].apply(parse_gestational_week)
    
    # 计算每个孕妇的达标时间（首次≥4%）
    df_达标 = df[df['Y染色体浓度'] >= 0.04].copy()
    达标时间 = df_达标.groupby('孕妇代码').agg({
        '孕周_数值': 'min',
        '孕妇BMI': 'first',
        '年龄': 'first',
        '身高': 'first',
        '体重': 'first'
    }).reset_index()
    达标时间.columns = ['孕妇代码', '达标时间', 'BMI', '年龄', '身高', '体重']
    
    print(f"  ✓ 有达标记录的孕妇：{len(达标时间)} 人")
    print(f"  ✓ 达标时间范围：{达标时间['达标时间'].min():.1f} - {达标时间['达标时间'].max():.1f} 周")
    print(f"  ✓ 达标时间均值：{达标时间['达标时间'].mean():.2f} ± {达标时间['达标时间'].std():.2f} 周")
    
    # 2. K-means聚类
    print("\n[2/5] K-means聚类分组...")
    X_bmi = 达标时间[['BMI']].values
    
    # 肘部法则和轮廓系数
    inertias = []
    silhouettes = []
    K_range = range(2, 8)
    
    for k in K_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_bmi)
        inertias.append(kmeans.inertia_)
        silhouettes.append(silhouette_score(X_bmi, labels))
    
    # 选择最优K（这里选3）
    K_optimal = 3
    kmeans_final = KMeans(n_clusters=K_optimal, random_state=42, n_init=10)
    达标时间['分组'] = kmeans_final.fit_predict(X_bmi)
    达标时间['聚类中心'] = kmeans_final.cluster_centers_[达标时间['分组']].flatten()
    
    # 按聚类中心排序组别
    group_order = 达标时间.groupby('分组')['聚类中心'].first().sort_values().index
    group_mapping = {old: new for new, old in enumerate(group_order)}
    达标时间['分组'] = 达标时间['分组'].map(group_mapping)
    
    print(f"  ✓ 最优分组数：K = {K_optimal}")
    print(f"  ✓ 轮廓系数：{silhouette_score(X_bmi, 达标时间['分组']):.4f}")
    
    # 各组统计
    for g in range(K_optimal):
        group_data = 达标时间[达标时间['分组'] == g]
        print(f"  第{g+1}组：BMI [{group_data['BMI'].min():.1f}, {group_data['BMI'].max():.1f}], "
              f"样本数 {len(group_data)}, "
              f"达标时间均值 {group_data['达标时间'].mean():.1f}周")
    
    # 3. 优化NIPT时点
    print("\n[3/5] 优化各组最佳NIPT时点...")
    results = []
    
    for g in range(K_optimal):
        group_data = 达标时间[达标时间['分组'] == g]
        
        best_t = None
        min_risk = float('inf')
        
        # 在10-25周范围内搜索
        for t in np.arange(10, 25.5, 0.5):
            compliance = calculate_compliance_rate(group_data, t)
            if compliance >= 0.95:
                risk = calculate_group_risk(group_data, t)
                if risk < min_risk:
                    min_risk = risk
                    best_t = t
        
        if best_t is None:
            # 如果95%无法满足，取能达到的最高比例
            best_t = group_data['达标时间'].quantile(0.95)
            min_risk = calculate_group_risk(group_data, best_t)
            compliance = calculate_compliance_rate(group_data, best_t)
        else:
            compliance = calculate_compliance_rate(group_data, best_t)
        
        results.append({
            '组别': g + 1,
            'BMI区间': f"[{group_data['BMI'].min():.1f}, {group_data['BMI'].max():.1f})",
            '样本数': len(group_data),
            '最佳时点': best_t,
            '达标比例': compliance,
            '潜在风险': min_risk
        })
        
        print(f"  第{g+1}组：最佳时点 = {best_t:.1f}周, "
              f"达标比例 = {compliance:.1%}, 风险 = {min_risk:.0f}")
    
    # 保存结果
    results_df = pd.DataFrame(results)
    results_df.to_csv('../results/problem2/optimal_timepoints.csv', index=False)
    
    # 4. 敏感性分析
    print("\n[4/5] 敏感性分析（蒙特卡洛模拟）...")
    n_sim = 1000
    sensitivity_results = {g: [] for g in range(K_optimal)}
    
    np.random.seed(42)
    for sim in range(n_sim):
        # 给达标时间添加±5%扰动（通过Y浓度扰动间接影响）
        perturbation = np.random.uniform(0.95, 1.05, len(达标时间))
        达标时间_sim = 达标时间.copy()
        # 简化：直接对达标时间添加±0.5周的随机扰动
        达标时间_sim['达标时间'] += np.random.uniform(-0.5, 0.5, len(达标时间))
        
        for g in range(K_optimal):
            group_data = 达标时间_sim[达标时间_sim['分组'] == g]
            best_t = None
            min_risk = float('inf')
            
            for t in np.arange(10, 25.5, 0.5):
                compliance = calculate_compliance_rate(group_data, t)
                if compliance >= 0.95:
                    risk = calculate_group_risk(group_data, t)
                    if risk < min_risk:
                        min_risk = risk
                        best_t = t
            
            if best_t is not None:
                sensitivity_results[g].append(best_t)
    
    # 输出敏感性结果
    for g in range(K_optimal):
        if len(sensitivity_results[g]) > 0:
            mean_t = np.mean(sensitivity_results[g])
            std_t = np.std(sensitivity_results[g])
            ci_lower = np.percentile(sensitivity_results[g], 2.5)
            ci_upper = np.percentile(sensitivity_results[g], 97.5)
            print(f"  第{g+1}组：均值 = {mean_t:.2f}周, "
                  f"标准差 = {std_t:.2f}周, "
                  f"95% CI = [{ci_lower:.2f}, {ci_upper:.2f}]")
    
    # 5. 可视化
    print("\n[5/5] 生成可视化图表...")
    
    # 图1: 肘部法则和轮廓系数
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    ax1.plot(K_range, inertias, 'bo-')
    ax1.set_xlabel('Number of Clusters (K)')
    ax1.set_ylabel('Inertia (SSE)')
    ax1.set_title('Elbow Method')
    ax1.grid(True, alpha=0.3)
    
    ax2.plot(K_range, silhouettes, 'ro-')
    ax2.set_xlabel('Number of Clusters (K)')
    ax2.set_ylabel('Silhouette Score')
    ax2.set_title('Silhouette Analysis')
    ax2.grid(True, alpha=0.3)
    ax2.axvline(K_optimal, color='green', linestyle='--', label=f'Optimal K={K_optimal}')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('../figures/problem2/elbow_silhouette.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 肘部法则图已保存")
    
    # 图2: BMI分组可视化
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    for g in range(K_optimal):
        group_data = 达标时间[达标时间['分组'] == g]
        ax.scatter(group_data['BMI'], group_data['达标时间'], 
                  label=f'Group {g+1}', alpha=0.6, s=50, color=colors[g])
        
        # 标注聚类中心
        center_bmi = group_data['BMI'].mean()
        center_time = group_data['达标时间'].mean()
        ax.scatter(center_bmi, center_time, marker='*', s=500, 
                  color=colors[g], edgecolors='black', linewidths=2)
    
    ax.set_xlabel('BMI')
    ax.set_ylabel('Compliance Time (weeks)')
    ax.set_title('BMI Groups and Compliance Time Distribution')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('../figures/problem2/group_visualization.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ BMI分组可视化已保存")
    
    # 图3: 达标时间分布
    fig, ax = plt.subplots(figsize=(10, 6))
    for g in range(K_optimal):
        group_data = 达标时间[达标时间['分组'] == g]
        ax.hist(group_data['达标时间'], bins=20, alpha=0.5, 
               label=f'Group {g+1}', color=colors[g])
    
    ax.set_xlabel('Compliance Time (weeks)')
    ax.set_ylabel('Frequency')
    ax.set_title('Compliance Time Distribution by Group')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig('../figures/problem2/compliance_time_distribution.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 达标时间分布图已保存")
    
    # 图4: 风险曲线
    fig, ax = plt.subplots(figsize=(12, 7))
    time_range = np.arange(10, 26, 0.5)
    
    for g in range(K_optimal):
        group_data = 达标时间[达标时间['分组'] == g]
        risks = [calculate_group_risk(group_data, t) for t in time_range]
        ax.plot(time_range, risks, label=f'Group {g+1}', linewidth=2, color=colors[g])
        
        # 标注最佳时点
        best_t = results[g]['最佳时点']
        best_risk = results[g]['潜在风险']
        ax.scatter(best_t, best_risk, marker='o', s=200, 
                  color=colors[g], edgecolors='black', linewidths=2, zorder=5)
        ax.annotate(f'{best_t:.1f}w', (best_t, best_risk), 
                   xytext=(5, 5), textcoords='offset points', fontsize=10)
    
    ax.set_xlabel('NIPT Time Point (weeks)')
    ax.set_ylabel('Potential Risk')
    ax.set_title('Risk Curves for Each BMI Group')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('../figures/problem2/risk_curves.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 风险曲线图已保存")
    
    print("\n" + "="*80)
    print("问题2 分析完成！")
    print("="*80)

if __name__ == '__main__':
    main()
