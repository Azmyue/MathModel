# -*- coding: utf-8 -*-
"""诊断3：相位模型 vs 实测条纹的系统性失配在哪？
实测峰间距从 69 增至 248 cm⁻¹（波数越高越疏）——而 2nd·cosθt·d 模型预测周期只缓变。
检查：用相邻峰对反演的 d_k 序列是否单调漂移 -> 说明色散/几何项吸收不完备。
"""
import numpy as np, pandas as pd, json
from scipy.signal import savgol_filter, find_peaks, medfilt

t=json.load(open('results/q2_thickness.json'))
ds=t['1']['pair_ds']; pks=t['1']['peak_wavenumbers']
print("attachment1 pair_ds sequence (low->high wavenumber):")
mids=[(pks[k]+pks[k+1])/2 for k in range(len(pks)-1)]
for m,d in zip(mids,ds): print(f"  nu_mid={m:8.1f}  d_k={d:7.3f}")
print("range:", min(ds), "->", max(ds))
# correlation with wavenumber
c=np.corrcoef(mids,ds)[0,1]
print("corr(d_k, nu_mid) =", round(float(c),4))
