---
title: 成分数据
created: 2026-08-18
updated: 2026-08-18
type: concept
tags: [cluster, inference]
sources: [evolution/round-01, evolution/round-03]
confidence: high
---

# 成分数据

配比、氧化物百分数活在单纯形上。直接欧氏距离/普通 PCA 会得到几何上错误的类。

默认：CLR 或 ILR 后再做聚类、判别、距离。卡方假定不满足就换 Fisher。

小样本「预测风化前」用分布匹配，不要硬上监督学习。灵敏度：给成分加噪声，看标签跳不跳。

## 本题怎么用

- [[2022-cumcm-c-glass]]：问题一成分先 CLR 再比均值；问题二 R 型选成分、Q 型分样本；风化前用总体分布匹配。假设必须写成「$\sum x_i=100\%$ 后做 CLR」。
- 信贷/烯烃不是成分数据，不要套 CLR。见 [[feature-transfer]]、[[prediction]]。

主案例：[[2022-cumcm-c-glass]]。相关：[[prediction]]、[[evaluation]]、[[sensitivity]]。
