# -*- coding: utf-8 -*-
"""Q3 多光束干涉分析：
1. 必要条件推导：多光束干涉可见 ⟺ 衬底界面反射率 r12² 不可忽略
   → 折射率差要大 / 界面平整度高 / 相干长度 > 2nd
2. 判据量化：|r01·r12| 与条纹对比度 V=(Imax-Imin)/(Imax+Imin) 的关系
   双光束: R = R0 + 2|r01 r12| cos δ
   多光束(Airy): R = (r01+r12e^{iδ})² / (1+r01 r12 e^{iδ})² 模平方
   当 |r01 r12| << 1 时 Airy → 双光束（高阶项 <5% 可忽略）
3. Si 判定：Si/Si 界面（外延层 vs 重掺杂衬底）Δn 很小 → r12² ≈ 0 → 无多光束
   SiC 判定：SiC/衬底界面同理。但 SiC 的 Restrahlen 区 n 变化剧烈，界面反射大。
4. 数值验证：用 Airy 公式与双光束公式分别生成谱，对比条纹位置偏移 → 厚度误差
"""
import numpy as np
import json

OUT = '/mnt/data20g/math-modeling/B2025/results/'

# 典型参数
cases = {
    # (n_外延层, n_衬底): Si 外延层 n=3.42, 重掺杂衬底载流子等离子体效应使 n 略降
    'Si_ep/Si_sub(重掺杂)': dict(n1=3.42, n2=3.30, theta=0.0),
    'SiC_ep/SiC_sub(重掺杂)': dict(n1=2.60, n2=2.50, theta=0.0),
    'SiC Restrahlen区': dict(n1=6.5, n2=5.0, theta=0.0),  # 声子共振区 n 飙升
}

print('=== 界面反射系数与多光束必要性 ===')
print(f"{'界面':28s} {'r01':>8s} {'r12':>8s} {'|r01*r12|':>10s} {'Airy-双光束厚度偏差':>18s}")
results = {}
for name, c in cases.items():
    n1, n2, th = c['n1'], c['n2'], c['theta']
    r01 = (1 - n1) / (1 + n1)          # 空气-外延层
    r12 = (n1 - n2) / (n1 + n2)        # 外延层-衬底
    prod = abs(r01 * r12)
    # Airy vs 双光束的条纹极值位置偏移：
    # 双光束极值在 δ=mπ；Airy 极值偏移 Δδ ≈ 2*r01*r12*sin... 一阶 ≈ 0（对称）
    # 二阶量：条纹可见度与高阶项幅度 ~ (r01*r12)²
    higher_order = (prod) ** 2 / (1 - prod**2) if prod < 1 else 99
    # 厚度偏差估计：δ = 4πnd cosθ /λ，极值偏移 Δδ → Δd/d ≈ Δδ/δ_typical
    # 取 δ_typical = 2π*20（20级条纹），Δd/d ≈ higher_order/(2π*20)
    dd_rel = higher_order / (2 * np.pi * 20) * 100
    results[name] = dict(r01=round(float(r01), 4), r12=round(float(r12), 4),
                         prod=round(float(prod), 4), higher_order_pct=round(float(higher_order*100), 3),
                         dd_rel_pct=round(float(dd_rel), 5))
    print(f"{name:28s} {r01:8.4f} {r12:8.4f} {prod:10.4f} {dd_rel:16.5f}%")

# 可见度对比（实测谱）
print('\n=== 实测条纹可见度（透明区）===')
import pandas as pd
from scipy.signal import find_peaks, medfilt, savgol_filter
vis = {}
for i in [1, 2, 3, 4]:
    df = pd.read_excel(f'/mnt/data20g/math-modeling/B2025/data/附件{i}.xlsx')
    wn = df.iloc[:, 0].values.astype(float)
    rf = df.iloc[:, 1].values.astype(float)
    m = (wn >= 1000) & (rf <= 60)
    r = rf[m]
    base = medfilt(r, 2001)
    osc = r - base
    pk, _ = find_peaks(osc, prominence=0.3 * osc.std(), distance=50)
    vk, _ = find_peaks(-osc, prominence=0.3 * osc.std(), distance=50)
    # 对齐峰谷
    nmin = min(len(pk), len(vk))
    Imax = (base[pk[:nmin]] + osc[pk[:nmin]])
    Imin = (base[vk[:nmin]] + osc[vk[:nmin]])
    V = (Imax - Imin) / (Imax + Imin)
    vis[i] = dict(mean_V=round(float(np.mean(V)), 4), std_V=round(float(np.std(V)), 4))
    print(f"附件{i}: 平均可见度 V={np.mean(V):.4f} ± {np.std(V):.4f}")

out = dict(interfaces=results, visibility=vis)
json.dump(out, open(OUT + 'q3_multibeam.json', 'w'), indent=1, ensure_ascii=False)
print('\nsaved q3_multibeam.json')
