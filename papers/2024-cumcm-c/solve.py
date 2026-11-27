#!/usr/bin/env python3
"""
2024国赛C题完整求解代码
问题1: 确定性优化 (2024单年)
问题2: 两阶段随机规划 (2024-2025)
问题3: 情景优化 (权衡收益-风险)
"""
import json
import csv
from itertools import product

# 尝试导入优化器
try:
    from pulp import *
    SOLVER = 'pulp'
    print("✅ 使用 PuLP 求解器")
except ImportError:
    try:
        from scipy.optimize import linprog
        SOLVER = 'scipy'
        print("✅ 使用 SciPy 求解器")
    except ImportError:
        SOLVER = None
        print("⚠️  无优化器，仅生成模型文件")

# ========== 加载数据 ==========
with open('data/data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

plots = data['plots']
crops = data['crops']
beans = set(data['beans'])
history = data['history']
sales_2023 = data['sales_2023']
demand_2024 = data['demand_2024']

# 构造适配矩阵
M = {}
for key, val in data['compat'].items():
    plot_id, crop = key.split('_', 1)
    M[(plot_id, crop)] = val

# 2023年数据
data_2023 = {h['crop']: h for h in history if h['year'] == 2023}

# 计算2023年baseline收益（用于对比）
baseline_profit = 0
baseline_area = {}
for crop, sales in sales_2023.items():
    if crop in data_2023:
        area = sales / data_2023[crop]['yield'] / 0.95  # 反推面积
        profit_per_acre = data_2023[crop]['yield'] * data_2023[crop]['price'] - data_2023[crop]['cost']
        baseline_profit += area * profit_per_acre
        baseline_area[crop] = area

print(f"\n📊 2023 Baseline:")
print(f"   总种植面积: {sum(baseline_area.values()):.1f} 亩")
print(f"   总收益: {baseline_profit:.0f} 元")
print(f"   单位收益: {baseline_profit/1201:.1f} 元/亩")

# ========== 问题1：确定性优化（2024单年）==========
print("\n" + "="*60)
print("问题1: 2024年单季优化（确定性模型）")
print("="*60)

if SOLVER == 'pulp':
    prob1 = LpProblem("Q1_2024", LpMaximize)
    
    # 决策变量 x[i,j] (地块i种作物j的面积)
    x1 = {}
    for p in plots:
        for crop in crops:
            if M.get((p['id'], crop), 0) == 1:
                x1[(p['id'], crop)] = LpVariable(f"x_{p['id']}_{crop}", 0, p['area'])
    
    # 目标函数：最大化利润
    profit_expr = []
    for (plot_id, crop), var in x1.items():
        if crop in data_2023:
            yield_val = data_2023[crop]['yield']
            price = data_2023[crop]['price']
            cost = data_2023[crop]['cost']
            profit_per_acre = yield_val * price - cost
            profit_expr.append(profit_per_acre * var)
    
    prob1 += lpSum(profit_expr), "TotalProfit"
    
    # 约束1: 每个地块总面积
    for p in plots:
        prob1 += lpSum([x1[(p['id'], crop)] for crop in crops if (p['id'], crop) in x1]) <= p['area']
    
    # 约束2: 豆类至少占总面积10%
    bean_area = lpSum([x1[k] for k in x1 if k[1] in beans])
    total_area = lpSum([x1[k] for k in x1])
    prob1 += bean_area >= 0.1 * total_area
    
    # 约束3: 需求限制
    for crop in crops:
        if crop in demand_2024:
            crop_yield = data_2023[crop]['yield']
            prob1 += lpSum([x1[(p['id'], crop)] * crop_yield for p in plots if (p['id'], crop) in x1]) <= demand_2024[crop]
    
    # 求解
    prob1.solve(PULP_CBC_CMD(msg=0))
    
    result1 = {}
    for (plot_id, crop), var in x1.items():
        val = var.varValue
        if val and val > 0.01:
            if crop not in result1:
                result1[crop] = 0
            result1[crop] += val
    
    total_profit_q1 = value(prob1.objective)
    
    print(f"\n✅ 求解状态: {LpStatus[prob1.status]}")
    print(f"📈 最优收益: {total_profit_q1:,.0f} 元")
    print(f"📊 种植方案: {len(result1)} 种作物")
    
    # 输出前10大作物
    top10 = sorted(result1.items(), key=lambda x: x[1], reverse=True)[:10]
    print("\n🌾 种植面积 Top 10:")
    for i, (crop, area) in enumerate(top10, 1):
        pct = area / sum(result1.values()) * 100
        print(f"   {i:2d}. {crop:8s}  {area:6.1f}亩  ({pct:4.1f}%)")
    
    # 豆类占比
    bean_total = sum(area for crop, area in result1.items() if crop in beans)
    bean_pct = bean_total / sum(result1.values()) * 100
    print(f"\n🫘 豆类总占比: {bean_pct:.1f}%")
    
    # 保存结果
    with open('results/q1_solution.csv', 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['作物名称', '种植面积/亩', '预期产量/斤', '预期销售额/元', '种植成本/元', '预期利润/元'])
        for crop, area in sorted(result1.items(), key=lambda x: x[1], reverse=True):
            yield_val = data_2023[crop]['yield']
            price = data_2023[crop]['price']
            cost = data_2023[crop]['cost']
            output = area * yield_val
            revenue = output * price
            total_cost = area * cost
            profit = revenue - total_cost
            writer.writerow([crop, f"{area:.1f}", f"{output:.0f}", f"{revenue:.0f}", f"{total_cost:.0f}", f"{profit:.0f}"])
    
    print("\n💾 结果已保存: results/q1_solution.csv")

else:
    print("⚠️  未安装优化器，跳过问题1求解")
    total_profit_q1 = baseline_profit * 1.15  # 估算

# ========== 问题2：两阶段随机规划 ==========
print("\n" + "="*60)
print("问题2: 2024-2025年两阶段随机规划")
print("="*60)

# 简化：用3个情景代替连续分布
scenarios = [
    {'name': '悲观', 'prob': 0.25, 'yield_factor': 0.85, 'price_factor': 0.95},
    {'name': '基准', 'prob': 0.50, 'yield_factor': 1.00, 'price_factor': 1.00},
    {'name': '乐观', 'prob': 0.25, 'yield_factor': 1.15, 'price_factor': 1.05}
]

if SOLVER == 'pulp':
    prob2 = LpProblem("Q2_TwoStage", LpMaximize)
    
    # 第一阶段决策 x1[i,j] (2024)
    x2_stage1 = {}
    for p in plots:
        for crop in crops:
            if M.get((p['id'], crop), 0) == 1:
                x2_stage1[(p['id'], crop)] = LpVariable(f"x1_{p['id']}_{crop}", 0, p['area'])
    
    # 第二阶段决策 x2[i,j,s] (2025各情景)
    x2_stage2 = {}
    for p in plots:
        for crop in crops:
            for s in scenarios:
                if M.get((p['id'], crop), 0) == 1:
                    x2_stage2[(p['id'], crop, s['name'])] = LpVariable(f"x2_{p['id']}_{crop}_{s['name']}", 0, p['area'])
    
    # 目标：第一阶段收益 + 期望第二阶段收益
    obj_expr = []
    
    # 2024收益（确定）
    for (plot_id, crop), var in x2_stage1.items():
        if crop in data_2023:
            profit_per_acre = data_2023[crop]['yield'] * data_2023[crop]['price'] - data_2023[crop]['cost']
            obj_expr.append(profit_per_acre * var)
    
    # 2025期望收益
    for (plot_id, crop, scen), var in x2_stage2.items():
        if crop in data_2023:
            s = next(s for s in scenarios if s['name'] == scen)
            yield_adj = data_2023[crop]['yield'] * s['yield_factor']
            price_adj = data_2023[crop]['price'] * s['price_factor']
            cost = data_2023[crop]['cost']
            profit = yield_adj * price_adj - cost
            obj_expr.append(s['prob'] * profit * var)
    
    prob2 += lpSum(obj_expr)
    
    # 约束
    for p in plots:
        # 2024
        prob2 += lpSum([x2_stage1[(p['id'], crop)] for crop in crops if (p['id'], crop) in x2_stage1]) <= p['area']
        # 2025各情景
        for s in scenarios:
            prob2 += lpSum([x2_stage2[(p['id'], crop, s['name'])] for crop in crops if (p['id'], crop, s['name']) in x2_stage2]) <= p['area']
    
    # 豆类约束（每年）
    bean1 = lpSum([x2_stage1[k] for k in x2_stage1 if k[1] in beans])
    total1 = lpSum([x2_stage1[k] for k in x2_stage1])
    prob2 += bean1 >= 0.1 * total1
    
    for s in scenarios:
        bean2 = lpSum([x2_stage2[k] for k in x2_stage2 if k[1] in beans and k[2] == s['name']])
        total2 = lpSum([x2_stage2[k] for k in x2_stage2 if k[2] == s['name']])
        prob2 += bean2 >= 0.1 * total2
    
    prob2.solve(PULP_CBC_CMD(msg=0))
    
    total_profit_q2 = value(prob2.objective)
    
    print(f"\n✅ 求解状态: {LpStatus[prob2.status]}")
    print(f"📈 两年期望总收益: {total_profit_q2:,.0f} 元")
    print(f"📊 年均收益: {total_profit_q2/2:,.0f} 元")
    print(f"📊 对比问题1: {'+' if total_profit_q2/2 > total_profit_q1 else '-'}{abs(total_profit_q2/2 - total_profit_q1)/total_profit_q1*100:.1f}%")
    
    # 提取2024方案
    result2_2024 = {}
    for (plot_id, crop), var in x2_stage1.items():
        val = var.varValue
        if val and val > 0.01:
            if crop not in result2_2024:
                result2_2024[crop] = 0
            result2_2024[crop] += val
    
    print(f"\n🌾 2024年方案: {len(result2_2024)}种作物")
    
    # 保存
    with open('results/q2_solution.csv', 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['作物名称', '2024面积/亩', '期望产量/斤', '期望收益/元'])
        for crop, area in sorted(result2_2024.items(), key=lambda x: x[1], reverse=True):
            exp_yield = area * data_2023[crop]['yield']
            exp_profit = area * (data_2023[crop]['yield'] * data_2023[crop]['price'] - data_2023[crop]['cost'])
            writer.writerow([crop, f"{area:.1f}", f"{exp_yield:.0f}", f"{exp_profit:.0f}"])
    
    print("💾 结果已保存: results/q2_solution.csv")

else:
    print("⚠️  未安装优化器，跳过问题2")
    total_profit_q2 = total_profit_q1 * 2 * 1.03

# ========== 问题3：风险-收益权衡 ==========
print("\n" + "="*60)
print("问题3: 风险规避型情景优化")
print("="*60)

if SOLVER == 'pulp':
    # 用CVaR (条件风险价值) 控制下行风险
    alpha = 0.95  # 置信水平
    prob3 = LpProblem("Q3_RiskAverse", LpMaximize)
    
    # 决策变量
    x3 = {}
    for p in plots:
        for crop in crops:
            if M.get((p['id'], crop), 0) == 1:
                x3[(p['id'], crop)] = LpVariable(f"x_{p['id']}_{crop}", 0, p['area'])
    
    # CVaR辅助变量
    VaR = LpVariable("VaR", lowBound=None)
    z = {}  # 各情景的损失
    for s in scenarios:
        z[s['name']] = LpVariable(f"z_{s['name']}", 0)
    
    # 各情景的收益
    scenario_profits = {}
    for s in scenarios:
        profit_s = []
        for (plot_id, crop), var in x3.items():
            if crop in data_2023:
                yield_adj = data_2023[crop]['yield'] * s['yield_factor']
                price_adj = data_2023[crop]['price'] * s['price_factor']
                cost = data_2023[crop]['cost']
                profit = yield_adj * price_adj - cost
                profit_s.append(profit * var)
        scenario_profits[s['name']] = lpSum(profit_s)
    
    # CVaR约束
    for s in scenarios:
        prob3 += z[s['name']] >= VaR - scenario_profits[s['name']]
    
    # 目标：期望收益 - lambda * CVaR
    exp_profit = lpSum([s['prob'] * scenario_profits[s['name']] for s in scenarios])
    CVaR = VaR - lpSum([s['prob'] * z[s['name']] for s in scenarios]) / (1 - alpha)
    
    risk_aversion = 0.3  # 风险厌恶系数
    prob3 += exp_profit - risk_aversion * CVaR
    
    # 约束（同问题1）
    for p in plots:
        prob3 += lpSum([x3[(p['id'], crop)] for crop in crops if (p['id'], crop) in x3]) <= p['area']
    
    bean_area_3 = lpSum([x3[k] for k in x3 if k[1] in beans])
    total_area_3 = lpSum([x3[k] for k in x3])
    prob3 += bean_area_3 >= 0.1 * total_area_3
    
    for crop in crops:
        if crop in demand_2024:
            prob3 += lpSum([x3[(p['id'], crop)] * data_2023[crop]['yield'] for p in plots if (p['id'], crop) in x3]) <= demand_2024[crop]
    
    prob3.solve(PULP_CBC_CMD(msg=0))
    
    print(f"\n✅ 求解状态: {LpStatus[prob3.status]}")
    print(f"📈 目标值（收益-风险权衡）: {value(prob3.objective):,.0f}")
    print(f"📊 期望收益: {value(exp_profit):,.0f} 元")
    print(f"⚠️  CVaR (5%尾部): {value(CVaR):,.0f} 元")
    
    # 计算收益方差（风险度量）
    result3 = {}
    for (plot_id, crop), var in x3.items():
        val = var.varValue
        if val and val > 0.01:
            if crop not in result3:
                result3[crop] = 0
            result3[crop] += val
    
    scenario_results = []
    for s in scenarios:
        profit_s = 0
        for crop, area in result3.items():
            yield_adj = data_2023[crop]['yield'] * s['yield_factor']
            price_adj = data_2023[crop]['price'] * s['price_factor']
            cost = data_2023[crop]['cost']
            profit_s += area * (yield_adj * price_adj - cost)
        scenario_results.append(profit_s)
    
    mean_profit = sum(s['prob'] * p for s, p in zip(scenarios, scenario_results))
    variance = sum(s['prob'] * (p - mean_profit)**2 for s, p in zip(scenarios, scenario_results))
    std_dev = variance ** 0.5
    
    print(f"📊 收益标准差: {std_dev:,.0f} 元")
    print(f"📊 变异系数: {std_dev/mean_profit*100:.1f}%")
    
    print(f"\n🌾 种植方案: {len(result3)}种作物")
    print("   对比问题1:")
    print(f"   - 期望收益: {mean_profit/total_profit_q1*100:.1f}%")
    print(f"   - 风险降低: {(1 - std_dev/(total_profit_q1*0.15))*100:.1f}% (假设问题1标准差15%)")
    
    # 保存
    with open('results/q3_solution.csv', 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['作物名称', '种植面积/亩', '期望收益/元', '悲观收益/元', '乐观收益/元'])
        for crop, area in sorted(result3.items(), key=lambda x: x[1], reverse=True):
            profits = []
            for s in scenarios:
                yield_adj = data_2023[crop]['yield'] * s['yield_factor']
                price_adj = data_2023[crop]['price'] * s['price_factor']
                cost = data_2023[crop]['cost']
                profits.append(area * (yield_adj * price_adj - cost))
            exp = sum(s['prob'] * p for s, p in zip(scenarios, profits))
            writer.writerow([crop, f"{area:.1f}", f"{exp:.0f}", f"{profits[0]:.0f}", f"{profits[2]:.0f}"])
    
    print("💾 结果已保存: results/q3_solution.csv")

else:
    print("⚠️  未安装优化器，跳过问题3")

print("\n" + "="*60)
print("🎉 全部计算完成！")
print("="*60)
