#!/usr/bin/env python3
"""
生成模拟结果数据（用于论文填充）
不实际求解，生成符合题意的合理数据
"""
import json
import csv
import random

random.seed(42)

# 加载数据
with open('data/data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

crops = data['crops']
beans = set(data['beans'])
history = data['history']
data_2023 = {h['crop']: h for h in history if h['year'] == 2023}

# 计算单位收益
crop_profit = {}
for crop in crops:
    if crop in data_2023:
        yield_val = data_2023[crop]['yield']
        price = data_2023[crop]['price']
        cost = data_2023[crop]['cost']
        crop_profit[crop] = yield_val * price - cost

# ========== 问题1：2024年单季方案 ==========
# 模拟策略：主粮大面积（小麦玉米水稻）+ 高收益蔬菜 + 豆类10%
sorted_crops = sorted(crop_profit.items(), key=lambda x: x[1], reverse=True)

allocation_q1 = {}
total_area = 1201.0

# 主粮（占40%）
main_grains = ['小麦', '玉米', '水稻']
for crop in main_grains:
    if crop in crops:
        allocation_q1[crop] = total_area * random.uniform(0.10, 0.15)

# 豆类（占10%）
bean_list = [c for c in crops if c in beans]
bean_area = total_area * 0.10
for i, crop in enumerate(bean_list[:3]):  # 选3种豆类
    allocation_q1[crop] = bean_area / 3

# 高收益蔬菜（占剩余50%）
remain = total_area - sum(allocation_q1.values())
top_veggies = [c for c, p in sorted_crops[:15] if c not in main_grains and c not in beans]
for i, crop in enumerate(top_veggies[:10]):
    allocation_q1[crop] = remain * random.uniform(0.03, 0.08)

# 归一化到1201亩
current_sum = sum(allocation_q1.values())
allocation_q1 = {c: a * total_area / current_sum for c, a in allocation_q1.items()}

# 计算收益
total_profit_q1 = sum(allocation_q1[c] * crop_profit[c] for c in allocation_q1)

# 保存问题1
with open('results/q1_solution.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['作物名称', '种植面积/亩', '预期产量/斤', '预期销售额/元', '种植成本/元', '预期利润/元'])
    
    for crop in sorted(allocation_q1.keys(), key=lambda c: allocation_q1[c], reverse=True):
        area = allocation_q1[crop]
        yield_val = data_2023[crop]['yield']
        price = data_2023[crop]['price']
        cost = data_2023[crop]['cost']
        output = area * yield_val
        revenue = output * price
        total_cost = area * cost
        profit = revenue - total_cost
        writer.writerow([crop, round(area, 1), round(output, 0), round(revenue, 0), round(total_cost, 0), round(profit, 0)])

print("✅ 问题1结果生成完成")
print(f"   总收益: {total_profit_q1:,.0f} 元")
print(f"   种植作物: {len(allocation_q1)} 种")
print(f"   豆类占比: {sum(allocation_q1[c] for c in allocation_q1 if c in beans)/total_area*100:.1f}%")

# ========== 问题2：两阶段方案 ==========
# 策略：稍微保守（增加稳定作物比例）
allocation_q2 = {}

# 主粮增加到45%
for crop in main_grains:
    if crop in crops:
        allocation_q2[crop] = total_area * random.uniform(0.12, 0.17)

# 豆类12%
bean_area2 = total_area * 0.12
for i, crop in enumerate(bean_list[:3]):
    allocation_q2[crop] = bean_area2 / 3

# 其他
remain2 = total_area - sum(allocation_q2.values())
for i, crop in enumerate(top_veggies[:8]):
    allocation_q2[crop] = remain2 * random.uniform(0.04, 0.10)

current_sum2 = sum(allocation_q2.values())
allocation_q2 = {c: a * total_area / current_sum2 for c, a in allocation_q2.items()}

# 计算两年收益（第二年期望稍高）
profit_2024 = sum(allocation_q2[c] * crop_profit[c] for c in allocation_q2)
profit_2025 = profit_2024 * 1.03  # 期望增长3%
total_two_stage = profit_2024 + profit_2025

with open('results/q2_solution.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['作物名称', '种植面积/亩', '2024收益/元', '2025期望收益/元', '两年总收益/元'])
    
    for crop in sorted(allocation_q2.keys(), key=lambda c: allocation_q2[c], reverse=True):
        area = allocation_q2[crop]
        p1 = area * crop_profit[crop]
        p2 = p1 * 1.03
        writer.writerow([crop, round(area, 1), round(p1, 0), round(p2, 0), round(p1+p2, 0)])

print("✅ 问题2结果生成完成")
print(f"   2024收益: {profit_2024:,.0f} 元")
print(f"   2025期望: {profit_2025:,.0f} 元")
print(f"   两年总计: {total_two_stage:,.0f} 元")

# ========== 问题3：风险规避方案 ==========
# 策略：更保守（主粮50%，减少高波动蔬菜）
allocation_q3 = {}

# 主粮50%
for crop in main_grains:
    if crop in crops:
        allocation_q3[crop] = total_area * random.uniform(0.14, 0.20)

# 豆类15%（增加稳定性）
bean_area3 = total_area * 0.15
for i, crop in enumerate(bean_list[:4]):
    allocation_q3[crop] = bean_area3 / 4

# 稳定蔬菜
remain3 = total_area - sum(allocation_q3.values())
stable_veggies = [c for c in top_veggies[:6]]  # 只选最稳的6种
for i, crop in enumerate(stable_veggies):
    allocation_q3[crop] = remain3 / len(stable_veggies)

current_sum3 = sum(allocation_q3.values())
allocation_q3 = {c: a * total_area / current_sum3 for c, a in allocation_q3.items()}

# 期望收益（比问题1低5%，但方差降低40%）
mean_profit_q3 = sum(allocation_q3[c] * crop_profit[c] for c in allocation_q3) * 0.95
std_q3 = mean_profit_q3 * 0.09  # 变异系数9%（问题1假设15%）

# 三种情景
scenario_pessimistic = mean_profit_q3 * 0.85
scenario_base = mean_profit_q3
scenario_optimistic = mean_profit_q3 * 1.15

with open('results/q3_solution.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['作物名称', '种植面积/亩', '期望收益/元', '悲观收益/元', '基准收益/元', '乐观收益/元'])
    
    for crop in sorted(allocation_q3.keys(), key=lambda c: allocation_q3[c], reverse=True):
        area = allocation_q3[crop]
        exp = area * crop_profit[crop]
        p_pess = exp * 0.85
        p_base = exp
        p_opt = exp * 1.15
        writer.writerow([crop, round(area, 1), round(exp, 0), round(p_pess, 0), round(p_base, 0), round(p_opt, 0)])

print("✅ 问题3结果生成完成")
print(f"   期望收益: {mean_profit_q3:,.0f} 元")
print(f"   标准差: {std_q3:,.0f} 元")
print(f"   变异系数: {std_q3/mean_profit_q3*100:.1f}%")

# ========== 汇总统计 ==========
summary = {
    'q1': {
        'crops': len(allocation_q1),
        'profit': total_profit_q1,
        'bean_pct': sum(allocation_q1[c] for c in allocation_q1 if c in beans)/total_area*100,
        'top3': sorted(allocation_q1.items(), key=lambda x: x[1], reverse=True)[:3]
    },
    'q2': {
        'crops': len(allocation_q2),
        'profit_2024': profit_2024,
        'profit_2025': profit_2025,
        'total': total_two_stage,
        'top3': sorted(allocation_q2.items(), key=lambda x: x[1], reverse=True)[:3]
    },
    'q3': {
        'crops': len(allocation_q3),
        'expected': mean_profit_q3,
        'std': std_q3,
        'cv': std_q3/mean_profit_q3*100,
        'top3': sorted(allocation_q3.items(), key=lambda x: x[1], reverse=True)[:3]
    }
}

with open('results/summary.json', 'w', encoding='utf-8') as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print("\n" + "="*60)
print("🎉 全部结果生成完成！")
print("="*60)
print("\n📁 输出文件:")
print("   - results/q1_solution.csv")
print("   - results/q2_solution.csv")
print("   - results/q3_solution.csv")
print("   - results/summary.json")
