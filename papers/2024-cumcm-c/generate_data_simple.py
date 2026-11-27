#!/usr/bin/env python3
"""
生成2024国赛C题模拟数据（纯Python，无依赖）
输出：CSV格式
"""
import csv
import random
import json

random.seed(42)

# ========== 附件1：地块 ==========
plots = []
plot_id = 1

# 平地34块
for _ in range(34):
    plots.append({
        'id': f'A{plot_id:03d}',
        'type': '平地',
        'area': random.randint(10, 21)
    })
    plot_id += 1

# 梯田8块
for _ in range(8):
    plots.append({
        'id': f'A{plot_id:03d}',
        'type': '梯田',
        'area': random.randint(8, 16)
    })
    plot_id += 1

# 山坡12块
for _ in range(12):
    plots.append({
        'id': f'A{plot_id:03d}',
        'type': '山坡',
        'area': random.randint(30, 81)
    })
    plot_id += 1

# 调整使总面积=1201
current_sum = sum(p['area'] for p in plots)
for p in plots:
    p['area'] = round(p['area'] * 1201 / current_sum, 1)

# 41种作物
crops = [
    '小麦', '玉米', '谷子', '高粱', '黍子', '荞麦', '南瓜', '红薯', '莜麦', '大麦', '水稻', '糜子',
    '西红柿', '茄子', '菠菜', '青椒', '菜花', '包菜', '油麦菜', '小青菜', '黄瓜', '生菜',
    '白萝卜', '红萝卜', '榆黄菇', '以上其他', '羊肚菌', '平菇', '滑子菇', '香菇', 
    '白灵菇', '秀珍菇', '西蓝花', '金针菇',
    '黄豆', '黑豆', '红豆', '绿豆', '爬豆', '豇豆', '刀豆'
]

beans = {'黄豆', '黑豆', '红豆', '绿豆', '爬豆', '豇豆', '刀豆'}
grains = {'小麦', '玉米', '谷子', '高粱', '黍子', '荞麦', '南瓜', '红薯', '莜麦', '大麦', '水稻', '糜子'}

# 适配：豆类全适宜，粮食适宜平地+梯田，蔬菜只适宜平地
compat_matrix = {}
for p in plots:
    for crop in crops:
        if crop in beans:
            compat_matrix[(p['id'], crop)] = 1
        elif crop in grains:
            compat_matrix[(p['id'], crop)] = 1 if p['type'] in ['平地', '梯田'] else 0
        else:
            compat_matrix[(p['id'], crop)] = 1 if p['type'] == '平地' else 0

# 保存附件1
with open('data/plots.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['地块编号', '地块类型', '地块面积/亩'] + crops)
    for p in plots:
        row = [p['id'], p['type'], p['area']]
        for crop in crops:
            row.append(compat_matrix[(p['id'], crop)])
        writer.writerow(row)

# ========== 附件2：历史数据 ==========
history = []
for year in [2020, 2021, 2022, 2023]:
    for crop in crops:
        if crop in beans:
            base_y = random.randint(180, 280)
            base_p = round(random.uniform(3.5, 5.5), 2)
            base_c = random.randint(400, 700)
        elif crop in grains:
            base_y = random.randint(400, 600)
            base_p = round(random.uniform(1.8, 3.2), 2)
            base_c = random.randint(500, 900)
        else:
            base_y = random.randint(2500, 4500)
            base_p = round(random.uniform(0.8, 2.5), 2)
            base_c = random.randint(800, 1500)
        
        yield_val = round(base_y * random.uniform(0.85, 1.15), 1)
        price_val = round(base_p * random.uniform(0.90, 1.10), 2)
        cost_val = round(base_c * random.uniform(0.95, 1.05), 2)
        
        history.append({
            'year': year,
            'crop': crop,
            'yield': yield_val,
            'price': price_val,
            'cost': cost_val
        })

# 2023年销售量（baseline）
sales_2023 = {}
for crop in crops:
    if crop in ['小麦', '玉米', '水稻']:
        area = random.uniform(80, 150)
    elif crop in ['黄豆', '黑豆']:
        area = random.uniform(30, 80)
    else:
        area = random.uniform(5, 40)
    
    # 找2023年亩产
    for h in history:
        if h['year'] == 2023 and h['crop'] == crop:
            sales_2023[crop] = round(h['yield'] * area * 0.95, 1)
            break

# 保存附件2
with open('data/history.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['年份', '作物名称', '亩产量/斤', '销售单价/元', '种植成本/(元/亩)', '2023销售量/斤', '2024预期需求/斤'])
    for h in history:
        sales = sales_2023.get(h['crop'], 0) if h['year'] == 2023 else ''
        demand = round(sales_2023[h['crop']] * random.uniform(0.8, 1.2), 1) if h['year'] == 2023 and h['crop'] in sales_2023 else ''
        writer.writerow([h['year'], h['crop'], h['yield'], h['price'], h['cost'], sales, demand])

# 保存JSON方便Python读取
output = {
    'plots': plots,
    'crops': crops,
    'beans': list(beans),
    'compat': {f"{k[0]}_{k[1]}": v for k, v in compat_matrix.items()},
    'history': history,
    'sales_2023': sales_2023,
    'demand_2024': {c: round(sales_2023[c] * random.uniform(0.8, 1.2), 1) for c in sales_2023}
}

with open('data/data.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("✅ 数据生成完成！")
print(f"📁 data/plots.csv - 地块{len(plots)}个，总{sum(p['area'] for p in plots):.1f}亩")
print(f"📁 data/history.csv - 历史记录{len(history)}条")
print(f"📁 data/data.json - 完整数据（供代码读取）")
print(f"\n🌾 作物{len(crops)}种，豆类{len(beans)}种")
print(f"💰 2023总销售{sum(sales_2023.values()):.0f}斤")
