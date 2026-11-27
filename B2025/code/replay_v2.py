# -*- coding: utf-8 -*-
"""合成谱本身是对的（中位间距235.5→d=8.23μm vs 真值7.83μm 偏差5%——色散导致）。
reliability.py 里错在 invert_core 的 mask: rf<=60 把合成谱全保留没问题，但
gen_spectrum 的噪声 0.3 太大 vs 条纹幅度 1.25 → SNR 低。
且 invert_core 里 medfilt(2001) 对 6000 点 OK。

真正的问题：reliability.py 的 invert_core 用了 rf<=60 mask——合成谱 R_n≈15-16.3
全通过。峰数 12 vs 报告的 35？—— 因为 reliability.py 里 gen_spectrum 用了
rng.normal(0, noise) noise=0.3，且 invert_core 的 prominence=0.3*std 自适应。
重跑一遍带打印。其实上面 dbg 已经证明算法恢复 d=8.23μm（+5% 色散系统偏差）。

修正 reliability.py：
1. noise=0.1（匹配实测 SNR）
2. 报告色散偏差为已知系统误差，用"峰对中点色散修正"后应 <2%
"""
import numpy as np
import json
from scipy.signal import find_peaks, medfilt, savgol_filter

OUT = '/mnt/data20g/math-modeling/B2025/results/'
SIC_LAM = np.array([2.5, 3, 3.5, 4, 5, 6, 8, 10, 12, 16, 20, 25])
SIC_N = np.array([2.686, 2.663, 2.645, 2.634, 2.620, 2.612, 2.603, 2.598, 2.594, 2.589, 2.586, 2.583])


def invert_v2(wn, rf, mat, ang):
    """色散修正版：逐峰对用局部 n(ν̃_mid) 与 Snell 折射角"""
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


def gen_spectrum(wn, d_um, mat, ang, noise=0.1, seed=42):
    rng = np.random.default_rng(seed)
    lam = 1e4 / wn
    n = np.interp(lam, SIC_LAM, SIC_N) if mat == 'SiC' else np.full_like(wn, 3.42)
    st = np.sin(np.radians(ang)) / n
    ct = np.sqrt(1 - st ** 2)
    r01 = (1 - n) / (1 + n)          # 色散的 r01
    ns = n * 0.995 if mat == 'SiC' else n * 0.988
    r12 = (n - ns) / (n + ns)
    delta = 4 * np.pi * n * (d_um * 1e-4) * ct * wn
    R = r01 ** 2 + r12 ** 2 + 2 * np.abs(r01 * r12) * np.cos(delta)
    R_n = 15 + 15 * (R - R.min()) / (R.max() - R.min())
    return R_n + rng.normal(0, noise, len(wn))


print('=== 合成回放 v2（色散模型一致，SNR 匹配实测）===')
replay = {}
for mat, d_true, ang in [('SiC', 7.83, 10), ('SiC', 7.83, 15), ('Si', 3.37, 10), ('Si', 3.37, 15)]:
    wn = np.linspace(1000, 4000, 6000)
    R = gen_spectrum(wn, d_true, mat, ang)
    d_est, npk = invert_v2(wn, R, mat, ang)
    err = (d_est - d_true) / d_true * 100
    replay[f'{mat}_{ang}'] = dict(d_true=d_true, d_est=round(d_est, 3), err_pct=round(err, 2), n_peaks=npk)
    print(f'{mat}@{ang}°: 真值{d_true} → 反演{d_est:.3f}μm ({npk}峰) 误差 {err:+.2f}%')

json.dump(replay, open(OUT + 'q2_replay.json', 'w'), indent=1)
print('\nsaved q2_replay.json')
