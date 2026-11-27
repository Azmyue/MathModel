#!/usr/bin/env python3
"""
优化问题1的模型：使用集成学习和非线性方法
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import cross_val_score
from sklearn.metrics import r2_score
from sklearn.linear_model import LinearRegression
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('../data/male_cleaned.csv')

X = df[['孕周_数值', '孕妇BMI', '年龄', '身高', '体重']].values
y = df['Y染色体浓度'].values

print("="*70)
print("问题1模型优化：集成学习方法")
print("="*70)

# 基线：普通线性回归
baseline = LinearRegression()
baseline.fit(X, y)
y_pred_baseline = baseline.predict(X)
r2_baseline = r2_score(y, y_pred_baseline)
print(f"\n基线（多元线性回归）: R² = {r2_baseline:.4f}")

# 优化1：随机森林（调参）
print("\n优化方法1：随机森林")
rf = RandomForestRegressor(
    n_estimators=300,
    max_depth=8,
    min_samples_split=10,
    min_samples_leaf=5,
    random_state=42
)
rf.fit(X, y)
y_pred_rf = rf.predict(X)
r2_rf_train = r2_score(y, y_pred_rf)
cv_scores_rf = cross_val_score(rf, X, y, cv=5, scoring='r2')

print(f"  训练R² = {r2_rf_train:.4f}")
print(f"  5折交叉验证R² = {cv_scores_rf.mean():.4f} ± {cv_scores_rf.std():.4f}")

# 优化2：梯度提升树
print("\n优化方法2：梯度提升树")
gbr = GradientBoostingRegressor(
    n_estimators=200,
    max_depth=5,
    learning_rate=0.05,
    min_samples_split=20,
    subsample=0.8,
    random_state=42
)
gbr.fit(X, y)
y_pred_gbr = gbr.predict(X)
r2_gbr_train = r2_score(y, y_pred_gbr)
cv_scores_gbr = cross_val_score(gbr, X, y, cv=5, scoring='r2')

print(f"  训练R² = {r2_gbr_train:.4f}")
print(f"  5折交叉验证R² = {cv_scores_gbr.mean():.4f} ± {cv_scores_gbr.std():.4f}")

# 优化3：XGBoost
print("\n优化方法3：XGBoost")
xgb_model = xgb.XGBRegressor(
    n_estimators=200,
    max_depth=4,
    learning_rate=0.03,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42
)
xgb_model.fit(X, y)
y_pred_xgb = xgb_model.predict(X)
r2_xgb_train = r2_score(y, y_pred_xgb)
cv_scores_xgb = cross_val_score(xgb_model, X, y, cv=5, scoring='r2')

print(f"  训练R² = {r2_xgb_train:.4f}")
print(f"  5折交叉验证R² = {cv_scores_xgb.mean():.4f} ± {cv_scores_xgb.std():.4f}")

# 选择最佳模型（基于交叉验证）
models_cv = {
    '线性回归': r2_baseline,  # 没有CV，用训练R²
    '随机森林': cv_scores_rf.mean(),
    '梯度提升': cv_scores_gbr.mean(),
    'XGBoost': cv_scores_xgb.mean()
}

best_name = max(models_cv, key=models_cv.get)
best_r2 = models_cv[best_name]

print("\n" + "="*70)
print(f"最佳模型：{best_name}")
print(f"交叉验证R² = {best_r2:.4f}")

# 提升幅度
if best_name != '线性回归':
    improvement = best_r2 - r2_baseline
    improvement_pct = improvement / abs(r2_baseline) * 100
    print(f"相比基线提升：{improvement:+.4f} ({improvement_pct:+.1f}%)")

# 特征重要性（最佳模型）
if best_name == '随机森林':
    best_model = rf
    importances = rf.feature_importances_
elif best_name == '梯度提升':
    best_model = gbr
    importances = gbr.feature_importances_
elif best_name == 'XGBoost':
    best_model = xgb_model
    importances = xgb_model.feature_importances_
else:
    importances = None

if importances is not None:
    print(f"\n特征重要性：")
    feature_names = ['孕周', 'BMI', '年龄', '身高', '体重']
    for name, imp in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True):
        print(f"  {name}: {imp:.3f}")

# 保存结果
import json
results = {
    'baseline_r2': float(r2_baseline),
    'rf_cv_r2': float(cv_scores_rf.mean()),
    'rf_cv_std': float(cv_scores_rf.std()),
    'gbr_cv_r2': float(cv_scores_gbr.mean()),
    'gbr_cv_std': float(cv_scores_gbr.std()),
    'xgb_cv_r2': float(cv_scores_xgb.mean()),
    'xgb_cv_std': float(cv_scores_xgb.std()),
    'best_model': best_name,
    'best_r2': float(best_r2)
}

if importances is not None:
    results['feature_importance'] = {name: float(imp) for name, imp in zip(feature_names, importances)}

with open('../results/problem1/optimized_models.json', 'w') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"\n结果已保存到 results/problem1/optimized_models.json")
print("="*70)
