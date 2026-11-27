---
title: 优化（连续 / 组合）
created: 2026-08-18
updated: 2026-08-18
type: concept
tags: [combinatorial, continuous-opt, baseline]
sources: [evolution/round-01, evolution/round-03]
confidence: high
---

# 优化

先写决策变量、目标、约束、可行解定义，再选求解器。B 类竞赛题没有 [[baseline]] 对照，评委无法判断你是不是自说自话。

## 默认路径

1. 规则策略或解析极限当候选 A（见矩阵）
2. 精确方法（IP/NLP）在规模允许时
3. 启发式（GA/CMA-ES/SCE-UA）只处理非凸、不可导、多峰
4. 摘要分层报数：规则 → 改进 → 最终。见 [[abstract-numbers]]

## 本题怎么用

- [[2018-cumcm-b-rgv]] / [[2024-cumcm-b-production]]：先规则或全检/不检，再精确或启发式。
- [[2024-cumcm-a-bench-dragon]] / [[2025-smoke-uav]] / [[2023-cumcm-a-heliostat]]：几何判定可计算之后才优化。见 [[geometry-then-optimize]]。
- [[2023-cumcm-c-vegetable]]：价格–销量关系没估就周计划优化 → 错。见 [[prediction]]。

## 检验

约束违反量、多次随机初值、±10/20% 灵敏度。见 [[sensitivity]]。
