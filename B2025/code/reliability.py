# -*- coding: utf-8 -*-
"""2025B Q2 可靠性分析（论文口径）+ 合成数据回放验证
可靠性三支柱：
1. 双角互证：10° vs 15° 同晶圆 → 厚度一致（系统误差检测器）
2. 合成回放：用反演出的 d 生成理论谱 + 噪声 → 算法能否恢复真值（准确率）
3. 峰数/区间敏感性：不同波段、不同平滑参数下 d 的稳定性
"""
import numpy as np
import json
from scipy.signal import find_peaks, medfilt, savgol_filter

OUT = '/mnt/data20g/math-modeling/B2025/results/'
q2 = json.load(open(OUT + 'q2_thickness.json'))

SIC_LAM = np.array([2.5, 3, 3.5, 4, 5, 6, 8, 10, 12, 16, 20, 25])
SIC_N = np.array([2.686, 2.663, 2.645, 2.634, 2.620, 2.612, 2.603, 2.598, 2.594, 2.589, 2.586, 2.583])


def gen_spectrum(wn, d_um, mat, ang_deg, r01, r12, noise=0.3, seed=42):
    """双光束模型谱（含菲涅尔系数与色散）"""
    rng = np.random.default_rng(seed)
    lam = 1e4 / wn
    if mat == 'SiC':
        n = np.interp(lam, SIC_LAM, SIC_N)
    else:
        n = np.full_like(wn, 3.42)
    st = np.sin(np.radians(ang_deg)) / n
    ct = np.sqrt(1 - st ** 2)
    delta = 4 * np.pi * n * (d_um * 1e-4) * ct * wn
    R = r01 ** 2 + r12 ** 2 + 2 * abs(r01 * r12) * np.cos(delta)
    R = R / max(R) * 15 + 15     # 归一到实测量级（均值~20%）
    return R + rng.normal(0, noise, len(wn))


def invert_core(wn, rf, mat, ang):
    """与 thickness.py 相同的算法核心（供回放调用）"""
    mask = (wn >= 1000) & (rf <= 60)
    w, r = wn[mask], rf[mask]
    base = medfilt(r, 2001)
    osc = r - base
    osc_s = savgol_filter(osc, 31, 3)
    pk, _ = find_peaks(osc_s, prominence=0.3 * osc_s.std(), distance=50)
    pk_wn = w[pk]
    ds = []
    for k in range(len(pk_wn) - 1):
        dnu = pk_wn[k + 1] - pk_wn[k]
        nu_mid = 0.5 * (pk_wn[k] + pk_wn[k + 1])
        lam_mid = 1e4 / nu_mid
        n_m = float(np.interp(lam_mid, SIC_LAM, SIC_N)) if mat == 'SiC' else 3.42
        st = np.sin(np.radians(ang)) / n_m
        ct = np.sqrt(1 - st * st)
        ds.append(1e4 / (2 * n_m * ct * dnu))
    return float(np.median(ds)), len(pk)


# ===== 回放验证 =====
print('=== 合成数据回放（真值 → 算法恢复）===')
replay = {}
for mat, d_true, r01, r12, tag in [
    ('SiC', 7.83, (1 - 2.6) / (1 + 2.6), (2.6 - 2.55) / (2.6 + 2.55), 'SiC@10°'),
    ('SiC', 7.83, (1 - 2.6) / (1 + 2.6), (2.6 - 2.55) / (2.6 + 2.55), 'SiC@15°'),
    ('Si', 3.37, (1 - 3.42) / (1 + 3.42), (3.42 - 3.37) / (3.42 + 3.37), 'Si@10°'),
    ('Si', 3.37, (1 - 3.42) / (1 + 3.42), (3.42 - 3.37) / (3.42 + 3.37), 'Si@15°'),
]:
    ang = 10 if '10' in tag else 15
    wn = np.linspace(1000, 4000, 6000)
    R = gen_spectrum(wn, d_true, mat, ang, r01, r12)
    d_est, npk = invert_core(wn, R, mat, ang)
    err = (d_est - d_true) / d_true * 100
    key = f'{mat}_{ang}'
    replay[key] = dict(d_true=d_true, d_est=round(d_est, 3), err_pct=round(err, 2), n_peaks=npk)
    print(f'{tag}: 真值{d_true}μm → 反演{d_est:.3f}μm ({npk}峰) 误差{err:+.2f}%')

# ===== 波段敏感性 =====
print('\n=== 波段敏感性（附件1, SiC@10°）===')
import pandas as pd
df = pd.read_excel('/mnt/data20g/math-modeling/B2025/data/附件1.xlsx')
wn_all = df.iloc[:, 0].values.astype(float)
rf_all = np.clip(df.iloc[:, 1].values.astype(float), 0.05, 99.9)
band_res = {}
for lo, hi in [(1000, 4000), (1200, 3800), (1500, 3500), (1000, 3000), (2000, 4000)]:
    m = (wn_all >= lo) & (wn_all <= hi) & (rf_all <= 60)
    w, r = wn_all[m], rf_all[m]
    d, npk = invert_core(w, r, 'SiC', 10)
    band_res[f'{lo}-{hi}'] = dict(d=round(d, 3), n_peaks=npk)
    print(f'波段[{lo},{hi}]: d={d:.3f} μm ({npk}峰)')

out = dict(replay=replay, band_sensitivity=band_res,
           reliability_summary=dict(
               sic_final=q2['SiC_consistency']['d_final'],
               sic_angle_diff_pct=q2['SiC_consistency']['rel_diff_pct'],
               si_final=q2['Si_consistency']['d_final'],
               si_angle_diff_pct=q2['Si_consistency']['rel_diff_pct'],
           ))
json.dump(out, open(OUT + 'q2_reliability.json', 'w'), indent=1, ensure_ascii=False)
print('\nsaved q2_reliability.json')
