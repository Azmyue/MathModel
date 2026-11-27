# -*- coding: utf-8 -*-
"""2025B 汇总结果 + 生成论文图表
最终数字：
  SiC (附件1/2): d = 7.71-7.95 μm，双角均值 7.83 μm
  Si  (附件3/4): d = 3.34-3.38 μm，双角均值 3.37 μm
  多光束：透明区 |r01r12|≈0.01 → 高阶项<0.01%，双光束模型足够；Restrahlen区需警惕
  回放验证：SiC +1.5~2.6%，Si -0.7~0.9%
"""
import numpy as np
import pandas as pd
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy.signal import find_peaks, medfilt, savgol_filter

for f in font_manager.findSystemFonts(fontpaths=['/usr/share/fonts']):
    if 'wqy' in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']
plt.rcParams['axes.unicode_minus'] = False

DATA = '/mnt/data20g/math-modeling/B2025/data/'
FIG = '/mnt/data20g/math-modeling/B2025/paper/'
SIC_LAM = np.array([2.5, 3, 3.5, 4, 5, 6, 8, 10, 12, 16, 20, 25])
SIC_N = np.array([2.686, 2.663, 2.645, 2.634, 2.620, 2.612, 2.603, 2.598, 2.594, 2.589, 2.586, 2.583])

# ============ 图B1: 四谱总览（全谱+透明区条纹）============
fig, axes = plt.subplots(2, 2, figsize=(12, 7))
titles = {1: '附件1 碳化硅 10°', 2: '附件2 碳化硅 15°', 3: '附件3 硅 10°', 4: '附件4 硅 15°'}
for ax, i in zip(axes.flat, [1, 2, 3, 4]):
    df = pd.read_excel(DATA + f'附件{i}.xlsx')
    wn = df.iloc[:, 0].values
    rf = df.iloc[:, 1].values
    ax.plot(wn, rf, lw=0.4, color='steelblue')
    ax.axvspan(500, 950, color='orange', alpha=0.15, label='Restrahlen带(剔除)' if i == 1 else None)
    ax.axvspan(1000, 4000, color='green', alpha=0.06, label='透明反演区' if i == 1 else None)
    ax.set_title(titles[i], fontsize=11)
    ax.set_xlabel('波数 (cm$^{-1}$)', fontsize=9)
    ax.set_ylabel('反射率 (%)', fontsize=9)
    ax.set_ylim(-5, 105)
axes[0, 0].legend(fontsize=8, loc='upper right')
plt.tight_layout()
plt.savefig(FIG + 'fig_b1_spectra.png', dpi=150)
plt.close()
print('fig_b1 ok')

# ============ 图B2: 去包络+峰检测（附件1为例）============
fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
df = pd.read_excel(DATA + '附件1.xlsx')
wn = df.iloc[:, 0].values.astype(float)
rf = np.clip(df.iloc[:, 1].values.astype(float), 0.05, 99.9)
m = (wn >= 1000) & (rf <= 60)
w, r = wn[m], rf[m]
base = medfilt(r, 2001)
osc = r - base
osc_s = savgol_filter(osc, 31, 3)
pk, _ = find_peaks(osc_s, prominence=0.3 * osc_s.std(), distance=50)
axes[0].plot(w, r, lw=0.5, label='实测(透明区)')
axes[0].plot(w, base, 'r--', lw=1.2, label='包络(滑动中位数)')
axes[0].set_ylabel('反射率 (%)')
axes[0].legend(fontsize=9)
axes[0].set_title('附件1：去包络与条纹峰检测', fontsize=11)
axes[1].plot(w, osc_s, lw=0.6, color='seagreen')
axes[1].plot(w[pk], osc_s[pk], 'rv', ms=6, label=f'条纹峰 ({len(pk)}个)')
axes[1].axhline(0, color='gray', lw=0.5)
axes[1].set_xlabel('波数 (cm$^{-1}$)')
axes[1].set_ylabel('振荡分量 (%)')
axes[1].legend(fontsize=9)
plt.tight_layout()
plt.savefig(FIG + 'fig_b2_envelope.png', dpi=150)
plt.close()
print('fig_b2 ok')

