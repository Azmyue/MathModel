"""
数据探索性分析（EDA）- 全面检查数据质量

检查项：
1. 数据概览（行列数、列名、数据类型）
2. 缺失值统计
3. 异常值检测（箱线图法、3σ法）
4. 数据分布（偏态、峰度）
5. 相关性初探
6. 重复值检查
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re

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

print("="*80)
print("探索性数据分析（EDA）")
print("="*80)

# 读取数据
data_path = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/C题/附件.xlsx'

print("\n" + "="*80)
print("1. 男胎检测数据")
print("="*80)

df_male = pd.read_excel(data_path, sheet_name='男胎检测数据')
print(f"\n数据维度：{df_male.shape[0]} 行 × {df_male.shape[1]} 列")
print(f"\n列名：")
for i, col in enumerate(df_male.columns, 1):
    print(f"  {i:2d}. {col}")

print(f"\n数据类型：")
print(df_male.dtypes)

print(f"\n前5行数据：")
print(df_male.head())

# 缺失值统计
print(f"\n缺失值统计：")
missing = df_male.isnull().sum()
missing_pct = 100 * missing / len(df_male)
missing_df = pd.DataFrame({
    '列名': missing.index,
    '缺失数': missing.values,
    '缺失率%': missing_pct.values
})
print(missing_df[missing_df['缺失数'] > 0].to_string(index=False))

# 数值列统计
print(f"\n数值列描述性统计：")
numeric_cols = df_male.select_dtypes(include=[np.number]).columns
print(df_male[numeric_cols].describe().T)

# 添加孕周数值列
df_male['孕周_数值'] = df_male['检测孕周'].apply(parse_gestational_week)

# 关键变量分布
print(f"\nY染色体浓度分布：")
y_conc = df_male['Y染色体浓度'].dropna()
print(f"  样本数：{len(y_conc)}")
print(f"  均值：{y_conc.mean():.6f}")
print(f"  中位数：{y_conc.median():.6f}")
print(f"  标准差：{y_conc.std():.6f}")
print(f"  最小值：{y_conc.min():.6f}")
print(f"  最大值：{y_conc.max():.6f}")
print(f"  偏度：{y_conc.skew():.4f}")
print(f"  峰度：{y_conc.kurtosis():.4f}")

# 异常值检测（箱线图法）
Q1 = y_conc.quantile(0.25)
Q3 = y_conc.quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR
outliers_iqr = y_conc[(y_conc < lower_bound) | (y_conc > upper_bound)]
print(f"\n箱线图法异常值检测：")
print(f"  Q1={Q1:.6f}, Q3={Q3:.6f}, IQR={IQR:.6f}")
print(f"  下界={lower_bound:.6f}, 上界={upper_bound:.6f}")
print(f"  异常值数量：{len(outliers_iqr)} ({100*len(outliers_iqr)/len(y_conc):.2f}%)")

# 3σ法
mean_y = y_conc.mean()
std_y = y_conc.std()
outliers_3sigma = y_conc[(y_conc < mean_y - 3*std_y) | (y_conc > mean_y + 3*std_y)]
print(f"\n3σ法异常值检测：")
print(f"  μ={mean_y:.6f}, σ={std_y:.6f}")
print(f"  [μ-3σ, μ+3σ] = [{mean_y - 3*std_y:.6f}, {mean_y + 3*std_y:.6f}]")
print(f"  异常值数量：{len(outliers_3sigma)} ({100*len(outliers_3sigma)/len(y_conc):.2f}%)")

# 孕周分布
print(f"\n孕周分布：")
week_data = df_male['孕周_数值'].dropna()
print(f"  样本数：{len(week_data)}")
print(f"  范围：{week_data.min():.1f} - {week_data.max():.1f} 周")
print(f"  均值：{week_data.mean():.2f} ± {week_data.std():.2f} 周")

week_bins = [11, 13, 16, 20, 28]
week_labels = ['11-13周', '13-16周', '16-20周', '20-28周']
df_male['孕周段'] = pd.cut(df_male['孕周_数值'], bins=week_bins, labels=week_labels, include_lowest=True)
print(f"\n各孕周段样本分布：")
print(df_male['孕周段'].value_counts().sort_index())

# BMI分布
print(f"\nBMI分布：")
bmi_data = df_male['孕妇BMI'].dropna()
print(f"  样本数：{len(bmi_data)}")
print(f"  范围：{bmi_data.min():.1f} - {bmi_data.max():.1f}")
print(f"  均值：{bmi_data.mean():.2f} ± {bmi_data.std():.2f}")
print(f"\nBMI分类（WHO标准）：")
bmi_categories = pd.cut(bmi_data, 
                        bins=[0, 18.5, 24, 28, 100], 
                        labels=['偏瘦(<18.5)', '正常(18.5-24)', '超重(24-28)', '肥胖(≥28)'])
print(bmi_categories.value_counts())

# 重复值检查
print(f"\n重复值检查：")
duplicates = df_male.duplicated()
print(f"  完全重复行数：{duplicates.sum()}")

# 孕妇代码重复（同一孕妇多次检测）
print(f"  孕妇代码重复情况：")
code_counts = df_male['孕妇代码'].value_counts()
print(f"    唯一孕妇数：{len(code_counts)}")
print(f"    多次检测的孕妇数：{(code_counts > 1).sum()}")
print(f"    最多检测次数：{code_counts.max()}")

print("\n" + "="*80)
print("2. 女胎检测数据")
print("="*80)

df_female = pd.read_excel(data_path, sheet_name='女胎检测数据')
print(f"\n数据维度：{df_female.shape[0]} 行 × {df_female.shape[1]} 列")

print(f"\n列名：")
for i, col in enumerate(df_female.columns, 1):
    print(f"  {i:2d}. {col}")

# 检查女胎数据是否有Y染色体浓度列
if 'Y染色体浓度' in df_female.columns:
    print(f"\n✓ 女胎数据包含 'Y染色体浓度' 列")
    y_female = df_female['Y染色体浓度'].dropna()
    print(f"  样本数：{len(y_female)}")
    print(f"  均值：{y_female.mean():.6f}")
    print(f"  中位数：{y_female.median():.6f}")
    print(f"  范围：{y_female.min():.6f} - {y_female.max():.6f}")
else:
    print(f"\n✗ 女胎数据不包含 'Y染色体浓度' 列")
    print(f"  可能列名：{', '.join(df_female.columns[:10])}")

print(f"\n缺失值统计：")
missing_female = df_female.isnull().sum()
missing_pct_female = 100 * missing_female / len(df_female)
missing_df_female = pd.DataFrame({
    '列名': missing_female.index,
    '缺失数': missing_female.values,
    '缺失率%': missing_pct_female.values
})
print(missing_df_female[missing_df_female['缺失数'] > 0].to_string(index=False))

print("\n" + "="*80)
print("3. 数据质量建议")
print("="*80)

print("\n建议的数据预处理步骤：")
print("  1. 缺失值处理：")
print("     - Y染色体浓度缺失：删除（关键变量）")
print("     - 孕周缺失：删除（关键变量）")
print("     - BMI缺失：根据身高体重计算，若仍缺失则删除")
print("  ")
print("  2. 异常值处理：")
print("     - Y染色体浓度：检查是否为测量误差")
if len(outliers_iqr) > 0:
    print(f"       箱线图法检出 {len(outliers_iqr)} 个异常值，建议审查")
print("     - BMI：保留极端值（可能是真实肥胖）")
print("  ")
print("  3. 数据转换：")
print("     - 孕周：'11w+6' → 11.857（数值）")
print("     - 分组变量：BMI分组、孕周段分组")
print("  ")
print("  4. 特征工程：")
print("     - 计算达标时间（首次Y浓度≥4%的孕周）")
print("     - 计算BMI（若原始数据缺失）")

print("\n" + "="*80)
print("EDA完成！")
print("="*80)
