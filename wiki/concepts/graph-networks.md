---
title: 网络与流
created: 2026-08-18
updated: 2026-08-18
type: concept
tags: [network, problem-d]
sources: [evolution/round-01, evolution/round-03]
confidence: high
---

# 网络与流

先画拓扑：节点含义、边含义、容量、成本、失效。容量写在边上。

情景（旱季、高峰、断边）往往比再堆一个算法重要。交付给决策者用 Memo，见 [[policy-modeling]]，里面不许堆公式。

## 本题怎么用

- [[2024-icm-great-lakes]]：湖/断面为点，河道为边，摘要交断面流量 (m³/s) 或水位 (m)；抽边看备用指标。
- [[2025-icm-baltimore-transit]]：站点–线路，高峰按发车数计容量；摘要交可达时间 (min) 和分群体差距。
- 两边的 Memo 都要有 18 个月验收用的那个数。见 [[abstract-numbers]]。

相关：[[sensitivity]]、[[error-book]]。
