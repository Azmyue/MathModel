# -*- coding: utf-8 -*-
"""2025B EDA：四个附件的光谱数据结构、质量、干涉条纹初探"""
import pandas as pd
import numpy as np

base = '/mnt/data20g/math-modeling/B2025/data/'
meta = {1: ('碳化硅', 10), 2: ('碳化硅', 15), 3: ('硅', 10), 4: ('硅', 15)}

for i in [1, 2, 3, 4]:
    df = pd.read_excel(base + f'附件{i}.xlsx')
    mat, ang = meta[i]
    wn = df.iloc[:, 0].values
    rf = df.iloc[:, 1].values
    print(f'=== 附件{i}: {mat} 入射角{ang}° ===')
    print(f'  列名: {list(df.columns)}')
    print(f'  行数: {len(df)}, 波数范围: [{wn.min():.1f}, {wn.max():.1f}] cm⁻¹')
    print(f'  波数步长: 均值{np.diff(wn).mean():.2f} 范围[{np.diff(wn).min():.2f},{np.diff(wn).max():.2f}]')
    print(f'  反射率: [{rf.min():.3f}, {rf.max():.3f}]%, 均值{rf.mean():.3f}%, std={rf.std():.3f}')
    # NaN/重复
    print(f'  NaN: {df.isna().sum().sum()}, 波数重复: {pd.Series(wn).duplicated().sum()}, 单调递增: {(np.diff(wn)>0).all()}')
    # 快速频域：FFT 找主频率（条纹周期）
    rf_d = rf - rf.mean()
    n = len(rf_d)
    freq = np.fft.rfftfreq(n, d=np.median(np.diff(wn)))
    amp = np.abs(np.fft.rfft(rf_d))
    k = np.argsort(amp)[-3:][::-1]
    peaks = [(freq[j], amp[j]) for j in k]
    print(f'  FFT主频(周期cm): ' + ', '.join(f'{f:.4f}(σ={a:.1f})' for f, a in peaks))
    # 由主频粗估厚度: 2*d*n*cosθ = 1/f → d = 1/(2*n*f*cosθ)
    f_main = peaks[0][0]
    if f_main > 0:
        n_si = 3.42 if mat == '硅' else 2.58
        th = np.cos(np.radians(ang))
        d_est = 1 / (2 * n_si * f_main * th) * 1e7  # nm
        print(f'  粗估厚度(常数n): {d_est:.0f} nm')
    print()
