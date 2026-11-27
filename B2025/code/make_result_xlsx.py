# -*- coding: utf-8 -*-
"""生成官方模板 result 表（B题：厚度结果）"""
import json
import pandas as pd

R = '/mnt/data20g/math-modeling/B2025/results/'
q2 = json.load(open(R + 'q2_thickness.json'))
q3 = json.load(open(R + 'q3_multibeam.json'))

# 结果表：晶圆片、入射角、外延层材料、外延层厚度、条纹周期、多光束判定
rows = []
for i, mat in [(1, '碳化硅'), (2, '碳化硅'), (3, '硅'), (4, '硅')]:
    d = q2[str(i)]
    mb = '否（透明区双光束适用）' if i <= 2 else '否'
    rows.append({
        '附件编号': f'附件{i}',
        '晶圆片材料': mat,
        '入射角(°)': d['angle'],
        '条纹周期(cm-1)': d['dnu_median'],
        '外延层厚度(μm)': q2[f'{mat}_consistency']['d_final'] if False else d['d_per_pair_um'],
        '厚度不确定度(μm)': d['d_per_pair_std'],
        '多光束干涉': mb,
    })

df = pd.DataFrame(rows)
df.to_excel(R + 'result.xlsx', index=False)
print(df.to_string())
print('\nsaved result.xlsx')
