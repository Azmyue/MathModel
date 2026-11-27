# -*- coding: utf-8 -*-
"""2025B Q2 正式反演 v2：
关键认知（来自谱形态观察）：
- SiC 的 Restrahlen 带（~500-900 cm⁻¹）是晶格振动区，反射率≈95%，必须剔除
- 外延层干涉条纹 = 中红外透明区（1000-4000 cm⁻¹）的慢周期振荡
  SiC: 周期 ~270-330 cm⁻¹ → d≈6-10 μm；Si: ~400 cm⁻¹ → d≈3.5 μm

算法（论文口径）：
  Step1 清洗：截幅+SG平滑+MAD野点替换
  Step2 透明区选取：剔除 Restrahlen/强吸收带（反射率>60% 或谱形异常段）
  Step3 去包络：滑动中位数（kernel >> 条纹周期）
  Step4 条纹周期：峰检测（SG平滑+prominence 自适应），取中位峰间距
  Step5 色散修正：n(λ) 插值（SiC 文献点 / Si 常数），分段计算 d(ν̃_k) 取均值
  Step6 双角互证：附件1 vs 附件2 同一晶圆 → 厚度一致性检验
"""
import numpy as np
import pandas as pd
import json
from scipy.signal import find_peaks, savgol_filter

DATA = '/mnt/data20g/math-modeling/B2025/data/'
OUT = '/mnt/data20g/math-modeling/B2025/results/'

# SiC 文献折射率点 (λ μm → n)
SIC_LAM = np.array([2.5, 3, 3.5, 4, 5, 6, 8, 10, 12, 16, 20, 25])
SIC_N   = np.array([2.686, 2.663, 2.645, 2.634, 2.620, 2.612, 2.603, 2.598, 2.594, 2.589, 2.586, 2.583])
N_SI = 3.42


def load_clean(i):
    df = pd.read_excel(DATA + f'附件{i}.xlsx')
    wn = df.iloc[:, 0].values.astype(float)
    rf = df.iloc[:, 1].values.astype(float)
    rf_s = savgol_filter(rf, 51, 3)
    resid = np.abs(rf - rf_s)
    mad = np.median(resid) * 1.4826
    bad = resid > 4 * mad
    rf_c = rf.copy()
    rf_c[bad] = rf_s[bad]
    return wn, rf_c, int(bad.sum())


def n_of(wn_arr, mat):
    lam = 1e4 / wn_arr
    if mat == 'SiC':
        return np.interp(lam, SIC_LAM, SIC_N)
    return np.full_like(wn_arr, N_SI)


def invert(i, mat, ang):
    wn, rf, nbad = load_clean(i)

    # 透明区选取：反射率 < 60%（剔除 Restrahlen），且 >1000 cm⁻¹（避开吸收边）
    mask = (wn >= 1000) & (rf <= 60)
    w, r = wn[mask], rf[mask]

    # 去包络：条纹周期~300cm⁻¹≈620点 → 滑动中位数核取 ~2000点（>>周期）
    from scipy.signal import medfilt
    base = medfilt(r, kernel_size=2001)
    osc = r - base

    # 峰检测
    osc_s = savgol_filter(osc, 31, 3)
    prom = 0.3 * osc_s.std()
    pk, props = find_peaks(osc_s, prominence=prom, distance=50)
    pk_wn = w[pk]
    # 谷检测（用于峰-谷交替验证）
    vk, _ = find_peaks(-osc_s, prominence=prom, distance=50)

    # 逐对峰间距 → 色散修正厚度
    ds = []
    for k in range(len(pk_wn) - 1):
        dnu = pk_wn[k + 1] - pk_wn[k]
        nu_mid = 0.5 * (pk_wn[k] + pk_wn[k + 1])
        lam_mid = 1e4 / nu_mid
        n_m = float(np.interp(lam_mid, SIC_LAM, SIC_N)) if mat == 'SiC' else N_SI
        ct = np.cos(np.radians(ang))
        # 精确折射角: sinθ_t = sinθ_i / n
        st = np.sin(np.radians(ang)) / n_m
        ct = np.sqrt(1 - st * st)
        ds.append(1e4 / (2 * n_m * ct * dnu))
    ds = np.array(ds)

    # 鲁棒统计
    q1, q3 = np.percentile(ds, [25, 75]) if len(ds) > 3 else (ds.min(), ds.max())
    iqr = q3 - q1
    good = ds[(ds >= q1 - 1.0 * iqr) & (ds <= q3 + 1.0 * iqr)]
    d_mean = float(np.mean(good))
    d_std = float(np.std(good))

    # 全段平均周期法（交叉验证）
    dnu_med = float(np.median(np.diff(pk_wn)))
    n_mid = float(np.interp(1e4 / np.median(pk_wn), SIC_LAM, SIC_N)) if mat == 'SiC' else N_SI
    st = np.sin(np.radians(ang)) / n_mid
    ct = np.sqrt(1 - st * st)
    d_med = 1e4 / (2 * n_mid * ct * dnu_med)

    res = dict(
        attachment=i, material=mat, angle=ang, n_outlier=nbad,
        n_peaks=len(pk), n_valleys=len(vk),
        valid_range=[float(w[0]), float(w[-1])],
        dnu_median=round(dnu_med, 2),
        d_per_pair_um=round(d_mean, 3), d_per_pair_std=round(d_std, 3),
        d_median_um=round(float(d_med), 3),
        pair_ds=[round(float(x), 3) for x in ds],
        peak_wavenumbers=[round(float(x), 1) for x in pk_wn],
    )
    print(f"附件{i} {mat} {ang}°: {len(pk)}峰 | Δν̃={dnu_med:.1f} cm⁻¹ | "
          f"d={d_mean:.3f}±{d_std:.3f} μm (中位法 {d_med:.3f}) | 逐对偏差±{d_std/d_mean*100:.1f}%")
    return res


if __name__ == '__main__':
    out = {}
    for i, mat, ang in [(1, 'SiC', 10), (2, 'SiC', 15), (3, 'Si', 10), (4, 'Si', 15)]:
        out[i] = invert(i, mat, ang)

    # 双角互证
    d1 = out[1]['d_per_pair_um']; d2 = out[2]['d_per_pair_um']
    d3 = out[3]['d_per_pair_um']; d4 = out[4]['d_per_pair_um']
    out['SiC_consistency'] = dict(d_10deg=d1, d_15deg=d2,
                                  rel_diff_pct=round(abs(d1 - d2) / ((d1 + d2) / 2) * 100, 2),
                                  d_final=round((d1 + d2) / 2, 3))
    out['Si_consistency'] = dict(d_10deg=d3, d_15deg=d4,
                                 rel_diff_pct=round(abs(d3 - d4) / ((d3 + d4) / 2) * 100, 2),
                                 d_final=round((d3 + d4) / 2, 3))
    print(f"\nSiC 双角互证: {d1:.3f} vs {d2:.3f} μm → 相对偏差 {out['SiC_consistency']['rel_diff_pct']}%, "
          f"取 {out['SiC_consistency']['d_final']} μm")
    print(f"Si  双角互证: {d3:.3f} vs {d4:.3f} μm → 相对偏差 {out['Si_consistency']['rel_diff_pct']}%, "
          f"取 {out['Si_consistency']['d_final']} μm")

    json.dump(out, open(OUT + 'q2_thickness.json', 'w'), indent=1, ensure_ascii=False)
    print('\nsaved', OUT + 'q2_thickness.json')
