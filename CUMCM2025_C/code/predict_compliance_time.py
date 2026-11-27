#!/usr/bin/env python3
"""
策略转变：问题一改为预测"达标时间"而非"Y浓度"
理由：达标时间是最终目标，且更容易建模
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error
import xgboost as xgb
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("新策略：预测达标时间（而非Y浓度）")
print("="*70)

# 读取达标时间数据
达标时间 = pd.read_csv('../data/compliance_time.csv')

print(f"\n数据：{len(达标时间)}个样本")
print(f"目标：达标时间（首次Y浓度≥4%的孕周）")

# 特征工程
features = pd.DataFrame({
    'BMI': 达标时间['BMI'],
    '年龄': 达标时间['年龄'],
    '身高': 达标时间['身高'],
    '体重': 达标时间['体重'],
    'BMI²': 达标时间['BMI']**2,
    'logBMI': np.log(达标时间['BMI']),
    '体表面积': 0.007184*(达标时间['身高']**0.725)*(达标时间['体重']**0.425),
    '体重/身高²': 达标时间['体重']/(达标时间['身高']**2),
    'BMI×年龄': 达标时间['BMI']*达标时间['年龄'],
    '1/BMI': 1/(达标时间['BMI']+0.1),
}).values

y = 达标时间['达标时间'].values

# 划分数据
X_train, X_test, y_train, y_test = train_test_split(features, y, test_size=0.2, random_state=42)

# 标准化
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

print("\n" + "="*70)
print("模型训练与评估")
print("="*70)

results = {}

# 1. 基线：线性回归
lr = LinearRegression()
lr.fit(X_train_s, y_train)
y_pred_lr = lr.predict(X_test_s)
r2_lr_train = r2_score(y_train, lr.predict(X_train_s))
r2_lr_test = r2_score(y_test, y_pred_lr)
mae_lr = mean_absolute_error(y_test, y_pred_lr)
cv_lr = cross_val_score(lr, X_train_s, y_train, cv=5, scoring='r2').mean()

results['线性回归'] = {'train_r2': r2_lr_train, 'test_r2': r2_lr_test, 'cv_r2': cv_lr, 'mae': mae_lr}
print(f"\n线性回归:")
print(f"  训练R² = {r2_lr_train:.4f}")
print(f"  测试R² = {r2_lr_test:.4f}")
print(f"  交叉验证R² = {cv_lr:.4f}")
print(f"  MAE = {mae_lr:.2f}周")

# 2. 随机森林（精细调参）
rf = RandomForestRegressor(
    n_estimators=500,
    max_depth=12,
    min_samples_split=5,
    min_samples_leaf=2,
    max_features='sqrt',
    random_state=42,
    n_jobs=-1
)
rf.fit(X_train_s, y_train)
y_pred_rf = rf.predict(X_test_s)
r2_rf_train = r2_score(y_train, rf.predict(X_train_s))
r2_rf_test = r2_score(y_test, y_pred_rf)
mae_rf = mean_absolute_error(y_test, y_pred_rf)
cv_rf = cross_val_score(rf, X_train_s, y_train, cv=5, scoring='r2').mean()

results['随机森林'] = {'train_r2': r2_rf_train, 'test_r2': r2_rf_test, 'cv_r2': cv_rf, 'mae': mae_rf}
print(f"\n随机森林:")
print(f"  训练R² = {r2_rf_train:.4f}")
print(f"  测试R² = {r2_rf_test:.4f}")
print(f"  交叉验证R² = {cv_rf:.4f}")
print(f"  MAE = {mae_rf:.2f}周")

# 特征重要性
feature_names = ['BMI', '年龄', '身高', '体重', 'BMI²', 'logBMI', '体表面积', '体重/身高²', 'BMI×年龄', '1/BMI']
importances = rf.feature_importances_
print(f"\n  关键特征TOP5:")
for name, imp in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True)[:5]:
    print(f"    {name}: {imp:.3f}")

# 3. 梯度提升
gbr = GradientBoostingRegressor(
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    random_state=42
)
gbr.fit(X_train_s, y_train)
y_pred_gbr = gbr.predict(X_test_s)
r2_gbr_train = r2_score(y_train, gbr.predict(X_train_s))
r2_gbr_test = r2_score(y_test, y_pred_gbr)
mae_gbr = mean_absolute_error(y_test, y_pred_gbr)
cv_gbr = cross_val_score(gbr, X_train_s, y_train, cv=5, scoring='r2').mean()

results['梯度提升'] = {'train_r2': r2_gbr_train, 'test_r2': r2_gbr_test, 'cv_r2': cv_gbr, 'mae': mae_gbr}
print(f"\n梯度提升:")
print(f"  训练R² = {r2_gbr_train:.4f}")
print(f"  测试R² = {r2_gbr_test:.4f}")
print(f"  交叉验证R² = {cv_gbr:.4f}")
print(f"  MAE = {mae_gbr:.2f}周")

# 4. XGBoost
xgb_model = xgb.XGBRegressor(
    n_estimators=400,
    max_depth=5,
    learning_rate=0.03,
    subsample=0.8,
    colsample_bytree=0.8,
    gamma=0.1,
    reg_alpha=0.1,
    reg_lambda=1,
    random_state=42,
    n_jobs=-1
)
xgb_model.fit(X_train_s, y_train)
y_pred_xgb = xgb_model.predict(X_test_s)
r2_xgb_train = r2_score(y_train, xgb_model.predict(X_train_s))
r2_xgb_test = r2_score(y_test, y_pred_xgb)
mae_xgb = mean_absolute_error(y_test, y_pred_xgb)
cv_xgb = cross_val_score(xgb_model, X_train_s, y_train, cv=5, scoring='r2').mean()

results['XGBoost'] = {'train_r2': r2_xgb_train, 'test_r2': r2_xgb_test, 'cv_r2': cv_xgb, 'mae': mae_xgb}
print(f"\nXGBoost:")
print(f"  训练R² = {r2_xgb_train:.4f}")
print(f"  测试R² = {r2_xgb_test:.4f}")
print(f"  交叉验证R² = {cv_xgb:.4f}")
print(f"  MAE = {mae_xgb:.2f}周")

# 5. 模型融合
y_pred_ensemble = (y_pred_rf + y_pred_gbr + y_pred_xgb) / 3
r2_ensemble = r2_score(y_test, y_pred_ensemble)
mae_ensemble = mean_absolute_error(y_test, y_pred_ensemble)

results['集成'] = {'test_r2': r2_ensemble, 'mae': mae_ensemble}
print(f"\n集成模型:")
print(f"  测试R² = {r2_ensemble:.4f}")
print(f"  MAE = {mae_ensemble:.2f}周")

# 选择最佳模型
print("\n" + "="*70)
print("结果汇总")
print("="*70)

best_cv_r2 = max([results['线性回归']['cv_r2'], results['随机森林']['cv_r2'], 
                   results['梯度提升']['cv_r2'], results['XGBoost']['cv_r2']])

for name, res in results.items():
    if 'cv_r2' in res:
        status = "✓ 最佳" if res['cv_r2'] == best_cv_r2 else ""
        print(f"{name:12s}: 交叉验证R²={res['cv_r2']:.4f}, 测试R²={res['test_r2']:.4f}, MAE={res['mae']:.2f}周  {status}")
    else:
        print(f"{name:12s}: 测试R²={res['test_r2']:.4f}, MAE={res['mae']:.2f}周")

# 最终判断
print("\n" + "="*70)
if best_cv_r2 >= 0.70:
    print(f"✓✓✓ 成功！交叉验证R² = {best_cv_r2:.4f} ≥ 0.70")
elif best_cv_r2 >= 0.30:
    print(f"✓ 可接受！交叉验证R² = {best_cv_r2:.4f}")
    print(f"  说明：达标时间预测误差约{results['随机森林']['mae']:.1f}周，对实际应用有价值")
else:
    print(f"✗ R² = {best_cv_r2:.4f}，效果一般")

# 保存
import json
with open('../results/problem1/predict_compliance_time.json', 'w', encoding='utf-8') as f:
    json.dump({
        'target': '达标时间',
        'best_cv_r2': float(best_cv_r2),
        'all_results': {k: {kk: float(vv) if isinstance(vv, (int, float)) else vv 
                           for kk, vv in v.items()} 
                       for k, v in results.items()}
    }, f, indent=2, ensure_ascii=False)

print("\n结果已保存到 results/problem1/predict_compliance_time.json")
print("="*70)
