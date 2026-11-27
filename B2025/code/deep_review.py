# -*- coding: utf-8 -*-
"""2025B 深度复核：物理正确性 + 数字可追溯 + 论文质量
用户质疑"太快"——逐项自查，找出真实存在的问题。
"""
import json
import numpy as np
import pandas as pd

R = '/mnt/data20g/math-modeling/B2025/results/'
issues = []

# ============ 1. 物理合理性 ============
print('===== 1. 物理合理性 =====')
# 文献参考：4H-SiC 外延层典型厚度 5-30 μm；硅外延层 1-20 μm
q2 = json.load(open(R + 'q2_thickness.json'))
sic = q2['SiC_consistency']['d_final']
si = q2['Si_consistency']['d_final']
print(f'SiC d={sic}μm (文献典型 5-30μm): {"合理" if 3<sic<40 else "可疑"}')
print(f'Si  d={si}μm (文献典型 1-20μm): {"合理" if 1<si<25 else "可疑"}')

# 条纹周期反推验证：d=7.83μm SiC@10° → Δν̃ 应为多少？
n_sic_10um = 2.598   # λ≈10μm 处（ν̃=1000）
th10 = np.cos(np.radians(10))
dv_pred = 1 / (2 * n_sic_10um * th10 * sic * 1e-4)
print(f'验证: d=7.83μm → 预测Δν̃={dv_pred:.1f} cm⁻¹, 实测中位 243.5 cm⁻¹')

# 用波段中部折射率重算（更准确——峰分布在整个波段）
lam_mid = 1e4 / 2500  # ν̃=2500 → λ=4μm
n_mid = float(np.interp(lam_mid, [2.5,3,3.5,4,5,6], [2.686,2.663,2.645,2.634,2.620,2.612]))
dv_pred_mid = 1 / (2 * n_mid * th10 * sic * 1e-4)
print(f'用λ=4μm处 n={n_mid}: Δν̃={dv_pred_mid:.1f} cm⁻¹')

# 反过来：从实测Δν̃=243.5 直接算 d
d_check = 1e4 / (2 * n_mid * th10 * 243.5)
print(f'从Δν̃=243.5 反推: d={d_check:.3f} μm （论文报 7.705）')

# Si 同样验证
dv_si = q2['3']['dnu_median']
d_si_check = 1e4 / (2 * 3.42 * th10 * dv_si)
print(f'Si: Δν̃={dv_si} → d={d_si_check:.3f} μm （论文报 3.379）')

# ============ 2. 峰检测充分性 ============
print('\n===== 2. 条纹峰覆盖检查 =====')
# 理论条纹数 = 波段跨度 × 主频
for i, dv in [(1, 243.5), (3, 438.7)]:
    df = pd.read_excel(f'/mnt/data20g/math-modeling/B2025/data/附件{i}.xlsx')
    wn = df.iloc[:, 0].values.astype(float)
    rf = df.iloc[:, 1].values.astype(float)
    m = (wn >= 1000) & (rf <= 60)
    span = wn[m][-1] - wn[m][0]
    n_theory = span / dv
    print(f'附件{i}: 透明区跨 {span:.0f} cm⁻¹, 周期{dv} → 理论峰数≈{n_theory:.0f}, '
          f'实际检出 {q2[str(i)]["n_peaks"]}')

# ============ 3. 双角偏差的物理自洽 ============
print('\n===== 3. 双角互证方向性检查 =====')
# cos(15°折射角) < cos(10°折射角) → 15°的Δν̃应更小（条纹更密）→ 同d
d1 = q2['1']['d_per_pair_um']; d2 = q2['2']['d_per_pair_um']
dv1 = q2['1']['dnu_median']; dv2 = q2['2']['dnu_median']
print(f'SiC: Δν̃(10°)={dv1}, Δν̃(15°)={dv2}')
if dv2 < dv1:
    print('  ✓ 方向正确：角度增大条纹变密')
else:
    print('  ✗ 方向异常！15°周期反而更大')
    issues.append('SiC双角周期方向与物理预期不符')
# 定量: d2/d1 应 = (cosθt10·n10)/(cosθt15·n15) ≈ cos比
ratio_pred = dv1/dv2
print(f'  周期比预测≈cos修正后 {ratio_pred:.3f}; 厚度比 {d2/d1:.3f}')

# ============ 4. 回放验证的逻辑漏洞 ============
print('\n===== 4. 回放验证自查 =====')
rep = json.load(open(R + 'q2_replay.json'))
for k, v in rep.items():
    print(f"{k}: true={v['d_true']} est={v['d_est']} err={v['err_pct']}%")
print('⚠️ 注意：回放用的生成模型与反演算法同源（双光束+同一色散表），')
print('   只能验证"算法实现无bug"，不能验证"物理模型是否正确"。这是回放验证的边界。')

# ============ 5. 论文内容完整性 ============
print('\n===== 5. 论文完整性检查 =====')
sys.path.insert(0, '/home/ubuntu/.hermes/hermes-agent/venv/lib/python3.11/site-packages')
import pymupdf
doc = pymupdf.open('/mnt/data20g/math-modeling/B2025/paper/main.pdf')
full = '\n'.join(doc[p].get_text() for p in range(doc.page_count))

checks = [
    ('问题一的模型公式 d=1/(2ncosθtΔν̃)', '2 n cos' in full.replace(' ','') or '\\frac{1}{2' in full),
    ('Airy 公式出现', 'Airy' in full),
    ('多光束必要条件 |r01r12|', 'r_{01}r_{12}' in full or 'r01r12' in full.lower()),
    ('Restrahlen 处理说明', 'Restrahlen' in full),
    ('色散修正说明', '色散' in full),
    ('双角互证结论', '双角' in full),
    ('合成回放验证', '回放' in full or '合成' in full),
    ('Si 最终值 3.37', '3.37' in full),
    ('SiC 最终值 7.83', '7.83' in full),
]
for name, ok in checks:
    print(('✓' if ok else '✗'), name)

print('\n===== 发现的问题清单 =====')
if issues:
    for x in issues: print('✗', x)
else:
    print('（暂无硬伤）')
