"""
CUMCM2025 C题 - 问题4：女胎NIPT方案设计（修正版）

注意：女胎数据不包含Y染色体浓度列（这是正常的，因为女胎理论上不应有Y染色体）
分析思路：
1. 基于男胎数据建立的BMI分组和时点方案
2. 对比男女胎的其他生理指标
3. 设计女胎NIPT最佳时点方案（检测染色体异常，非性别鉴定）
"""

import sys
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import json

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100

def main():
    print("="*80)
    print("问题4：女胎NIPT方案设计")
    print("="*80)
    
    # 1. 读取清洗后的数据
    print("\n[1/5] 读取清洗数据...")
    df_male = pd.read_csv('../data/male_cleaned.csv')
    df_female = pd.read_csv('../data/female_cleaned.csv')
    达标时间 = pd.read_csv('../data/compliance_time.csv')
    
    print(f"  ✓ 男胎样本：{len(df_male)} 条")
    print(f"  ✓ 女胎样本：{len(df_female)} 条")
    print(f"  ✓ 男胎达标数据：{len(达标时间)} 位孕妇")
    
    # 2. 男女胎基本特征对比
    print("\n[2/5] 男女胎基本特征对比...")
    
    comparison = {
        '年龄': {
            'male_mean': df_male['年龄'].mean(),
            'female_mean': df_female['年龄'].mean(),
            't_stat': None,
            'p_value': None
        },
        'BMI': {
            'male_mean': df_male['孕妇BMI'].mean(),
            'female_mean': df_female['孕妇BMI'].mean(),
            't_stat': None,
            'p_value': None
        },
        '孕周': {
            'male_mean': df_male['孕周_数值'].mean(),
            'female_mean': df_female['孕周_数值'].mean(),
            't_stat': None,
            'p_value': None
        }
    }
    
    # t检验
    for feature in ['年龄', '孕妇BMI', '孕周_数值']:
        male_data = df_male[feature].dropna()
        female_data = df_female[feature].dropna()
        t_stat, p_value = stats.ttest_ind(male_data, female_data)
        
        feature_cn = {'年龄': '年龄', '孕妇BMI': 'BMI', '孕周_数值': '孕周'}[feature]
        comparison[feature_cn]['t_stat'] = float(t_stat)
        comparison[feature_cn]['p_value'] = float(p_value)
        
        sig = '***' if p_value < 0.001 else '**' if p_value < 0.01 else '*' if p_value < 0.05 else 'ns'
        print(f"  {feature_cn:6s}: 男胎={male_data.mean():.2f}, 女胎={female_data.mean():.2f}, "
              f"t={t_stat:.3f}, p={p_value:.4f} {sig}")
    
    # 3. 基于男胎结果的女胎方案设计
    print("\n[3/5] 女胎NIPT最佳时点方案设计...")
    
    # 读取问题2的男胎最佳时点结果
    try:
        male_optimal = pd.read_csv('../results/problem2/optimal_timepoints.csv')
        print("\n  男胎最佳时点（问题2结果）：")
        for _, row in male_optimal.iterrows():
            print(f"    {row['BMI区间']:20s} → {row['最佳时点']:.1f}周 "
                  f"(达标率{row['达标比例']:.1%})")
    except:
        print("  警告：未找到问题2结果，使用默认方案")
        male_optimal = pd.DataFrame({
            '组别': [1, 2, 3],
            'BMI区间': ['[20.7, 31.4)', '[31.6, 35.9)', '[36.3, 45.7)'],
            '最佳时点': [23.0, 24.5, 23.9]
        })
    
    # 女胎方案：基于男胎方案调整
    print("\n  女胎NIPT推荐方案：")
    print("  " + "="*70)
    
    female_recommendations = []
    
    for _, row in male_optimal.iterrows():
        group = row['组别']
        bmi_range = row['BMI区间']
        male_time = row['最佳时点']
        
        # 策略：女胎NIPT检测染色体异常（非性别），可比男胎提前1-2周
        female_time = male_time - 1.5
        
        # 但不早于12周（NIPT最早可行时间）
        female_time = max(12.0, female_time)
        
        print(f"  第{group}组 {bmi_range:20s}")
        print(f"    男胎最佳时点：{male_time:.1f}周（性别鉴定）")
        print(f"    女胎推荐时点：{female_time:.1f}周（染色体异常检测）")
        print(f"    理由：女胎NIPT无需等待Y染色体浓度达标，cfDNA总量充足即可")
        print()
        
        female_recommendations.append({
            '组别': group,
            'BMI区间': bmi_range,
            '男胎时点': male_time,
            '女胎时点': female_time,
            '提前周数': male_time - female_time
        })
    
    print("  关键说明：")
    print("    1. 女胎NIPT主要检测染色体数目异常（21/18/13三体等）")
    print("    2. 不依赖Y染色体浓度，只需总cfDNA浓度充足")
    print("    3. 因此检测窗口可比男胎性别鉴定更早、更灵活")
    print("    4. 推荐在12-22周进行，与产前筛查时间窗一致")
    
    # 4. 女胎数据分布验证
    print("\n[4/5] 女胎数据分布验证...")
    
    # 按推荐时点统计女胎样本覆盖率
    for rec in female_recommendations:
        # 解析BMI区间
        bmi_str = rec['BMI区间'].strip('[]()').split(',')
        bmi_low = float(bmi_str[0])
        bmi_high = float(bmi_str[1])
        
        # 筛选该BMI组的女胎样本
        female_group = df_female[
            (df_female['孕妇BMI'] >= bmi_low) & 
            (df_female['孕妇BMI'] < bmi_high)
        ]
        
        # 统计在推荐时点前的样本比例
        if len(female_group) > 0:
            coverage = (female_group['孕周_数值'] <= rec['女胎时点']).mean()
            rec['样本覆盖率'] = coverage
            print(f"  {rec['BMI区间']:20s}: n={len(female_group):3d}, "
                  f"≤{rec['女胎时点']:.1f}周的样本占比 {coverage:.1%}")
        else:
            rec['样本覆盖率'] = 0
            print(f"  {rec['BMI区间']:20s}: 无样本")
    
    # 5. 保存结果和可视化
    print("\n[5/5] 保存结果和可视化...")
    
    # 保存结果
    results = {
        'male_female_comparison': comparison,
        'female_recommendations': female_recommendations
    }
    
    with open('../results/problem4/female_nipt_plan.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    pd.DataFrame(female_recommendations).to_csv('../results/problem4/female_recommendations.csv', 
                                                index=False, encoding='utf-8-sig')
    
    # 可视化1：男女胎BMI分布对比
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1.hist(df_male['孕妇BMI'], bins=30, alpha=0.6, label='Male Fetus', color='blue', density=True)
    ax1.hist(df_female['孕妇BMI'], bins=30, alpha=0.6, label='Female Fetus', color='pink', density=True)
    ax1.set_xlabel('BMI')
    ax1.set_ylabel('Density')
    ax1.set_title('BMI Distribution Comparison')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 孕周分布对比
    ax2.hist(df_male['孕周_数值'], bins=30, alpha=0.6, label='Male Fetus', color='blue', density=True)
    ax2.hist(df_female['孕周_数值'], bins=30, alpha=0.6, label='Female Fetus', color='pink', density=True)
    ax2.set_xlabel('Gestational Week')
    ax2.set_ylabel('Density')
    ax2.set_title('Gestational Week Distribution Comparison')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../figures/problem4/male_female_distribution.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 男女胎分布对比图已保存")
    
    # 可视化2：推荐时点方案
    fig, ax = plt.subplots(figsize=(12, 7))
    
    groups = [r['组别'] for r in female_recommendations]
    male_times = [r['男胎时点'] for r in female_recommendations]
    female_times = [r['女胎时点'] for r in female_recommendations]
    
    x = np.arange(len(groups))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, male_times, width, label='Male Fetus (Sex ID)', 
                   color='skyblue', edgecolor='black')
    bars2 = ax.bar(x + width/2, female_times, width, label='Female Fetus (Aneuploidy Screen)',
                   color='lightpink', edgecolor='black')
    
    # 标注数值
    for i, (m, f) in enumerate(zip(male_times, female_times)):
        ax.text(i - width/2, m + 0.3, f'{m:.1f}w', ha='center', va='bottom', fontsize=10)
        ax.text(i + width/2, f + 0.3, f'{f:.1f}w', ha='center', va='bottom', fontsize=10)
    
    ax.set_xlabel('BMI Group')
    ax.set_ylabel('Optimal NIPT Time (weeks)')
    ax.set_title('Optimal NIPT Time Points: Male vs Female Fetus')
    ax.set_xticks(x)
    ax.set_xticklabels([f'Group {g}' for g in groups])
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('../figures/problem4/timepoint_comparison.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 时点对比图已保存")
    
    # 可视化3：推荐方案表格（作为图片）
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.axis('tight')
    ax.axis('off')
    
    table_data = []
    table_data.append(['BMI Group', 'BMI Range', 'Male (weeks)', 'Female (weeks)', 'Advance (weeks)'])
    
    for rec in female_recommendations:
        table_data.append([
            f"Group {rec['组别']}",
            rec['BMI区间'],
            f"{rec['男胎时点']:.1f}",
            f"{rec['女胎时点']:.1f}",
            f"{rec['提前周数']:.1f}"
        ])
    
    table = ax.table(cellText=table_data, cellLoc='center', loc='center',
                    colWidths=[0.15, 0.25, 0.2, 0.2, 0.2])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2)
    
    # 表头加粗
    for i in range(5):
        table[(0, i)].set_facecolor('#4472C4')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # 斑马纹
    for i in range(1, len(table_data)):
        color = '#E7E6E6' if i % 2 == 0 else 'white'
        for j in range(5):
            table[(i, j)].set_facecolor(color)
    
    plt.title('Female Fetus NIPT Recommendations', fontsize=14, weight='bold', pad=20)
    plt.savefig('../figures/problem4/recommendation_table.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 推荐方案表格已保存")
    
    print("\n" + "="*80)
    print("问题4 分析完成！")
    print("="*80)

if __name__ == '__main__':
    main()
