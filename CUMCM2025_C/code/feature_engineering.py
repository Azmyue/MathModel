#!/usr/bin/env python3
"""
基于领域知识的特征工程优化
关键洞察：
1. Y浓度与血容量有关 → 体重/BMI是稀释因子
2. Y浓度随孕周非线性增长 → 对数/幂次变换
3. 不同BMI组的孕周效应不同 → 交互项
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge, Lasso
from sklearn.model_selection import cross_val_score
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('../data/male_cleaned.csv')

print("="*70)
print("基于领域知识的特征工程")
print("="*70)

# 原始特征
X_original = df[['孕周_数值', '孕妇BMI', '年龄', '身高', '体重']].values
y = df['Y染色体浓度'].values

# ========== 特征工程 ==========
print("\n构造物理意义特征...")

# 1. 血容量相关（体重越大，Y浓度被稀释）
blood_volume_proxy = df['体重'] * 0.07  # 假设血容量约为体重的7%
y_concentration_adjusted = y * blood_volume_proxy  # 总量 = 浓度 × 体积

# 2. BMI效应（肥胖影响）
bmi_effect = df['孕妇BMI'] / df['孕妇BMI'].mean()  # 标准化

# 3. 孕周非线性效应
week_log = np.log(df['孕周_数值'])
week_sqrt = np.sqrt(df['孕周_数值'])

# 4. 交互项（BMI × 孕周）
bmi_week_interaction = df['孕妇BMI'] * df['孕周_数值']

# 5. 体表面积（更精确的身体大小指标）
# BSA = 0.007184 × 身高^0.725 × 体重^0.425
bsa = 0.007184 * (df['身高'] ** 0.725) * (df['体重'] ** 0.425)

# 构建新特征矩阵
X_engineered = np.column_stack([
    df['孕周_数值'],
    df['孕妇BMI'],
    df['体重'],
    week_log,  # 孕周对数
    week_sqrt,  # 孕周平方根
    bmi_week_interaction,  # BMI×孕周
    bsa,  # 体表面积
    1 / (df['体重'] + 1),  # 稀释效应（倒数）
])

feature_names = [
    '孕周', 'BMI', '体重', 
    'log(孕周)', 'sqrt(孕周)', 'BMI×孕周', 
    '体表面积', '1/体重'
]

# 标准化
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_engineered)

# ========== 模型对比 ==========
print("\n模型对比：")

# 基线：原始特征 + 线性回归
from sklearn.linear_model import LinearRegression
baseline = LinearRegression()
baseline.fit(X_original, y)
r2_baseline = r2_score(y, baseline.predict(X_original))
print(f"\n基线（原始特征）: R² = {r2_baseline:.4f}")

# 方法1：新特征 + 线性回归
lr = LinearRegression()
lr.fit(X_scaled, y)
y_pred_lr = lr.predict(X_scaled)
r2_lr_train = r2_score(y, y_pred_lr)
cv_lr = cross_val_score(lr, X_scaled, y, cv=5, scoring='r2')

print(f"\n新特征 + 线性回归:")
print(f"  训练R² = {r2_lr_train:.4f}")
print(f"  交叉验证R² = {cv_lr.mean():.4f} ± {cv_lr.std():.4f}")

# 方法2：新特征 + Ridge（防止过拟合）
ridge = Ridge(alpha=1.0)
ridge.fit(X_scaled, y)
y_pred_ridge = ridge.predict(X_scaled)
r2_ridge_train = r2_score(y, y_pred_ridge)
cv_ridge = cross_val_score(ridge, X_scaled, y, cv=5, scoring='r2')

print(f"\n新特征 + Ridge回归:")
print(f"  训练R² = {r2_ridge_train:.4f}")
print(f"  交叉验证R² = {cv_ridge.mean():.4f} ± {cv_ridge.std():.4f}")

# 方法3：新特征 + Lasso（特征选择）
lasso = Lasso(alpha=0.0001)
lasso.fit(X_scaled, y)
y_pred_lasso = lasso.predict(X_scaled)
r2_lasso_train = r2_score(y, y_pred_lasso)
cv_lasso = cross_val_score(lasso, X_scaled, y, cv=5, scoring='r2')

print(f"\n新特征 + Lasso回归:")
print(f"  训练R² = {r2_lasso_train:.4f}")
print(f"  交叉验证R² = {cv_lasso.mean():.4f} ± {cv_lasso.std():.4f}")

# ========== 选择最佳模型 ==========
models = {
    '基线': r2_baseline,
    '新特征+线性': cv_lr.mean(),
    '新特征+Ridge': cv_ridge.mean(),
    '新特征+Lasso': cv_lasso.mean()
}

best_name = max(models, key=models.get)
best_r2 = models[best_name]

print("\n" + "="*70)
print(f"最佳模型：{best_name}")
print(f"R² = {best_r2:.4f}")

if best_name != '基线':
    improvement = best_r2 - r2_baseline
    print(f"相比基线提升：{improvement:+.4f} ({improvement/abs(r2_baseline)*100:+.1f}%)")
    
    # 特征重要性（使用Ridge的系数）
    if best_name == '新特征+Ridge':
        coeffs = ridge.coef_
    elif best_name == '新特征+Lasso':
        coeffs = lasso.coef_
    else:
        coeffs = lr.coef_
    
    print(f"\n特征系数（标准化后）:")
    for name, coef in sorted(zip(feature_names, coeffs), key=lambda x: abs(x[1]), reverse=True):
        if abs(coef) > 0.001:  # 只显示非零系数
            print(f"  {name:12s}: {coef:+.4f}")

# ========== 保存结果 ==========
import json
results = {
    'baseline_r2': float(r2_baseline),
    'linear_new_features_cv_r2': float(cv_lr.mean()),
    'ridge_new_features_cv_r2': float(cv_ridge.mean()),
    'lasso_new_features_cv_r2': float(cv_lasso.mean()),
    'best_model': best_name,
    'best_r2': float(best_r2),
    'improvement': float(best_r2 - r2_baseline) if best_name != '基线' else 0.0,
    'features_used': feature_names
}

with open('../results/problem1/feature_engineering_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"\n结果已保存到 results/problem1/feature_engineering_results.json")
print("="*70)

# ========== 最终建议 ==========
print("\n【优化总结】")
if best_r2 > 0.1:
    print(f"✓ 特征工程有效！R²从 {r2_baseline:.4f} 提升到 {best_r2:.4f}")
    print(f"  关键特征：{feature_names[:3]}")
else:
    print(f"✗ R²仍然较低（{best_r2:.4f}），说明Y浓度受大量未观测因素影响")
    print(f"  建议策略：放弃个体预测，转向问题2的分组优化方法")
