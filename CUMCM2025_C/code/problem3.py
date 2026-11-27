"""
CUMCM2025 C题 - 问题3：多因素综合优化

输入：男胎检测数据
输出：
  - 随机森林/XGBoost预测模型
  - 多目标优化结果（Pareto前沿）
  - 特征重要性分析
"""

import sys
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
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

def calculate_risk(predicted_times, nipt_time):
    """计算总风险"""
    risk = 0
    for w in predicted_times:
        if nipt_time < w:
            if w <= 12:
                risk += 1
            elif w < 28:
                risk += 3
            else:
                risk += 10
    return risk

def calculate_compliance(predicted_times, nipt_time):
    """计算达标比例"""
    return np.mean(predicted_times <= nipt_time)

def find_pareto_frontier(objectives1, objectives2):
    """找到Pareto前沿"""
    pareto_front = []
    for i, (obj1_i, obj2_i) in enumerate(zip(objectives1, objectives2)):
        dominated = False
        for j, (obj1_j, obj2_j) in enumerate(zip(objectives1, objectives2)):
            if i != j:
                # 检查是否被支配（最小化风险，最大化达标比例）
                if obj1_j <= obj1_i and obj2_j >= obj2_i:
                    if obj1_j < obj1_i or obj2_j > obj2_i:
                        dominated = True
                        break
        if not dominated:
            pareto_front.append(i)
    return pareto_front

