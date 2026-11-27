#!/usr/bin/env python3
"""
生成2024国赛C题模拟数据
- 附件1: 54个地块 × 41种作物的适配矩阵
- 附件2: 2020-2023年产量、价格、成本、需求数据
"""
import pandas as pd
import numpy as np

np.random.seed(42)

# ========== 附件1：地块与作物适配 ==========
# 54个地块：平地34块(10-20亩)，梯田8块(8-15亩)，山坡12块(30-80亩)
plots = []
plot_id = 1

# 平地34块（总496亩）
for _ in range(34):
    plots.append({
        '地块编号': f'A{plot_id:03d}',
        '地块类型': '平地',
        '地块面积/亩': np.random.randint(10, 21)
    })
    plot_id += 1

# 梯田8块（总100亩）
for _ in range(8):
    plots.append({
        '地块编号': f'A{plot_id:03d}',
        '地块类型': '梯田',
        '地块面积/亩': np.random.randint(8, 16)
    })
    plot_id += 1

# 山坡12块（总605亩）
for _ in range(12):
    plots.append({
        '地块编号': f'A{plot_id:03d}',
        '地块类型': '山坡',
        '地块面积/亩': np.random.randint(30, 81)
    })
    plot_id += 1

df_plots = pd.DataFrame(plots)
# 调整面积使总和=1201
current_sum = df_plots['地块面积/亩'].sum()
df_plots['地块面积/亩'] = (df_plots['地块面积/亩'] * 1201 / current_sum).round(1)

# 41种作物（粮食、蔬菜、豆类）
crops = [
    # 粮食作物（12种）- 平地+梯田适宜
    '小麦', '玉米', '谷子', '高粱', '黍子', '荞麦', '南瓜', '红薯', '莜麦', '大麦', '水稻', '糜子',
    # 蔬菜（22种）- 平地适宜
    '西红柿', '茄子', '菠菜', '青椒', '菜花', '包菜', '油麦菜', '小青菜', '黄瓜', '生菜',
    '白萝卜', '红萝卜', '榆黄菇', '以上其他', '羊肚菌', '平菇', '滑子菇', '香菇', 
    '白灵菇', '秀珍菇', '西蓝花', '金针菇',
    # 豆类（7种）- 平地+梯田+山坡适宜
    '黄豆', '黑豆', '红豆', '绿豆', '爬豆', '豇豆', '刀豆'
]

# 适配矩阵：平地适合粮食+蔬菜+豆类，梯田适合粮食+豆类，山坡只适合豆类
compatibility = []
for _, plot in df_plots.iterrows():
    row = {'地块编号': plot['地块编号']}
    plot_type = plot['地块类型']
    
    for crop in crops:
        if crop in ['黄豆', '黑豆', '红豆', '绿豆', '爬豆', '豇豆', '刀豆']:  # 豆类
            # 所有地块都适宜豆类（适应性强）
            row[crop] = 1
        elif crop in ['小麦', '玉米', '谷子', '高粱', '黍子', '荞麦', '南瓜', '红薯', '莜麦', '大麦', '水稻', '糜子']:  # 粮食
            # 平地和梯田适宜
            row[crop] = 1 if plot_type in ['平地', '梯田'] else 0
        else:  # 蔬菜
            # 只有平地适宜（需要灌溉）
            row[crop] = 1 if plot_type == '平地' else 0
    
    compatibility.append(row)

df_compat = pd.DataFrame(compatibility)

# 合并地块信息和适配矩阵
df_attachment1 = df_plots.merge(df_compat, on='地块编号')

# ========== 附件2：历史产量、价格、成本 ==========
years = [2020, 2021, 2022, 2023]
data_list = []

