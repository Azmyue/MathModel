---
title: Error Book
created: 2026-08-18
updated: 2026-08-18
type: error
tags: [error]
sources: [evolution/round-01, evolution/round-02, evolution/round-03]
confidence: high
---

# Error Book

只收会再犯的坑。每条至少链一个案例。

## E1 成分当欧氏

对氧化物百分数直接距离/聚类。破坏单纯形几何。  
见 [[2022-cumcm-c-glass]]、[[compositional-data]]。  
**改：** CLR/ILR。

## E2 小样本上深度学习

风化前预测、n 很小还上网络。  
见 [[2022-cumcm-c-glass]]、[[prediction]]。  
**改：** 分布匹配或机制反演。

## E3 B 题无 baseline

只交一个最优值。  
见 [[2018-cumcm-b-rgv]]、[[2024-cumcm-b-production]]、[[optimization]]。  
**改：** 规则策略对照表 + 仿真次数。

## E4 几何没算清就优化

烟幕秒数、调头长度在错误目标上搜。  
见 [[2025-smoke-uav]]、[[2024-cumcm-a-bench-dragon]]、[[geometry-kinematics]]。  
**改：** 先写可计算的几何判定。

## E5 先开优化器后估关系

蔬菜周补货、政策配额在没估计响应面时优化。  
见 [[2023-cumcm-c-vegetable]]、[[prediction]]。  
**改：** 先回归/机理，再优化。

## E6 曲线拟合冒充机理

楼梯磨损、回焊炉用多项式交差。  
见 [[2025-mcm-stair-wear]]、[[2020-cumcm-a-reflow]]、[[ode-pde]]。  
**改：** Archard / 传热方程。

## E7 摘要没有带单位的数

「取得较好结果」。初评直接死。  
**改：** 每问一个数+单位；美赛加缩写和覆盖率。见 [[2025-mcm-c-olympics]]、[[abstract-numbers]]。

## E8 假设后文不用

「数据真实可靠」。  
**改：** 每条标将在哪一节用，并给一个带单位的数值例子。见 skill `de-ai-assumptions.md`。

## E9 Memo 堆公式

给市长写 KKT。  
见 [[2024-icm-great-lakes]]、[[policy-modeling]]。  
**改：** 选项、代价、谁执行。

## E10 只报算法名不报特征

信贷 Voting、C 题模型动物园。  
见 [[2020-cumcm-c-credit]]。  
**改：** 特征表 + 迁移说明。见 [[feature-transfer]]。

## E11 目标函数还是糊的

判定没写成可计算的几何/机理就开求解器。  
见 [[geometry-then-optimize]]、[[2025-smoke-uav]]。  
**改：** 先写碰撞/遮蔽/效率的不等式。

## E12 模型没有名字

美赛 Task 用「our model」交差。  
见 [[2025-mcm-c-olympics]]。  
**改：** 起名+缩写写进 Summary。

## E13 摘要先编精确最优

还没算出、或只读了路径，就写「最优调头 8.xx m」「准确率 97.x%」。  
见 [[2024-cumcm-a-bench-dragon]]、[[2022-cumcm-c-glass]]、[[icm-e-transferable-ecology]]、[[abstract-numbers]]。  
**改：** 先列应交量+单位；算出后再填数。路径级标 medium/low，不升 high。

## E14 灵敏度没有判定句

只写「对螺距/损耗率做了 ±10%」。评委看不到结论变没变。  
见 [[2024-cumcm-b-production]]、[[2025-icm-baltimore-transit]]、[[sensitivity]]。  
**改：** 幅度 + 哪条决策线 + 变/不变。

## E15 只写主模型 A，不写备选 B 和为什么选 A

评委会问"为什么不用另一个更常见的方法"，答不上就扣分。  
见 2024 C 闭环验证（情景优化 vs 鲁棒优化）、[[model-selection-matrix]]。  
**改：** 必须写出 A/B 切换条件。例如：启发式+仿真适合实时调度（RGV），0-1 规划适合离线验证；传热方程适合指导工艺调整（回焊炉），多项式拟合只描述曲线形状。

## E16 「为什么选 A」只说「A 更准」「A 收敛快」，不指回题面要求

评委看不出你理解了题目。  
见 2024 C 闭环验证、[[2021-cumcm-olefin]]（化工过程需要可解释）、[[2024-cumcm-b-production]]（题面要求对比方案）。  
**改：** 正确写法「题面要求 XXX（引用题面原话），A 能做到因为 YYY，B 做不到因为 ZZZ」。例如：题面要求"对催化剂组合给出建议" → 必须可解释（烯烃）；题面要求"对比不同决策组合的期望收益" → 必须有对照表（生产）；国赛 C 类评委盯特征先于模型名。