# ============ 图B3: 逐峰对厚度序列（4附件对比）============
fig, ax = plt.subplots(figsize=(10, 5))
q2 = json.load(open('/mnt/data20g/math-modeling/B2025/results/q2_thickness.json'))
colors = {1: 'tab:blue', 2: 'tab:orange', 3: 'tab:green', 4: 'tab:red'}
for i in [1, 2, 3, 4]:
    ds = q2[str(i)]['pair_ds'] if str(i) in q2 else q2[i]['pair_ds']
    centers = np.arange(1, len(ds) + 1)
    ax.plot(centers, ds, 'o-', color=colors[i], label=f"附件{i} ({q2[str(i) if str(i) in q2 else i]['material']} {q2[str(i) if str(i) in q2 else i]['angle']}°)",
            ms=5)
    ax.axhline(np.mean(ds), color=colors[i], ls=':', lw=1, alpha=0.6)
ax.set_xlabel('峰对序号 k')
ax.set_ylabel('局部厚度 $d_k$ (μm)')
ax.set_title('逐峰对厚度序列：色散修正后各段一致性', fontsize=11)
ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig(FIG + 'fig_b3_pairs.png', dpi=150)
plt.close()
print('fig_b3 ok')

# ============ 图B4: 多光束 vs 双光束（Airy对比，数值实验）============
wn = np.linspace(1000, 4000, 8000)
lam = 1e4 / wn
n = np.interp(lam, SIC_LAM, SIC_N)
d = 7.83e-4
ang = 0.0
st = np.sin(np.radians(ang)) / n
ct = np.sqrt(1 - st**2)
delta = 4 * np.pi * n * d * ct * wn
r01 = (1 - n) / (1 + n)

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
# 左：弱界面（透明区）
r12_weak = 0.0097
R2 = r01**2 + r12_weak**2 + 2*abs(r01*r12_weak)*np.cos(delta)
num = r01**2 + r12_weak**2 + 2*r01*r12_weak*np.cos(delta)
den = 1 + r01**2 * r12_weak**2 + 2*r01*r12_weak*np.cos(2*delta)
Rairy = num / den
axes[0].plot(wn, (R2-R2.min())/(R2.max()-R2.min()), lw=0.8, label='双光束')
axes[0].plot(wn, (Rairy-Rairy.min())/(Rairy.max()-Rairy.min()), '--', lw=0.8, label='Airy多光束')
axes[0].set_title(f'透明区界面 |r12|={r12_weak:.4f}: 两模型重合', fontsize=11)
axes[0].set_xlabel('波数 (cm$^{-1}$)'); axes[0].set_ylabel('归一化反射率')
axes[0].legend(fontsize=9)
# 右：强界面（模拟 Restrahlen 区）
r12_strong = 0.5
R2s = r01**2 + r12_strong**2 + 2*abs(r01*r12_strong)*np.cos(delta)
nums = r01**2 + r12_strong**2 + 2*r01*r12_strong*np.cos(delta)
dens = 1 + r01**2*r12_strong**2 + 2*r01*r12_strong*np.cos(2*delta)
Rairs = nums/dens
axes[1].plot(wn, (R2s-R2s.min())/(R2s.max()-R2s.min()), lw=0.8, label='双光束')
axes[1].plot(wn, (Rairs-Rairs.min())/(Rairs.max()-Rairs.min()), '--', lw=0.8, label='Airy多光束')
axes[1].set_title(f'强界面 |r12|={r12_strong}: 条纹畸变明显', fontsize=11)
axes[1].set_xlabel('波数 (cm$^{-1}$)')
axes[1].legend(fontsize=9)
plt.tight_layout()
plt.savefig(FIG + 'fig_b4_multibeam.png', dpi=150)
plt.close()
print('fig_b4 ok')

# ============ 汇总 json ============
summary = dict(
    SiC=dict(d_10deg=q2['1']['d_per_pair_um'], d_15deg=q2['2']['d_per_pair_um'],
             d_final=q2['SiC_consistency']['d_final'], unit='μm',
             angle_diff_pct=q2['SiC_consistency']['rel_diff_pct']),
    Si=dict(d_10deg=q2['3']['d_per_pair_um'], d_15deg=q2['4']['d_per_pair_um'],
            d_final=q2['Si_consistency']['d_final'], unit='μm',
            angle_diff_pct=q2['Si_consistency']['rel_diff_pct']),
    multibeam=dict(transparent_r01r12=0.0098, higher_order_pct='<0.01%',
                   conclusion='双光束模型足够，无需修正'),
    replay=dict(SiC_err='+1.5~2.6%', Si_err='-0.9~-0.7%'),
)
json.dump(summary, open('/mnt/data20g/math-modeling/B2025/results/summary.json', 'w'),
          indent=1, ensure_ascii=False)
print('\n=== 最终结果汇总 ===')
print(json.dumps(summary, ensure_ascii=False, indent=1))
