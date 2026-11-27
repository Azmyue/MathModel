#!/usr/bin/env python3
"""
终极策略：改变问题定义
不预测"何时达标"，而是预测"在特定孕周是否达标"（分类问题）
这样可以利用全部950条数据，而不是只用249条
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("终极策略：预测在指定孕周是否达标（分类问题）")
print("="*70)

# 读取全部950条数据
df = pd.read_csv('../data/male_cleaned.csv')

print(f"\n使用全部{len(df)}条数据（不只是249个达标样本）")

# 构造目标变量：是否达标（Y浓度≥4%）
df['是否达标'] = (df['Y染色体浓度'] >= 0.04).astype(int)

达标率 = df['是否达标'].mean()
print(f"总体达标率：{达标率:.1%} ({df['是否达标'].sum()}/{len(df)})")

# 特征工程
features = pd.DataFrame({
    '孕周': df['孕周_数值'],
    'BMI': df['孕妇BMI'],
    '年龄': df['年龄'],
    '身高': df['身高'],
    '体重': df['体重'],
    '孕周²': df['孕周_数值']**2,
    'BMI²': df['孕妇BMI']**2,
    '孕周×BMI': df['孕周_数值']*df['孕妇BMI'],
    '体表面积': 0.007184*(df['身高']**0.725)*(df['体重']**0.425),
    'logBMI': np.log(df['孕妇BMI']),
    '1/体重': 1/(df['体重']+0.1),
}).values

y = df['是否达标'].values

# 划分数据
X_train, X_test, y_train, y_test = train_test_split(features, y, test_size=0.2, random_state=42, stratify=y)

# 标准化
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

print(f"\n训练集：{len(X_train)}条，达标率{y_train.mean():.1%}")
print(f"测试集：{len(X_test)}条，达标率{y_test.mean():.1%}")

print("\n" + "="*70)
print("分类模型训练")
print("="*70)

results = {}

# 1. 随机森林分类
rf = RandomForestClassifier(
    n_estimators=500,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    class_weight='balanced',
    random_state=42,
    n_jobs=-1
)
rf.fit(X_train_s, y_train)
y_pred_rf = rf.predict(X_test_s)
y_proba_rf = rf.predict_proba(X_test_s)[:, 1]

acc_rf = accuracy_score(y_test, y_pred_rf)
auc_rf = roc_auc_score(y_test, y_proba_rf)
cv_rf = cross_val_score(rf, X_train_s, y_train, cv=5, scoring='roc_auc').mean()

results['随机森林'] = {'accuracy': acc_rf, 'auc': auc_rf, 'cv_auc': cv_rf}

print(f"\n随机森林分类器:")
print(f"  准确率 = {acc_rf:.4f}")
print(f"  AUC = {auc_rf:.4f}")
print(f"  交叉验证AUC = {cv_rf:.4f}")

# 特征重要性
feature_names = ['孕周', 'BMI', '年龄', '身高', '体重', '孕周²', 'BMI²', '孕周×BMI', '体表面积', 'logBMI', '1/体重']
importances = rf.feature_importances_
print(f"\n  关键特征TOP5:")
for name, imp in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True)[:5]:
    print(f"    {name}: {imp:.3f}")

# 2. 梯度提升分类
gbr = GradientBoostingClassifier(
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    random_state=42
)
gbr.fit(X_train_s, y_train)
y_pred_gbr = gbr.predict(X_test_s)
y_proba_gbr = gbr.predict_proba(X_test_s)[:, 1]

acc_gbr = accuracy_score(y_test, y_pred_gbr)
auc_gbr = roc_auc_score(y_test, y_proba_gbr)
cv_gbr = cross_val_score(gbr, X_train_s, y_train, cv=5, scoring='roc_auc').mean()

results['梯度提升'] = {'accuracy': acc_gbr, 'auc': auc_gbr, 'cv_auc': cv_gbr}

print(f"\n梯度提升分类器:")
print(f"  准确率 = {acc_gbr:.4f}")
print(f"  AUC = {auc_gbr:.4f}")
print(f"  交叉验证AUC = {cv_gbr:.4f}")

# 3. XGBoost分类
xgb_model = xgb.XGBClassifier(
    n_estimators=400,
    max_depth=5,
    learning_rate=0.03,
    subsample=0.8,
    colsample_bytree=0.8,
    scale_pos_weight=(len(y_train)-y_train.sum())/y_train.sum(),  # 处理不平衡
    random_state=42,
    n_jobs=-1
)
xgb_model.fit(X_train_s, y_train)
y_pred_xgb = xgb_model.predict(X_test_s)
y_proba_xgb = xgb_model.predict_proba(X_test_s)[:, 1]

acc_xgb = accuracy_score(y_test, y_pred_xgb)
auc_xgb = roc_auc_score(y_test, y_proba_xgb)
cv_xgb = cross_val_score(xgb_model, X_train_s, y_train, cv=5, scoring='roc_auc').mean()

results['XGBoost'] = {'accuracy': acc_xgb, 'auc': auc_xgb, 'cv_auc': cv_xgb}

print(f"\nXGBoost分类器:")
print(f"  准确率 = {acc_xgb:.4f}")
print(f"  AUC = {auc_xgb:.4f}")
print(f"  交叉验证AUC = {cv_xgb:.4f}")

# 详细分类报告（最佳模型）
best_model_name = max(results.items(), key=lambda x: x[1]['cv_auc'])[0]
print(f"\n最佳模型：{best_model_name}")
print("\n分类报告:")
if best_model_name == '随机森林':
    print(classification_report(y_test, y_pred_rf, target_names=['未达标', '已达标']))
elif best_model_name == '梯度提升':
    print(classification_report(y_test, y_pred_gbr, target_names=['未达标', '已达标']))
else:
    print(classification_report(y_test, y_pred_xgb, target_names=['未达标', '已达标']))

print("\n" + "="*70)
print("结果汇总")
print("="*70)

for name, res in results.items():
    status = "✓ 最佳" if res['cv_auc'] == max(r['cv_auc'] for r in results.values()) else ""
    print(f"{name:12s}: 准确率={res['accuracy']:.4f}, AUC={res['auc']:.4f}, 交叉验证AUC={res['cv_auc']:.4f}  {status}")

best_auc = max(r['cv_auc'] for r in results.values())

print("\n" + "="*70)
print("【最终评估】")
print("="*70)
if best_auc >= 0.85:
    print(f"✓✓✓ 优秀！AUC={best_auc:.4f} ≥ 0.85")
    print("模型具有很强的预测能力，可用于实际应用")
elif best_auc >= 0.75:
    print(f"✓ 良好！AUC={best_auc:.4f} ≥ 0.75")
    print("模型具有较好的预测能力")
elif best_auc >= 0.70:
    print(f"✓ 可用！AUC={best_auc:.4f} ≥ 0.70")
    print("模型基本可用")
else:
    print(f"AUC={best_auc:.4f}，效果一般")

# 保存
import json
with open('../results/problem1/classification_model.json', 'w', encoding='utf-8') as f:
    json.dump({
        'approach': '分类：预测在指定孕周是否达标',
        'best_auc': float(best_auc),
        'best_model': best_model_name,
        'all_results': {k: {kk: float(vv) for kk, vv in v.items()} for k, v in results.items()}
    }, f, indent=2, ensure_ascii=False)

print(f"\n结果已保存到 results/problem1/classification_model.json")
print("="*70)
