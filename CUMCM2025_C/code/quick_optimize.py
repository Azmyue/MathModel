#!/usr/bin/env python3
"""快速优化：并行测试多种方法"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, PowerTransformer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import r2_score
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('../data/male_cleaned.csv')

# 构造增强特征
X_eng = pd.DataFrame({
    '孕周': df['孕周_数值'],
    'BMI': df['孕妇BMI'],
    '体重': df['体重'],
    '孕周²': df['孕周_数值']**2,
    '孕周³': df['孕周_数值']**3,
    'log孕周': np.log(df['孕周_数值']),
    'BMI²': df['孕妇BMI']**2,
    'logBMI': np.log(df['孕妇BMI']),
    '孕周×BMI': df['孕周_数值']*df['孕妇BMI'],
    '孕周²×BMI': (df['孕周_数值']**2)*df['孕妇BMI'],
    '体表面积': 0.007184*(df['身高']**0.725)*(df['体重']**0.425),
    '1/体重': 1/(df['体重']+0.1),
    '孕周/BMI': df['孕周_数值']/(df['孕妇BMI']+0.1),
    '孕周×体重': df['孕周_数值']*df['体重'],
    'BMI/孕周': df['孕妇BMI']/(df['孕周_数值']+1),
}).values

y = df['Y染色体浓度'].values

# 划分数据
X_train, X_test, y_train, y_test = train_test_split(X_eng, y, test_size=0.2, random_state=42)

# 标准化
scaler = PowerTransformer()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

print("="*70)
print("快速优化测试")
print("="*70)

results = {}

# 1. 线性回归
lr = LinearRegression()
lr.fit(X_train_s, y_train)
r2_lr = r2_score(y_test, lr.predict(X_test_s))
results['线性回归'] = r2_lr
print(f"线性回归:       R²={r2_lr:.4f}")

# 2. Ridge
ridge = Ridge(alpha=10)
ridge.fit(X_train_s, y_train)
r2_ridge = r2_score(y_test, ridge.predict(X_test_s))
results['Ridge'] = r2_ridge
print(f"Ridge:          R²={r2_ridge:.4f}")

# 3. 随机森林
rf = RandomForestRegressor(n_estimators=200, max_depth=10, min_samples_split=10, random_state=42, n_jobs=-1)
rf.fit(X_train_s, y_train)
r2_rf = r2_score(y_test, rf.predict(X_test_s))
results['随机森林'] = r2_rf
print(f"随机森林:       R²={r2_rf:.4f}")

# 4. 梯度提升
gbr = GradientBoostingRegressor(n_estimators=200, max_depth=5, learning_rate=0.05, random_state=42)
gbr.fit(X_train_s, y_train)
r2_gbr = r2_score(y_test, gbr.predict(X_test_s))
results['梯度提升'] = r2_gbr
print(f"梯度提升:       R²={r2_gbr:.4f}")

# 5. XGBoost
xgb_model = xgb.XGBRegressor(n_estimators=300, max_depth=5, learning_rate=0.03, random_state=42, n_jobs=-1)
xgb_model.fit(X_train_s, y_train)
r2_xgb = r2_score(y_test, xgb_model.predict(X_test_s))
results['XGBoost'] = r2_xgb
print(f"XGBoost:        R²={r2_xgb:.4f}")

# 6. 混合模型（简单平均）
y_pred_ensemble = (rf.predict(X_test_s) + gbr.predict(X_test_s) + xgb_model.predict(X_test_s)) / 3
r2_ensemble = r2_score(y_test, y_pred_ensemble)
results['集成'] = r2_ensemble
print(f"集成(平均):     R²={r2_ensemble:.4f}")

print("\n" + "="*70)
best = max(results.items(), key=lambda x: x[1])
print(f"最佳模型: {best[0]} = {best[1]:.4f}")

if best[1] >= 0.70:
    print("✓✓✓ 达到目标R²≥0.70!")
else:
    print(f"✗ 未达标，距离目标还差 {0.70-best[1]:.4f}")
    
# 保存
import json
with open('../results/problem1/quick_optimization.json', 'w') as f:
    json.dump({'best': best[0], 'r2': float(best[1]), 'all': {k:float(v) for k,v in results.items()}}, f, indent=2)
    
print("结果已保存")
