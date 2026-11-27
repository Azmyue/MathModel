# -*- coding: utf-8 -*-
"""EDA-2: FFT 单位修正（波数差分频率→光学厚度）+ 局部放大看条纹形态"""
import pandas as pd
import numpy as np

base = '/mnt/data20g/math-modeling/B2025/data/'
meta = {1: ('碳化硅', 10, 2.58), 2: ('碳化硅', 15, 2.58), 3: ('硅', 10, 3.42), 4: ('硅', 15, 3.42)}

# 反射率有 0 和 >100 的点 → 先看数据质量
for i in [1, 2, 3, 4]:
    df = pd.read_excel(base + f'附件{i}.xlsx')
    rf = df.iloc[:, 1].values
    print(f'附件{i}: rf<=0 的点 {(rf<=0).sum()}, rf>=100 的点 {(rf>=100).sum()}')

print()
# 正确的条纹间隔法：相邻峰间距 Δν̃ (cm⁻¹) → d = 1/(2 n cosθ Δν̃)
for i in [1, 2, 3, 4]:
    df = pd.read_excel(base + f'附件{i}.xlsx')
    mat, ang, n_idx = meta[i]
    wn = df.iloc[:, 0].values.astype(float)
    rf = df.iloc[:, 1].values.astype(float)

    # 平滑后找峰
    from scipy.signal import find_peaks, savgol_filter
    rf_s = savgol_filter(rf, 51, 3)
    # 只在中段找（避开边缘噪声），峰要求显著
    mid = slice(len(wn)//6, 5*len(wn)//6)
    pk, props = find_peaks(rf_s[mid], prominence=1.0, distance=10)
    pk_wn = wn[mid][pk]
    dv = np.diff(pk_wn)
    dv_med = np.median(dv)
    th = np.cos(np.radians(ang))
    d_um = 1 / (2 * n_idx * dv_med * th)   # cm
    print(f'附件{i} ({mat}, {ang}°): 峰数={len(pk)}, 中位Δν̃={dv_med:.2f} cm⁻¹ → d≈{d_um*1e4:.2f} μm')
