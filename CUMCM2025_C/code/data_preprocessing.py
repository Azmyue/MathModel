"""
数据预处理方案 - 基于EDA结果

处理内容：
1. 缺失值处理
2. 异常值处理（保守策略）
3. 数据转换和特征工程
4. 生成清洗后的数据集
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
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

print("="*80)
print("数据预处理")
print("="*80)

data_path = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/C题/附件.xlsx'

# ============================================================================
# 男胎数据预处理
# ============================================================================
print("\n[1/4] 读取男胎数据...")
df_male = pd.read_excel(data_path, sheet_name='男胎检测数据')
print(f"  原始数据：{df_male.shape[0]} 行 × {df_male.shape[1]} 列")

print("\n[2/4] 数据清洗...")

# 1. 孕周转换
df_male['孕周_数值'] = df_male['检测孕周'].apply(parse_gestational_week)

# 2. 删除关键变量缺失的行
before_drop = len(df_male)
df_male_clean = df_male[
    (df_male['Y染色体浓度'].notna()) & 
    (df_male['孕周_数值'].notna()) &
    (df_male['Y染色体浓度'] > 0)  # Y浓度必须为正
].copy()
after_drop = len(df_male_clean)
print(f"  删除Y浓度/孕周缺失：{before_drop} → {after_drop} ({100*(before_drop-after_drop)/before_drop:.1f}% 删除)")

# 3. BMI缺失值填充（用身高体重计算）
bmi_missing = df_male_clean['孕妇BMI'].isna().sum()
if bmi_missing > 0:
    print(f"  BMI缺失：{bmi_missing} 条")
    # 计算 BMI = 体重(kg) / (身高(m))^2
    mask = df_male_clean['孕妇BMI'].isna() & df_male_clean['身高'].notna() & df_male_clean['体重'].notna()
    df_male_clean.loc[mask, '孕妇BMI'] = df_male_clean.loc[mask, '体重'] / (df_male_clean.loc[mask, '身高'] / 100) ** 2
    print(f"  通过身高体重计算填充：{mask.sum()} 条")

# 删除仍然缺失BMI的行
df_male_clean = df_male_clean[df_male_clean['孕妇BMI'].notna()].copy()
print(f"  最终保留：{len(df_male_clean)} 行")

# 4. 异常值处理（保守策略：仅标记，不删除）
y_conc = df_male_clean['Y染色体浓度']
Q1 = y_conc.quantile(0.25)
Q3 = y_conc.quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

df_male_clean['Y浓度异常'] = (y_conc < lower_bound) | (y_conc > upper_bound)
outliers_count = df_male_clean['Y浓度异常'].sum()
print(f"  Y浓度异常值标记：{outliers_count} 条 ({100*outliers_count/len(df_male_clean):.2f}%)")
print(f"  策略：保留异常值（可能是真实极端情况），仅标记供后续分析参考")

# 5. 特征工程
print("\n[3/4] 特征工程...")

# 孕周段
week_bins = [0, 13, 16, 20, 28, 100]
week_labels = ['<13周', '13-16周', '16-20周', '20-28周', '>28周']
df_male_clean['孕周段'] = pd.cut(df_male_clean['孕周_数值'], bins=week_bins, labels=week_labels)

# BMI分类
bmi_bins = [0, 18.5, 24, 28, 100]
bmi_labels = ['偏瘦', '正常', '超重', '肥胖']
df_male_clean['BMI分类'] = pd.cut(df_male_clean['孕妇BMI'], bins=bmi_bins, labels=bmi_labels)

# 达标标志（Y浓度≥4%）
df_male_clean['达标'] = df_male_clean['Y染色体浓度'] >= 0.04

# 计算每位孕妇的达标时间（首次≥4%）
达标时间 = df_male_clean[df_male_clean['达标']].groupby('孕妇代码').agg({
    '孕周_数值': 'min',
    '孕妇BMI': 'first',
    '年龄': 'first',
    '身高': 'first',
    '体重': 'first',
    'BMI分类': 'first'
}).reset_index()
达标时间.columns = ['孕妇代码', '达标时间', 'BMI', '年龄', '身高', '体重', 'BMI分类']

print(f"  ✓ 添加孕周段、BMI分类、达标标志")
print(f"  ✓ 计算达标时间：{len(达标时间)} 位孕妇")

# 保存清洗后的数据
print("\n[4/4] 保存清洗数据...")
df_male_clean.to_csv('../data/male_cleaned.csv', index=False, encoding='utf-8-sig')
达标时间.to_csv('../data/compliance_time.csv', index=False, encoding='utf-8-sig')
print(f"  ✓ 男胎清洗数据：../data/male_cleaned.csv ({len(df_male_clean)} 行)")
print(f"  ✓ 达标时间数据：../data/compliance_time.csv ({len(达标时间)} 行)")

# ============================================================================
# 女胎数据预处理
# ============================================================================
print("\n" + "="*80)
print("女胎数据预处理")
print("="*80)

df_female = pd.read_excel(data_path, sheet_name='女胎检测数据')
print(f"  原始数据：{df_female.shape[0]} 行 × {df_female.shape[1]} 列")

# 注意：女胎数据没有'Y染色体浓度'和'Y染色体的Z值'列（正常现象）
df_female['孕周_数值'] = df_female['检测孕周'].apply(parse_gestational_week)

# 删除孕周缺失
df_female_clean = df_female[df_female['孕周_数值'].notna()].copy()

# BMI处理
bmi_missing = df_female_clean['孕妇BMI'].isna().sum()
if bmi_missing > 0:
    mask = df_female_clean['孕妇BMI'].isna() & df_female_clean['身高'].notna() & df_female_clean['体重'].notna()
    df_female_clean.loc[mask, '孕妇BMI'] = df_female_clean.loc[mask, '体重'] / (df_female_clean.loc[mask, '身高'] / 100) ** 2

df_female_clean = df_female_clean[df_female_clean['孕妇BMI'].notna()].copy()
print(f"  清洗后：{len(df_female_clean)} 行")

# 特征工程
df_female_clean['孕周段'] = pd.cut(df_female_clean['孕周_数值'], bins=week_bins, labels=week_labels)
df_female_clean['BMI分类'] = pd.cut(df_female_clean['孕妇BMI'], bins=bmi_bins, labels=bmi_labels)

df_female_clean.to_csv('../data/female_cleaned.csv', index=False, encoding='utf-8-sig')
print(f"  ✓ 女胎清洗数据：../data/female_cleaned.csv")

# ============================================================================
# 数据质量报告
# ============================================================================
print("\n" + "="*80)
print("数据质量报告")
print("="*80)

report = {
    'male': {
        'original_rows': int(len(df_male)),
        'cleaned_rows': int(len(df_male_clean)),
        'retention_rate': float(len(df_male_clean) / len(df_male)),
        'outliers_flagged': int(outliers_count),
        'unique_women': int(df_male_clean['孕妇代码'].nunique()),
        'compliance_women': int(len(达标时间)),
        'statistics': {
            'y_concentration': {
                'mean': float(df_male_clean['Y染色体浓度'].mean()),
                'std': float(df_male_clean['Y染色体浓度'].std()),
                'min': float(df_male_clean['Y染色体浓度'].min()),
                'max': float(df_male_clean['Y染色体浓度'].max())
            },
            'gestational_week': {
                'mean': float(df_male_clean['孕周_数值'].mean()),
                'std': float(df_male_clean['孕周_数值'].std()),
                'min': float(df_male_clean['孕周_数值'].min()),
                'max': float(df_male_clean['孕周_数值'].max())
            },
            'bmi': {
                'mean': float(df_male_clean['孕妇BMI'].mean()),
                'std': float(df_male_clean['孕妇BMI'].std()),
                'min': float(df_male_clean['孕妇BMI'].min()),
                'max': float(df_male_clean['孕妇BMI'].max())
            }
        }
    },
    'female': {
        'original_rows': int(len(df_female)),
        'cleaned_rows': int(len(df_female_clean)),
        'retention_rate': float(len(df_female_clean) / len(df_female)),
        'unique_women': int(df_female_clean['孕妇代码'].nunique())
    }
}

with open('../data/data_quality_report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

print("\n男胎数据：")
print(f"  原始行数：{report['male']['original_rows']}")
print(f"  清洗后行数：{report['male']['cleaned_rows']}")
print(f"  保留率：{report['male']['retention_rate']:.1%}")
print(f"  唯一孕妇：{report['male']['unique_women']}")
print(f"  达标孕妇：{report['male']['compliance_women']}")

print("\n女胎数据：")
print(f"  原始行数：{report['female']['original_rows']}")
print(f"  清洗后行数：{report['female']['cleaned_rows']}")
print(f"  保留率：{report['female']['retention_rate']:.1%}")
print(f"  唯一孕妇：{report['female']['unique_women']}")

print("\n" + "="*80)
print("预处理完成！")
print("清洗后的数据已保存到 ../data/ 目录")
print("="*80)
