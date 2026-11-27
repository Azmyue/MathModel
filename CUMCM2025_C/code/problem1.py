"""
CUMCM2025 C题 - 问题1：Y染色体浓度相关性分析与回归建模

输入：男胎检测数据（Excel）
输出：
  - 相关性分析结果
  - 回归模型参数
  - 可视化图表
  - 统计检验结果
"""

import sys
import warnings
warnings.filterwarnings('ignore')

# 尝试导入必要的包
try:
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    import seaborn as sns
    from scipy import stats
    from sklearn.linear_model import LinearRegression
    from sklearn.preprocessing import PolynomialFeatures
    from sklearn.metrics import r2_score, mean_squared_error
    import re
    import json
except ImportError as e:
    print(f"缺少必要的Python包: {e}")
    print("请运行: pip install pandas numpy matplotlib seaborn scipy scikit-learn openpyxl")
    sys.exit(1)

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100

def parse_gestational_week(week_str):
    """将'11w+6'格式转换为数值（周）"""
    if pd.isna(week_str):
        return np.nan
    match = re.match(r'(\d+)w\+(\d+)', str(week_str))
    if match:
        weeks = int(match.group(1))
        days = int(match.group(2))
        return weeks + days / 7.0
    return np.nan

def main():
    print("="*80)
    print("问题1：Y染色体浓度相关性分析与回归建模")
    print("="*80)
    
    # 1. 读取数据
    print("\n[1/6] 读取数据...")
    data_path = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/C题/附件.xlsx'
    try:
        df = pd.read_excel(data_path, sheet_name='男胎检测数据')
        print(f"  ✓ 读取成功：{df.shape[0]} 行 × {df.shape[1]} 列")
    except Exception as e:
        print(f"  ✗ 读取失败: {e}")
        return
    
    # 2. 数据预处理
    print("\n[2/6] 数据预处理...")
    df['孕周_数值'] = df['检测孕周'].apply(parse_gestational_week)
    
    # 剔除无效数据
    df_clean = df[
        (df['Y染色体浓度'].notna()) & 
        (df['Y染色体浓度'] > 0) &
        (df['孕周_数值'].notna()) &
        (df['孕妇BMI'].notna())
    ].copy()
    
    print(f"  ✓ 有效样本：{len(df_clean)} 条")
    print(f"  ✓ 孕周范围：{df_clean['孕周_数值'].min():.1f} - {df_clean['孕周_数值'].max():.1f} 周")
    print(f"  ✓ BMI范围：{df_clean['孕妇BMI'].min():.1f} - {df_clean['孕妇BMI'].max():.1f}")
    print(f"  ✓ Y浓度范围：{df_clean['Y染色体浓度'].min():.4f} - {df_clean['Y染色体浓度'].max():.4f}")
    
    # 3. 描述性统计
    print("\n[3/6] 描述性统计...")
    key_vars = ['孕周_数值', '孕妇BMI', 'Y染色体浓度', '年龄', '身高', '体重']
    desc_stats = df_clean[key_vars].describe()
    print(desc_stats.round(4))
    
    # 保存统计结果
    desc_stats.to_csv('../results/problem1/descriptive_stats.csv')
    
    # 4. 相关性分析
    print("\n[4/6] 相关性分析...")
    
    # Pearson相关系数
    corr_pearson = {}
    for var in ['孕周_数值', '孕妇BMI', '年龄', '身高', '体重']:
        r, p = stats.pearsonr(df_clean[var], df_clean['Y染色体浓度'])
        corr_pearson[var] = {'r': r, 'p': p}
        sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
        print(f"  {var:12s}: r={r:7.4f}, p={p:.4e} {sig}")
    
    # 保存相关性结果
    with open('../results/problem1/correlation.json', 'w', encoding='utf-8') as f:
        json.dump(corr_pearson, f, indent=2, ensure_ascii=False)
    
    # 5. 回归建模
    print("\n[5/6] 回归建模...")
    
    X_features = df_clean[['孕周_数值', '孕妇BMI', '年龄', '身高', '体重']]
    y = df_clean['Y染色体浓度']
    
    # 多元线性回归
    model_lr = LinearRegression()
    model_lr.fit(X_features, y)
    y_pred_lr = model_lr.predict(X_features)
    r2_lr = r2_score(y, y_pred_lr)
    rmse_lr = np.sqrt(mean_squared_error(y, y_pred_lr))
    
    print(f"\n  多元线性回归:")
    print(f"    R² = {r2_lr:.4f}")
    print(f"    RMSE = {rmse_lr:.6f}")
    print(f"    系数：")
    for feat, coef in zip(X_features.columns, model_lr.coef_):
        print(f"      {feat:12s}: {coef:10.6f}")
    print(f"      截距: {model_lr.intercept_:10.6f}")
    
    # 多项式回归（孕周和BMI的2次项）
    X_poly_base = df_clean[['孕周_数值', '孕妇BMI']]
    poly = PolynomialFeatures(degree=2)
    X_poly = poly.fit_transform(X_poly_base)
    
    model_poly = LinearRegression()
    model_poly.fit(X_poly, y)
    y_pred_poly = model_poly.predict(X_poly)
    r2_poly = r2_score(y, y_pred_poly)
    rmse_poly = np.sqrt(mean_squared_error(y, y_pred_poly))
    
    print(f"\n  多项式回归（2次）:")
    print(f"    R² = {r2_poly:.4f}")
    print(f"    RMSE = {rmse_poly:.6f}")
    
    # 保存模型结果
    results = {
        'linear_regression': {
            'r2': float(r2_lr),
            'rmse': float(rmse_lr),
            'coefficients': {feat: float(coef) for feat, coef in zip(X_features.columns, model_lr.coef_)},
            'intercept': float(model_lr.intercept_)
        },
        'polynomial_regression': {
            'r2': float(r2_poly),
            'rmse': float(rmse_poly),
            'degree': 2
        }
    }
    
    with open('../results/problem1/regression_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    # 6. 可视化
    print("\n[6/6] 生成可视化图表...")
    
    # 图1: 相关性热力图
    fig, ax = plt.subplots(figsize=(10, 8))
    corr_matrix = df_clean[key_vars].corr()
    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='coolwarm', center=0, 
                square=True, linewidths=1, cbar_kws={"shrink": 0.8}, ax=ax)
    ax.set_title('Correlation Heatmap', fontsize=14, pad=20)
    plt.tight_layout()
    plt.savefig('../figures/problem1/correlation_heatmap.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 相关性热力图已保存")
    
    # 图2: 散点图矩阵（简化版）
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Y浓度 vs 孕周
    axes[0, 0].scatter(df_clean['孕周_数值'], df_clean['Y染色体浓度'], alpha=0.5, s=20)
    axes[0, 0].set_xlabel('Gestational Week')
    axes[0, 0].set_ylabel('Y Chromosome Concentration')
    axes[0, 0].set_title(f"r = {corr_pearson['孕周_数值']['r']:.3f}")
    
    # Y浓度 vs BMI
    axes[0, 1].scatter(df_clean['孕妇BMI'], df_clean['Y染色体浓度'], alpha=0.5, s=20, color='orange')
    axes[0, 1].set_xlabel('BMI')
    axes[0, 1].set_ylabel('Y Chromosome Concentration')
    axes[0, 1].set_title(f"r = {corr_pearson['孕妇BMI']['r']:.3f}")
    
    # Y浓度 vs 年龄
    axes[1, 0].scatter(df_clean['年龄'], df_clean['Y染色体浓度'], alpha=0.5, s=20, color='green')
    axes[1, 0].set_xlabel('Age')
    axes[1, 0].set_ylabel('Y Chromosome Concentration')
    axes[1, 0].set_title(f"r = {corr_pearson['年龄']['r']:.3f}")
    
    # 回归拟合：实际值 vs 预测值
    axes[1, 1].scatter(y, y_pred_poly, alpha=0.5, s=20, color='purple')
    axes[1, 1].plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2)
    axes[1, 1].set_xlabel('Actual Y Concentration')
    axes[1, 1].set_ylabel('Predicted Y Concentration')
    axes[1, 1].set_title(f"Polynomial Regression (R² = {r2_poly:.3f})")
    
    plt.tight_layout()
    plt.savefig('../figures/problem1/scatter_matrix.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 散点图矩阵已保存")
    
    # 图3: 分布图
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    for i, var in enumerate(key_vars):
        row = i // 3
        col = i % 3
        axes[row, col].hist(df_clean[var], bins=30, edgecolor='black', alpha=0.7)
        axes[row, col].set_xlabel(var)
        axes[row, col].set_ylabel('Frequency')
        axes[row, col].set_title(f'{var} Distribution')
    
    plt.tight_layout()
    plt.savefig('../figures/problem1/distributions.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 分布图已保存")
    
    print("\n" + "="*80)
    print("问题1 分析完成！")
    print("结果保存在:")
    print("  - results/problem1/")
    print("  - figures/problem1/")
    print("="*80)

if __name__ == '__main__':
    main()