def main():
    print("="*80)
    print("问题3：多因素综合优化")
    print("="*80)
    
    # 1. 读取清洗数据
    print("\n[1/6] 读取清洗数据...")
    达标时间 = pd.read_csv('../data/compliance_time.csv')
    
    print(f"  ✓ 样本数：{len(达标时间)}")
    print(f"  ✓ 特征：BMI, 年龄, 身高, 体重")
    
    # 2. 构建预测模型
    print("\n[2/6] 训练预测模型...")
    
    # 清理NaN
    达标时间_clean = 达标时间.dropna(subset=['BMI', '年龄', '身高', '体重', '达标时间'])
    
    X = 达标时间_clean[['BMI', '年龄', '身高', '体重']]
    y = 达标时间_clean['达标时间']
    
    print(f"  ✓ 清理后样本数：{len(X)}")
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 随机森林
    rf_model = RandomForestRegressor(n_estimators=200, max_depth=10, 
                                     min_samples_split=5, random_state=42)
    rf_model.fit(X_train, y_train)
    y_pred_rf = rf_model.predict(X_test)
    
    r2_rf = r2_score(y_test, y_pred_rf)
    rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
    mae_rf = mean_absolute_error(y_test, y_pred_rf)
    
    print(f"\n  随机森林:")
    print(f"    R² = {r2_rf:.4f}")
    print(f"    RMSE = {rmse_rf:.4f} 周")
    print(f"    MAE = {mae_rf:.4f} 周")
    
    # XGBoost
    xgb_model = XGBRegressor(n_estimators=200, max_depth=6, learning_rate=0.05,
                            subsample=0.8, random_state=42)
    xgb_model.fit(X_train, y_train)
    y_pred_xgb = xgb_model.predict(X_test)
    
    r2_xgb = r2_score(y_test, y_pred_xgb)
    rmse_xgb = np.sqrt(mean_squared_error(y_test, y_pred_xgb))
    mae_xgb = mean_absolute_error(y_test, y_pred_xgb)
    
    print(f"\n  XGBoost:")
    print(f"    R² = {r2_xgb:.4f}")
    print(f"    RMSE = {rmse_xgb:.4f} 周")
    print(f"    MAE = {mae_xgb:.4f} 周")
    
    # 选择更好的模型
    best_model = xgb_model if r2_xgb > r2_rf else rf_model
    model_name = 'XGBoost' if r2_xgb > r2_rf else 'Random Forest'
    print(f"\n  ✓ 选择模型：{model_name}")
    
    # 3. 特征重要性
    print("\n[3/6] 特征重要性分析...")
    if model_name == 'XGBoost':
        importances = xgb_model.feature_importances_
    else:
        importances = rf_model.feature_importances_
    
    feature_importance = pd.DataFrame({
        '特征': X.columns,
        '重要性': importances
    }).sort_values('重要性', ascending=False)
    
    print(feature_importance.to_string(index=False))
    feature_importance.to_csv('../results/problem3/feature_importance.csv', index=False)
    
    # 4. 多目标优化
    print("\n[4/6] 多目标优化（风险 vs 达标比例）...")
    
    # 使用全部数据预测
    predicted_times = best_model.predict(X)
    
    # 扫描不同的NIPT时点
    time_points = np.arange(12, 26, 0.5)
    risks = []
    compliances = []
    
    for t in time_points:
        risk = calculate_risk(predicted_times, t)
        compliance = calculate_compliance(predicted_times, t)
        risks.append(risk)
        compliances.append(compliance)
    
    # 找到Pareto前沿
    pareto_indices = find_pareto_frontier(risks, compliances)
    
    print(f"  ✓ Pareto前沿点数：{len(pareto_indices)}")
    print(f"\n  前5个Pareto最优解：")
    pareto_solutions = []
    for idx in pareto_indices[:5]:
        t = time_points[idx]
        risk = risks[idx]
        comp = compliances[idx]
        print(f"    时点={t:.1f}周, 风险={risk:.0f}, 达标比例={comp:.1%}")
        pareto_solutions.append({
            '时点': t,
            '风险': risk,
            '达标比例': comp
        })
    
    # 保存结果
    results = {
        'random_forest': {
            'r2': float(r2_rf),
            'rmse': float(rmse_rf),
            'mae': float(mae_rf)
        },
        'xgboost': {
            'r2': float(r2_xgb),
            'rmse': float(rmse_xgb),
            'mae': float(mae_xgb)
        },
        'best_model': model_name,
        'pareto_solutions': pareto_solutions
    }
    
    with open('../results/problem3/optimization_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    # 5. 交叉验证
    print("\n[5/6] 5折交叉验证...")
    cv_scores_rf = cross_val_score(rf_model, X, y, cv=5, 
                                   scoring='neg_mean_squared_error')
    cv_scores_xgb = cross_val_score(xgb_model, X, y, cv=5,
                                    scoring='neg_mean_squared_error')
    
    print(f"  随机森林 CV RMSE: {np.sqrt(-cv_scores_rf.mean()):.4f} ± {np.sqrt(cv_scores_rf.std()):.4f}")
    print(f"  XGBoost CV RMSE: {np.sqrt(-cv_scores_xgb.mean()):.4f} ± {np.sqrt(cv_scores_xgb.std()):.4f}")
    
    # 6. 可视化
    print("\n[6/6] 生成可视化图表...")
    
    # 图1: 特征重要性
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(feature_importance['特征'], feature_importance['重要性'])
    ax.set_xlabel('Importance')
    ax.set_title(f'Feature Importance ({model_name})')
    ax.grid(True, alpha=0.3, axis='x')
    plt.tight_layout()
    plt.savefig('../figures/problem3/feature_importance.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 特征重要性图已保存")
    
    # 图2: 预测 vs 实际
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # 随机森林
    ax1.scatter(y_test, y_pred_rf, alpha=0.6, s=50)
    ax1.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 
            'r--', lw=2, label='Perfect Prediction')
    ax1.set_xlabel('Actual Compliance Time (weeks)')
    ax1.set_ylabel('Predicted Compliance Time (weeks)')
    ax1.set_title(f'Random Forest (R² = {r2_rf:.3f})')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # XGBoost
    ax2.scatter(y_test, y_pred_xgb, alpha=0.6, s=50, color='orange')
    ax2.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()],
            'r--', lw=2, label='Perfect Prediction')
    ax2.set_xlabel('Actual Compliance Time (weeks)')
    ax2.set_ylabel('Predicted Compliance Time (weeks)')
    ax2.set_title(f'XGBoost (R² = {r2_xgb:.3f})')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../figures/problem3/prediction_comparison.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 预测对比图已保存")
    
    # 图3: Pareto前沿
    fig, ax = plt.subplots(figsize=(10, 7))
    
    # 所有解
    ax.scatter(risks, compliances, alpha=0.5, s=50, label='All Solutions', color='lightblue')
    
    # Pareto前沿
    pareto_risks = [risks[i] for i in pareto_indices]
    pareto_comps = [compliances[i] for i in pareto_indices]
    ax.scatter(pareto_risks, pareto_comps, s=150, color='red', 
              label='Pareto Frontier', marker='*', edgecolors='black', linewidths=1.5)
    
    # 连接Pareto点
    sorted_pareto = sorted(zip(pareto_risks, pareto_comps))
    ax.plot([p[0] for p in sorted_pareto], [p[1] for p in sorted_pareto], 
           'r--', alpha=0.5, linewidth=2)
    
    # 标注几个关键点
    for i in pareto_indices[:3]:
        ax.annotate(f'{time_points[i]:.1f}w', 
                   (risks[i], compliances[i]),
                   xytext=(10, -10), textcoords='offset points',
                   fontsize=9, bbox=dict(boxstyle='round,pad=0.3', 
                   facecolor='yellow', alpha=0.7))
    
    ax.set_xlabel('Risk')
    ax.set_ylabel('Compliance Rate')
    ax.set_title('Multi-Objective Optimization: Pareto Frontier')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('../figures/problem3/pareto_frontier.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ Pareto前沿图已保存")
    
    # 图4: 双目标权衡曲线
    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    ax1.plot(time_points, risks, 'b-', linewidth=2, label='Risk')
    ax1.set_xlabel('NIPT Time Point (weeks)')
    ax1.set_ylabel('Risk', color='b')
    ax1.tick_params(axis='y', labelcolor='b')
    ax1.grid(True, alpha=0.3)
    
    ax2 = ax1.twinx()
    ax2.plot(time_points, compliances, 'g-', linewidth=2, label='Compliance Rate')
    ax2.set_ylabel('Compliance Rate', color='g')
    ax2.tick_params(axis='y', labelcolor='g')
    ax2.axhline(0.95, color='red', linestyle='--', alpha=0.5, label='95% Threshold')
    
    # 标注Pareto点
    for idx in pareto_indices[:5]:
        ax1.scatter(time_points[idx], risks[idx], s=100, color='red', 
                   marker='*', zorder=5)
    
    ax1.set_title('Trade-off between Risk and Compliance Rate')
    fig.tight_layout()
    fig.legend(loc='upper right', bbox_to_anchor=(0.88, 0.88))
    plt.savefig('../figures/problem3/tradeoff_curves.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("  ✓ 权衡曲线图已保存")
    
    print("\n" + "="*80)
    print("问题3 分析完成！")
    print("="*80)

if __name__ == '__main__':
    main()