# 为每种作物生成4年数据
for crop in crops:
    # 基础参数设定
    if crop in ['黄豆', '黑豆', '红豆', '绿豆', '爬豆', '豇豆', '刀豆']:  # 豆类
        base_yield = np.random.randint(180, 280)  # 亩产180-280斤
        base_price = np.random.uniform(3.5, 5.5)  # 价格3.5-5.5元/斤
        base_cost = np.random.randint(400, 700)   # 成本400-700元/亩
    elif crop in ['小麦', '玉米', '谷子', '高粱', '黍子', '荞麦', '南瓜', '红薯', '莜麦', '大麦', '水稻', '糜子']:  # 粮食
        base_yield = np.random.randint(400, 600)  # 亩产400-600斤
        base_price = np.random.uniform(1.8, 3.2)  # 价格1.8-3.2元/斤
        base_cost = np.random.randint(500, 900)   # 成本500-900元/亩
    else:  # 蔬菜
        base_yield = np.random.randint(2500, 4500)  # 亩产2500-4500斤
        base_price = np.random.uniform(0.8, 2.5)    # 价格0.8-2.5元/斤
        base_cost = np.random.randint(800, 1500)    # 成本800-1500元/亩
    
    # 生成4年数据（加随机波动）
    for year in years:
        yield_val = base_yield * np.random.uniform(0.85, 1.15)
        price_val = base_price * np.random.uniform(0.90, 1.10)
        cost_val = base_cost * np.random.uniform(0.95, 1.05)
        
        # 产量（斤/亩）
        data_list.append({
            '年份': year,
            '作物名称': crop,
            '种植季次': 1,
            '亩产量/斤': round(yield_val, 1),
            '销售单价/元': round(price_val, 2),
            '种植成本/(元/亩)': round(cost_val, 2),
            '销售量/斤': 0  # 后续填充
        })

df_history = pd.DataFrame(data_list)

# 生成2023年销售量（作为baseline）
for crop in crops:
    # 假设2023年种植面积为总面积的随机分配
    if crop in ['小麦', '玉米', '水稻']:  # 主粮大面积种植
        planted_area = np.random.uniform(80, 150)
    elif crop in ['黄豆', '黑豆']:  # 豆类中等面积
        planted_area = np.random.uniform(30, 80)
    else:  # 其他作物小面积
        planted_area = np.random.uniform(5, 40)
    
    # 销售量 = 亩产 × 种植面积 × 0.95（损耗5%）
    mask = (df_history['作物名称'] == crop) & (df_history['年份'] == 2023)
    if mask.any():
        yield_2023 = df_history.loc[mask, '亩产量/斤'].values[0]
        sales = round(yield_2023 * planted_area * 0.95, 1)
        df_history.loc[mask, '销售量/斤'] = sales

# 添加需求预期列（2024年）
demand_list = []
for crop in crops:
    mask = (df_history['作物名称'] == crop) & (df_history['年份'] == 2023)
    if mask.any():
        sales_2023 = df_history.loc[mask, '销售量/斤'].values[0]
        # 需求在2023销售量基础上波动±20%
        demand = sales_2023 * np.random.uniform(0.8, 1.2)
        demand_list.append({
            '作物名称': crop,
            '2024年预期需求/斤': round(demand, 1)
        })

df_demand = pd.DataFrame(demand_list)

# ========== 保存到Excel ==========
with pd.ExcelWriter('data/附件1_地块信息.xlsx', engine='openpyxl') as writer:
    df_attachment1.to_excel(writer, sheet_name='地块与作物适配', index=False)

with pd.ExcelWriter('data/附件2_历史数据.xlsx', engine='openpyxl') as writer:
    df_history.to_excel(writer, sheet_name='2020-2023历史数据', index=False)
    df_demand.to_excel(writer, sheet_name='2024年需求预期', index=False)

print("✅ 数据生成完成！")
print(f"📁 附件1: data/附件1_地块信息.xlsx")
print(f"   - 地块数: {len(df_plots)}")
print(f"   - 总面积: {df_plots['地块面积/亩'].sum():.1f} 亩")
print(f"   - 作物数: {len(crops)}")
print(f"\n📁 附件2: data/附件2_历史数据.xlsx")
print(f"   - 历史记录: {len(df_history)} 条")
print(f"   - 2023年销售总量: {df_history[df_history['年份']==2023]['销售量/斤'].sum():.1f} 斤")
print(f"   - 2024年需求预期: {len(df_demand)} 种作物")
