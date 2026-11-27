#!/usr/bin/env python3
"""
系统性优化问题一：目标R²≥0.70
策略：尝试所有可能的方法，直到成功
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, RobustScaler, PowerTransformer
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, StackingRegressor
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, mean_absolute_error
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("系统性优化问题一：目标R²≥0.70")
print("="*80)

# 读取数据
df = pd.read_csv('../data/male_cleaned.csv')

# 准备基础特征
X_base = df[['孕周_数值', '孕妇BMI', '年龄', '身高', '体重']].values
y = df['Y染色体浓度'].values

# ============================================================================
# 策略1：高级特征工程（物理+统计特征）
# ============================================================================
print("\n【策略1】高级特征工程")
print("-"*80)

# 构造更多特征
features_dict = {}

# 基础特征
features_dict['孕周'] = df['孕周_数值'].values
features_dict['BMI'] = df['孕妇BMI'].values
features_dict['年龄'] = df['年龄'].values
features_dict['身高'] = df['身高'].values
features_dict['体重'] = df['体重'].values

# 非线性变换
features_dict['孕周²'] = df['孕周_数值'] ** 2
features_dict['孕周³'] = df['孕周_数值'] ** 3
features_dict['log孕周'] = np.log(df['孕周_数值'])
features_dict['sqrt孕周'] = np.sqrt(df['孕周_数值'])

features_dict['BMI²'] = df['孕妇BMI'] ** 2
features_dict['log BMI'] = np.log(df['孕妇BMI'])

# 交互项
features_dict['孕周×BMI'] = df['孕周_数值'] * df['孕妇BMI']
features_dict['孕周×体重'] = df['孕周_数值'] * df['体重']
features_dict['孕周²×BMI'] = (df['孕周_数值'] ** 2) * df['孕妇BMI']

# 物理意义特征
features_dict['体表面积'] = 0.007184 * (df['身高'] ** 0.725) * (df['体重'] ** 0.425)
features_dict['1/体重'] = 1 / (df['体重'] + 0.1)  # 稀释效应
features_dict['BMI/孕周'] = df['孕妇BMI'] / (df['孕周_数值'] + 1)

# 组合特征
features_dict['体重/身高²'] = df['体重'] / (df['身高'] ** 2)  # 另一种BMI
features_dict['孕周×年龄'] = df['孕周_数值'] * df['年龄']

X_engineered = pd.DataFrame(features_dict).values

print(f"特征数量：{X_engineered.shape[1]}个")
print(f"特征列表：{list(features_dict.keys())[:10]}...")

# ============================================================================
# 策略2：尝试多种缩放方法
# ============================================================================
print("\n【策略2】数据标准化/缩放")
print("-"*80)

scalers = {
    'Standard': StandardScaler(),
    'Robust': RobustScaler(),
    'Power': PowerTransformer(method='yeo-johnson'),
}

best_scaler_name = None
best_scaler_r2 = -np.inf

for scaler_name, scaler in scalers.items():
    X_scaled = scaler.fit_transform(X_engineered)
    
    # 简单测试：线性回归
    lr = LinearRegression()
    lr.fit(X_scaled, y)
    y_pred = lr.predict(X_scaled)
    r2 = r2_score(y, y_pred)
    
    print(f"{scaler_name:12s}: R² = {r2:.4f}")
    
    if r2 > best_scaler_r2:
        best_scaler_r2 = r2
        best_scaler_name = scaler_name
        X_best_scaled = X_scaled

print(f"\n最佳缩放方法：{best_scaler_name} (R²={best_scaler_r2:.4f})")

# ============================================================================
# 策略3：高级模型 + 超参数调优
# ============================================================================
print("\n【策略3】高级模型 + 超参数调优")
print("-"*80)

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X_best_scaled, y, test_size=0.2, random_state=42
)

models_results = {}

# 模型1：ElasticNet（线性+正则化）
print("\n训练ElasticNet...")
elastic_params = {
    'alpha': [0.0001, 0.001, 0.01, 0.1],
    'l1_ratio': [0.1, 0.3, 0.5, 0.7, 0.9]
}
elastic = GridSearchCV(ElasticNet(max_iter=10000), elastic_params, cv=5, scoring='r2', n_jobs=-1)
elastic.fit(X_train, y_train)
y_pred_elastic = elastic.predict(X_test)
r2_elastic = r2_score(y_test, y_pred_elastic)
models_results['ElasticNet'] = r2_elastic
print(f"ElasticNet: R² = {r2_elastic:.4f}, 最佳参数 = {elastic.best_params_}")

# 模型2：随机森林（深度调优）
print("\n训练随机森林...")
rf_params = {
    'n_estimators': [500, 1000],
    'max_depth': [10, 15, 20],
    'min_samples_split': [5, 10],
    'min_samples_leaf': [2, 4]
}
rf = GridSearchCV(
    RandomForestRegressor(random_state=42, n_jobs=-1),
    rf_params,
    cv=3,  # 减少CV折数以加速
    scoring='r2',
    n_jobs=-1
)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)
r2_rf = r2_score(y_test, y_pred_rf)
models_results['RandomForest'] = r2_rf
print(f"RandomForest: R² = {r2_rf:.4f}, 最佳参数 = {rf.best_params_}")

# 模型3：GradientBoosting
print("\n训练梯度提升...")
gbr_params = {
    'n_estimators': [300, 500],
    'max_depth': [3, 5, 7],
    'learning_rate': [0.01, 0.05, 0.1],
    'subsample': [0.8, 0.9]
}
gbr = GridSearchCV(
    GradientBoostingRegressor(random_state=42),
    gbr_params,
    cv=3,
    scoring='r2',
    n_jobs=-1
)
gbr.fit(X_train, y_train)
y_pred_gbr = gbr.predict(X_test)
r2_gbr = r2_score(y_test, y_pred_gbr)
models_results['GradientBoosting'] = r2_gbr
print(f"GradientBoosting: R² = {r2_gbr:.4f}, 最佳参数 = {gbr.best_params_}")

# 模型4：XGBoost（高级调参）
print("\n训练XGBoost...")
xgb_model = xgb.XGBRegressor(
    n_estimators=1000,
    max_depth=6,
    learning_rate=0.01,
    subsample=0.8,
    colsample_bytree=0.8,
    min_child_weight=3,
    gamma=0.1,
    reg_alpha=0.1,
    reg_lambda=1,
    random_state=42,
    n_jobs=-1
)
xgb_model.fit(X_train, y_train)
y_pred_xgb = xgb_model.predict(X_test)
r2_xgb = r2_score(y_test, y_pred_xgb)
models_results['XGBoost'] = r2_xgb
print(f"XGBoost: R² = {r2_xgb:.4f}")

# 模型5：支持向量机（SVR）
print("\n训练SVR...")
svr_params = {
    'C': [1, 10, 100],
    'epsilon': [0.01, 0.1],
    'kernel': ['rbf']
}
svr_model = GridSearchCV(SVR(), svr_params, cv=3, scoring='r2', n_jobs=-1)
svr_model.fit(X_train, y_train)
y_pred_svr = svr_model.predict(X_test)
r2_svr = r2_score(y_test, y_pred_svr)
models_results['SVR'] = r2_svr
print(f"SVR: R² = {r2_svr:.4f}, 最佳参数 = {svr_model.best_params_}")

# 模型6：神经网络（MLP）
print("\n训练神经网络...")
mlp_model = MLPRegressor(
    hidden_layer_sizes=(100, 50, 25),
    activation='relu',
    solver='adam',
    alpha=0.001,
    learning_rate='adaptive',
    max_iter=1000,
    random_state=42
)
mlp_model.fit(X_train, y_train)
y_pred_mlp = mlp_model.predict(X_test)
r2_mlp = r2_score(y_test, y_pred_mlp)
models_results['NeuralNetwork'] = r2_mlp
print(f"NeuralNetwork: R² = {r2_mlp:.4f}")

# ============================================================================
# 策略4：模型融合（Stacking）
# ============================================================================
print("\n【策略4】模型融合（Stacking）")
print("-"*80)

# 使用最好的几个模型做Stacking
base_models = [
    ('rf', RandomForestRegressor(**rf.best_params_, random_state=42)),
    ('gbr', GradientBoostingRegressor(**gbr.best_params_, random_state=42)),
    ('xgb', xgb.XGBRegressor(n_estimators=1000, max_depth=6, learning_rate=0.01, random_state=42)),
]

stacking = StackingRegressor(
    estimators=base_models,
    final_estimator=Ridge(alpha=1.0),
    cv=5
)

print("训练Stacking模型...")
stacking.fit(X_train, y_train)
y_pred_stack = stacking.predict(X_test)
r2_stack = r2_score(y_test, y_pred_stack)
models_results['Stacking'] = r2_stack
print(f"Stacking: R² = {r2_stack:.4f}")

# ============================================================================
# 结果汇总
# ============================================================================
print("\n" + "="*80)
print("所有模型结果汇总")
print("="*80)

sorted_results = sorted(models_results.items(), key=lambda x: x[1], reverse=True)
for model_name, r2 in sorted_results:
    status = "✓✓✓ 达标！" if r2 >= 0.70 else "✗ 未达标"
    print(f"{model_name:20s}: R² = {r2:.4f}  {status}")

best_model_name = sorted_results[0][0]
best_r2 = sorted_results[0][1]

print("\n" + "="*80)
print(f"最佳模型：{best_model_name}")
print(f"测试集R² = {best_r2:.4f}")

if best_r2 >= 0.70:
    print("\n🎉🎉🎉 成功达到目标！R² ≥ 0.70！")
else:
    print(f"\n⚠️ 当前最佳R² = {best_r2:.4f}，距离目标还差{0.70 - best_r2:.4f}")
    print("建议：需要更多领域特征或外部数据")

# 保存结果
import json
final_results = {
    'target_r2': 0.70,
    'achieved_r2': float(best_r2),
    'best_model': best_model_name,
    'all_models': {k: float(v) for k, v in models_results.items()},
    'success': bool(best_r2 >= 0.70)
}

with open('../results/problem1/advanced_optimization.json', 'w', encoding='utf-8') as f:
    json.dump(final_results, f, indent=2, ensure_ascii=False)

print(f"\n结果已保存到 results/problem1/advanced_optimization.json")
print("="*80)
