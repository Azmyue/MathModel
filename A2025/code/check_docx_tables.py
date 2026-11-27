# -*- coding: utf-8 -*-
"""核对 paper.docx 表格速度列与 result3.xlsx 的一致性"""
import zipfile
import pandas as pd

z = zipfile.ZipFile('/mnt/data20g/math-modeling/A2025/paper/paper.docx')
xml = z.read('word/document.xml').decode('utf8')
for k in [">134<", ">133<", ">138<", ">135<", ">126.5<", ">297.6<"]:
    print(k, xml.count(k), end=' | ')
print()
df = pd.read_excel('/mnt/data20g/math-modeling/A2025/results/result3.xlsx')
print(df[['无人机编号', '无人机运动方向(°)', '无人机运动速度(m/s)']].to_string())
