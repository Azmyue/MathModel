---
title: 先几何后优化
created: 2026-08-18
updated: 2026-08-18
type: comparison
tags: [geometry, continuous-opt, comparison]
sources: [evolution/round-02, evolution/round-03]
confidence: high
---

# 先几何后优化

三道 A/B 题走同一条路。优化器只吃已经可计算的判定。

| 题 | 先钉死的对象 | 判定 | 之后才优化 |
|---|---|---|---|
| [[2024-cumcm-a-bench-dragon]] | 等距螺线+把手 | 矩形板凳是否相交 | 调头最短长度 |
| [[2025-smoke-uav]] | 视线 vs 烟幕球 | 目标是否被挡住 | 投放点/多机分配 |
| [[2023-cumcm-a-heliostat]] | 光线+镜面 | 遮挡/截断效率 | 塔高与场布局 |

## 本题怎么用

三题的摘要都先交几何算得清的数（时刻、效率、秒数），再交优化结果。见 [[abstract-numbers]]。假设必须能代入碰撞盒/半径/反射率。见各案例「假设例子」。

反例：判定还是糊的就开 GA/CMA-ES，摘要里的秒数和米数没有物理含义。见 [[error-book]] E4、E11、[[optimization]]、[[geometry-kinematics]]。
