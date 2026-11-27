---
title: 灵敏度
created: 2026-08-18
updated: 2026-08-18
type: concept
tags: [sensitivity, artifact]
sources: [evolution/round-01, evolution/round-02, evolution/round-03]
confidence: high
---

# 灵敏度

嵌在每问末尾，不是单独一章敷衍。必须同时报变化幅度和「结论变没变」。

## 默认做法

- 连续参数：±10%、±20%
- 分类/聚类：给特征加噪，报标签跳变率。见 [[2022-cumcm-c-glass]]、[[2020-cumcm-c-credit]]
- 网络：抽边、缩容量。见 [[graph-networks]]
- 美赛再加：换一个城市/流域还能不能跑。见 [[policy-modeling]]

「较为稳健」四个字不算完成。对照 [[error-book]] E7、E14：把数和判定句留下。

## 本题怎么用

- [[2024-cumcm-a-bench-dragon]]：螺距±20% 后碰撞时刻是否跨过观察时刻。
- [[2024-cumcm-b-production]]：残次率±20% 后 $(n,c)$ 是否换档。
- [[2022-cumcm-c-glass]]：成分加噪后亚类/未知样本是否改判。
- [[2025-icm-baltimore-transit]]：发车间隔±20% 后群体差距是否越过不可接受线。

相关：[[abstract-numbers]]、[[baseline]]。
