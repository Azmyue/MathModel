---
title: 守恒与连续介质
created: 2026-08-18
updated: 2026-08-18
type: concept
tags: [conservation, problem-a]
sources: [evolution/round-01, evolution/round-03]
confidence: high
---

# 守恒与 ODE/PDE

先写守恒律，再写本构，最后离散。多项式拟合不能冒充传热或磨损。

## 本题怎么用

- [[2020-cumcm-a-reflow]]：分区对流/辐射 → 板温 ODE；摘要交峰值 (°C)、斜率 (°C/s)、液相时间 (s)。
- [[2025-mcm-stair-wear]]：Archard 定律反推人流，不是拟合踏步曲线；摘要交人次/年和阈值年数。
- [[icm-e-transferable-ecology]]：过程方程 + 文献参数；换流域只改列出的输入。仍 low，不编 ton/年。

步长减半、守恒量漂移是必做检验。相关：[[sensitivity]]、[[policy-modeling]]、[[abstract-numbers]]。
