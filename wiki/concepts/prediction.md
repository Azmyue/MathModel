---
title: 预测与回归
created: 2026-08-18
updated: 2026-08-18
type: concept
tags: [forecast, inference]
sources: [evolution/round-01, evolution/round-03]
confidence: high
---

# 预测与回归

先把「谁决定谁」估出来，再谈补货、配额、政策。点估计不够，尽量给区间。

## 默认路径

- 基线：均值 / 线性 / 指数平滑
- 零膨胀、截断：Tobit / ZIP，见 [[2025-mcm-c-olympics]]
- 小样本回溯：分布匹配，不要硬训，见 [[2022-cumcm-c-glass]]、[[compositional-data]]
- n<50 禁止深度学习

## 本题怎么用

- [[2023-cumcm-c-vegetable]]：先估销量–加成，再周补货；摘要交 MAE 和相对固定加成的利润增量。
- [[2020-cumcm-c-credit]]：特征体系迁到无标签，报 AUC/F1 不是准确率。
- [[2021-cumcm-olefin]]：机理特征 + 可解释回归，摘要交收率改进（百分点）。
- [[2025-mcm-c-olympics]]：HARMONIE + 区间覆盖率 + Sobol；不要只报金牌点数。
- [[2025-mcm-stair-wear]]：磨损反演是机理预测，不是曲线拟合。

评委要：特征来源、残差、区间覆盖率、弹性。见 [[feature-transfer]]、[[sensitivity]]、[[abstract-numbers]]。
