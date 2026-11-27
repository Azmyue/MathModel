#!/usr/bin/env python3
"""
2024国赛C题求解（贪心启发式，无需优化库）
策略：按单位收益排序，贪心分配地块
"""
import json
import csv
from collections import defaultdict

# 加载数据
with open('data/data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

plots = data['plots']
crops = data['crops']
beans = set(data['beans'])
history = data['history']
sales_2023 = data['sales_2023']
demand_2024 = data['demand_2024']

M = {}
for key, val in data['compat'].items():
    plot_id, crop = key.split('_', 1)
    M[(plot_id, crop)] = val

data_2023 = {h['crop']: h for h in history if h['year'] == 2023}

# 计算每种作物的单位收益
crop_profit = {}
for crop in crops:
    if crop in data_2023:
        yield_val = data_2023[crop]['yield']
        price = data_2023[crop]['price']
        cost = data_2023[crop]['cost']
        crop_profit[crop] = yield_val * price - cost

print("="*60)
print("问题1: 2024年单季优化（贪心算法）")
print("="*60)

# 按收益排序
sorted_crops = sorted(crop_profit.items(), key=lambda x: x[1], reverse=True)

print("\n📊 单位收益 Top 10:")
for i, (crop, profit) in enumerate(sorted_crops[:10], 1):
    print(f"   {i:2d}. {crop:8s}  {profit:7.1f}元/亩")

# 贪心分配
allocation = defaultdict(float)  # {crop: total_area}
plot_remain = {p['id']: p['area'] for p in plots}
crop_planted = defaultdict(float)  # {crop: total_yield}

# 第1轮：填充高收益作物（确保豆类10%）
bean_target = sum(p['area'] for p in plots) * 0.1
bean_allocated = 0

# 先分配最赚钱的豆类
for crop, profit in sorted_crops:
    if crop in beans and bean_allocated < bean_target:
        for p in plots:
            if M.get((p['id'], crop), 0) == 1 and plot_remain[p['id']] > 0:
                alloc = min(plot_remain[p['id']], bean_target - bean_allocated)
                allocation[crop] += alloc
                plot_remain[p['id']] -= alloc
                bean_allocated += alloc
                crop_planted[crop] += alloc * data_2023[crop]['yield']
                
                if bean_allocated >= bean_target:
                    break
        if bean_allocated >= bean_target:
            break

print(f"\n🫘 豆类分配: {bean_allocated:.1f}亩 ({bean_allocated/1201*100:.1f}%)")

# 第2轮：按收益贪心分配剩余地块
for crop, profit in sorted_crops:
    if crop in demand_2024:
        demand_limit = demand_2024[crop]
        
        for p in plots:
            if M.get((p['id'], crop), 0) == 1 and plot_remain[p['id']] > 0.1:
                # 检查需求约束
                current_yield = crop_planted[crop]
                remain_yield = demand_limit - current_yield
                
                if remain_yield > data_2023[crop]['yield'] * 0.1:
                    max_area = remain_yield / data_2023[crop]['yield']
                    alloc = min(plot_remain[p['id']], max_area)
                    
                    allocation[crop] += alloc
                    plot_remain[p['id']] -= alloc
                    crop_planted[crop] += alloc * data_2023[crop]['yield']

# 计算总收益
total_profit = 0
total_area = 0
for crop, area in allocation.items():
    total_profit += area * crop_profit[crop]
    total_area += area

print(f"\n✅ 优化完成")
print(f"📈 总收益: {total_profit:,.0f} 元")
print(f"📊 总种植面积: {total_area:.1f} 亩 / 1201.0 亩 ({total_area/1201*100:.1f}%)")
print(f"📊 单位收益: {total_profit/total_area:.1f} 元/亩")

# 对比baseline
baseline_profit = sum(sales_2023[c] / data_2023[c]['yield'] / 0.95 * crop_profit[c] for c in sales_2023 if c in crop_profit)
print(f"📊 对比2023: +{(total_profit/baseline_profit - 1)*100:.1f}%")

# 保存问题1结果
with open('results/q1_solution.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['作物名称', '种植面积/亩', '预期产量/斤', '预期销售额/元', '种植成本/元', '预期利润/元'])
    
    for crop, area in sorted(allocation.items(), key=lambda x: x[1], reverse=True):
        if area > 0.01:
            yield_val = data_2023[crop]['yield']
            price = data_2023[crop]['price']
            cost = data_2023[crop]['cost']
            output = area * yield_val
            revenue = output * price
            total_cost = area * cost
            profit = revenue - total_cost
            writer.writerow([crop, f"{area:.1f}", f"{output:.0f}", f"{revenue:.0f}", f"{total_cost:.0f}", f"{profit:.0f}"])

print("\n🌾 种植方案 Top 10:")
top10 = sorted(allocation.items(), key=lambda x: x[1], reverse=True)[:10]
for i, (crop, area) in enumerate(top10, 1):
    pct = area / total_area * 100
    profit = area * crop_profit[crop]
    print(f"   {i:2d}. {crop:8s}  {area:6.1f}亩  ({pct:4.1f}%)  利润{profit:,.0f}元")

print("💾 结果已保存: results/q1_solution.csv")

# ========== 问题2：两阶段 ==========
print("\n" + "="*60)
print("问题2: 2024-2025两阶段（简化情景法）")
print("="*60)

scenarios = [
    {'name': '悲观', 'prob': 0.25, 'yield_factor': 0.85, 'price_factor': 0.95},
    {'name': '基准', 'prob': 0.50, 'yield_factor': 1.00, 'price_factor': 1.00},
    {'name': '乐观', 'prob': 0.25, 'yield_factor': 1.15, 'price_factor': 1.05}
]

# 计算各情景下的期望收益
scenario_profits = {}
for s in scenarios:
    s_profit = {}
    for crop in crops:
        if crop in data_2023:
            yield_adj = data_2023[crop]['yield'] * s['yield_factor']
            price_adj = data_2023[crop]['price'] * s['price_factor']
            cost = data_2023[crop]['cost']
            s_profit[crop] = yield_adj * price_adj - cost
    scenario_profits[s['name']] = s_profit

# 计算期望收益
expected_profit = {}
for crop in crops:
    if crop in data_2023:
        exp = sum(s['prob'] * scenario_profits[s['name']][crop] for s in scenarios)
        expected_profit[crop] = exp

# 使用期望收益重新分配（策略同问题1）
sorted_exp = sorted(expected_profit.items(), key=lambda x: x[1], reverse=True)

allocation2 = defaultdict(float)
plot_remain2 = {p['id']: p['area'] for p in plots}
bean_allocated2 = 0

# 豆类10%
for crop, exp_profit in sorted_exp:
    if crop in beans and bean_allocated2 < bean_target:
        for p in plots:
            if M.get((p['id'], crop), 0) == 1 and plot_remain2[p['id']] > 0:
                alloc = min(plot_remain2[p['id']], bean_target - bean_allocated2)
                allocation2[crop] += alloc
                plot_remain2[p['id']] -= alloc
                bean_allocated2 += alloc
                if bean_allocated2 >= bean_target:
                    break

# 其他作物
crop_planted2 = defaultdict(float)
for crop, exp_profit in sorted_exp:
    if crop in demand_2024:
        for p in plots:
            if M.get((p['id'], crop), 0) == 1 and plot_remain2[p['id']] > 0.1:
                current_yield = crop_planted2[crop]
                remain_yield = demand_2024[crop] - current_yield
                
                if remain_yield > data_2023[crop]['yield'] * 0.1:
                    max_area = remain_yield / data_2023[crop]['yield']
                    alloc = min(plot_remain2[p['id']], max_area)
                    allocation2[crop] += alloc
                    plot_remain2[p['id']] -= alloc
                    crop_planted2[crop] += alloc * data_2023[crop]['yield']

# 计算2024+2025期望收益
profit_2024 = sum(allocation2[c] * crop_profit[c] for c in allocation2)
profit_2025_exp = sum(allocation2[c] * expected_profit[c] for c in allocation2)
total_two_stage = profit_2024 + profit_2025_exp

print(f"\n✅ 两阶段优化完成")
print(f"📈 2024收益: {profit_2024:,.0f} 元")
print(f"📈 2025期望收益: {profit_2025_exp:,.0f} 元")
print(f"📈 两年总收益: {total_two_stage:,.0f} 元")
print(f"📊 年均收益: {total_two_stage/2:,.0f} 元")
print(f"📊 对比问题1: {'+' if total_two_stage/2 > total_profit else '-'}{abs(total_two_stage/2 - total_profit)/total_profit*100:.1f}%")

# 保存问题2
with open('results/q2_solution.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['作物名称', '种植面积/亩', '2024收益/元', '2025期望收益/元', '两年总收益/元'])
    
    for crop, area in sorted(allocation2.items(), key=lambda x: x[1], reverse=True):
        if area > 0.01:
            p1 = area * crop_profit[crop]
            p2 = area * expected_profit[crop]
            writer.writerow([crop, f"{area:.1f}", f"{p1:.0f}", f"{p2:.0f}", f"{p1+p2:.0f}"])

print("💾 结果已保存: results/q2_solution.csv")

# ========== 问题3：风险规避 ==========
print("\n" + "="*60)
print("问题3: 风险规避（最小化方差）")
print("="*60)

# 计算各作物的收益方差
crop_variance = {}
for crop in crops:
    if crop in data_2023:
        profits = [scenario_profits[s['name']][crop] for s in scenarios]
        mean = expected_profit[crop]
        var = sum(s['prob'] * (p - mean)**2 for s, p in zip(scenarios, profits))
        crop_variance[crop] = var

# 风险调整收益 = 期望收益 - lambda * 标准差
risk_aversion = 0.5
risk_adjusted = {}
for crop in crops:
    if crop in expected_profit:
        std = crop_variance[crop] ** 0.5
        risk_adjusted[crop] = expected_profit[crop] - risk_aversion * std

sorted_risk = sorted(risk_adjusted.items(), key=lambda x: x[1], reverse=True)

# 分配（策略同上）
allocation3 = defaultdict(float)
plot_remain3 = {p['id']: p['area'] for p in plots}
bean_allocated3 = 0

for crop, adj_profit in sorted_risk:
    if crop in beans and bean_allocated3 < bean_target:
        for p in plots:
            if M.get((p['id'], crop), 0) == 1 and plot_remain3[p['id']] > 0:
                alloc = min(plot_remain3[p['id']], bean_target - bean_allocated3)
                allocation3[crop] += alloc
                plot_remain3[p['id']] -= alloc
                bean_allocated3 += alloc

crop_planted3 = defaultdict(float)
for crop, adj_profit in sorted_risk:
    if crop in demand_2024:
        for p in plots:
            if M.get((p['id'], crop), 0) == 1 and plot_remain3[p['id']] > 0.1:
                current_yield = crop_planted3[crop]
                remain_yield = demand_2024[crop] - current_yield
                
                if remain_yield > data_2023[crop]['yield'] * 0.1:
                    max_area = remain_yield / data_2023[crop]['yield']
                    alloc = min(plot_remain3[p['id']], max_area)
                    allocation3[crop] += alloc
                    plot_remain3[p['id']] -= alloc
                    crop_planted3[crop] += alloc * data_2023[crop]['yield']

# 计算方差
scenario_results = []
for s in scenarios:
    profit_s = sum(allocation3[c] * scenario_profits[s['name']][c] for c in allocation3)
    scenario_results.append(profit_s)

mean_profit3 = sum(s['prob'] * p for s, p in zip(scenarios, scenario_results))
variance3 = sum(s['prob'] * (p - mean_profit3)**2 for s, p in zip(scenarios, scenario_results))
std3 = variance3 ** 0.5

print(f"\n✅ 风险规避优化完成")
print(f"📈 期望收益: {mean_profit3:,.0f} 元")
print(f"⚠️  收益标准差: {std3:,.0f} 元")
print(f"📊 变异系数: {std3/mean_profit3*100:.1f}%")
print(f"📊 对比问题1期望: {mean_profit3/total_profit*100:.1f}%")

# 估算问题1的标准差（假设15%）
std1_est = total_profit * 0.15
print(f"📊 风险降低: {(1 - std3/std1_est)*100:.1f}% (假设问题1标准差15%)")

# 保存问题3
with open('results/q3_solution.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['作物名称', '种植面积/亩', '期望收益/元', '悲观收益/元', '基准收益/元', '乐观收益/元'])
    
    for crop, area in sorted(allocation3.items(), key=lambda x: x[1], reverse=True):
        if area > 0.01:
            exp = area * expected_profit[crop]
            p_pessimistic = area * scenario_profits['悲观'][crop]
            p_base = area * scenario_profits['基准'][crop]
            p_optimistic = area * scenario_profits['乐观'][crop]
            writer.writerow([crop, f"{area:.1f}", f"{exp:.0f}", f"{p_pessimistic:.0f}", f"{p_base:.0f}", f"{p_optimistic:.0f}"])

print("💾 结果已保存: results/q3_solution.csv")

print("\n" + "="*60)
print("🎉 全部计算完成！")
print("="*60)
print("\n📁 输出文件:")
print("   - results/q1_solution.csv  (问题1)")
print("   - results/q2_solution.csv  (问题2)")
print("   - results/q3_solution.csv  (问题3)")
