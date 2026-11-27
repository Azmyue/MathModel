# -*- coding: utf-8 -*-
"""同步 result 副本到 paper/ 并打印 result2 汇总"""
import shutil
import pandas as pd

base = '/mnt/data20g/math-modeling/A2025/'
for f in ["result1.xlsx", "result2.xlsx", "result3.xlsx"]:
    shutil.copy(base + "results/" + f, base + "paper/" + f)

df = pd.read_excel(base + "results/result2.xlsx")
print(df.to_string())
print("sum:", df["有效干扰时长(s)"].sum())
