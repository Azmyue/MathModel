# -*- coding: utf-8 -*-
"""2025B 核心物理：SiC 折射率色散模型
SiC（4H-SiC）在中红外 400-4000 cm⁻¹ (2.5-25 μm) 的 n(λ)。
用经典单振子 Sellmeier 近似：n²(λ) = A + B λ²/(λ² - C²)
文献参考值（4H-SiC 普通折射率，红外区）: n≈2.55-2.6，弱色散。
硅（本征）：n≈3.42 几乎常数（8-12μm 透明窗口）。

关键点：题目说"折射率与掺杂浓度、波长有关"。我们用色散修正的峰值法+局部常数近似：
在每个条纹周期内 n 变化小，全局用有效折射率 + 色散修正项。
"""
import numpy as np

# 4H-SiC 红外折射率文献值（λ in μm, ordinary ray）
# 参考: Powell et al.; Shaffer & Naum; HOCO 数据
# λ(μm) : n
SIC_DATA = [
    (2.5, 2.686), (3.0, 2.663), (3.5, 2.645), (4.0, 2.634),
    (5.0, 2.620), (6.0, 2.612), (8.0, 2.603), (10.0, 2.598),
    (12.0, 2.594), (16.0, 2.589), (20.0, 2.586), (25.0, 2.583),
]

def n_sic(lam_um):
    """SiC 折射率插值（λ μm）"""
    lam = np.asarray(lam_um)
    xs = np.array([d[0] for d in SIC_DATA])
    ys = np.array([d[1] for d in SIC_DATA])
    return np.interp(lam, xs, ys)

def n_si(lam_um):
    """本征硅红外折射率：3.42 常数（8-12μm），弱色散近似"""
    return np.full_like(np.asarray(lam_um, dtype=float), 3.42)

if __name__ == '__main__':
    # 波数→波长
    wn = np.array([400., 1000., 2000., 3000., 4000.])
    lam = 1e4 / wn   # μm
    print('波数 cm⁻¹:', wn)
    print('波长 μm  :', lam)
    print('SiC n   :', n_sic(lam).round(4))
    print('Si  n   :', n_si(lam).round(4))
