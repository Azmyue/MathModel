---
title: 2022 国赛 C 玻璃
created: 2026-08-18
updated: 2026-08-18
type: case
tags: [cumcm, problem-c, cluster, inference]
sources: [evolution/round-01, raw/papers/2022-cumcm-c-glass-repro-readme.md, evolution/round-03]
confidence: high
---

# 2022 CUMCM C 玻璃

**对象：** 古代玻璃化学成分，风化与亚类。  
**本质：** 主 [[compositional-data]]，辅 [[prediction]]。  
**confidence：** high（读过复现 README 全文，不是某队 PDF；关键数仍写「应交什么」，不编造该 README 没给的最优正确率）。

**模型链：** 风化–类型–纹饰–颜色用卡方，不满足则 Yates/Fisher → 成分 CLR 后做方差/均值比较 → 风化前小样本用总体分布匹配 → 高钾/铅钡用树模型报特征重要性 → R 型聚类选成分再 Q 型分样本，树/SVM 写出亚类规则 → 未知样本套用问题二模型 → 成分关联用 Pearson/Spearman，非线性补灰色关联。^[raw/papers/2022-cumcm-c-glass-repro-readme.md]

## 假设例子

- **H1** 氧化物百分数活在单纯形上，分析和距离前做 CLR。数值例子：某件样品 $\sum x_i=100\%$，CLR 后不再当欧氏。去哪用：问题一②、问题二聚类。
- **H2** 风化前预测：未风化与风化样本服从同一亚类分布，仅位置平移。去哪用：问题一③分布匹配。
- **H3** 问题三未知样本与问题二同类总体同分布。去哪用：[[feature-transfer]]。

## 摘要数字清单

README 给出方法链，没有给出可引用的单一最优正确率。清单写应交量：

- 问1：风化与类型/纹饰/颜色的检验 p 值；风化前后各氧化物均值差（CLR 空间）；风化前预测成分（%）
- 问2：亚类个数；每类代表成分；规则覆盖样本数
- 问3：未知样本判别类型 + 加噪后标签跳变率（%）
- 问4：显著相关特征对数；两类符号相反的特征对

见 [[abstract-numbers]]。不要编一个「准确率 97.x%」。

## 灵敏度写法

- 对相关化学成分加高斯噪声，报亚类/判别标签跳变率。见 [[sensitivity]]。
- ±10% 连续扰动不是本题默认；跳变率才是。
- 问题三：噪声加大后未知样本是否改判。

**可复用：** 成分禁止欧氏；小样本禁止深度学习；有标签规则必须能搬走。  
**不要学：** 直接 K-means 氧化物百分数；风化前硬训网络。见 [[error-book]] E1、E2、E10。
