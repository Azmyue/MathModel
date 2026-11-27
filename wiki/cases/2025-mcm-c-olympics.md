---
title: 2025 MCM C 奥运奖牌
created: 2026-08-18
updated: 2026-08-18
type: case
tags: [mcm, problem-c, forecast, inference]
sources: [evolution/round-01, evolution/round-03, raw/papers/statements/2025_MCM_Problem_C.pdf]
confidence: medium
---

# 2025 MCM C 奥运奖牌（HARMONIE）

**对象：** 国家奥运奖牌计数（大量零，零膨胀数据）。  
**本质：** 主 [[prediction]]，辅 [[evaluation]]（可解释性）。  
**confidence：** medium（已读 2025 MCM C 题面；93.2% / 0.42 仍是路径级，不升 high）。

**奖级：** 暂无 Outstanding 论文 PDF（2025 年刚结束）。

**主模型 A：** Tobit 模型（处理零膨胀）+ 可解释特征（GDP、人口、东道主、历史奖牌）+ Sobol 敏感度分析（全局敏感度指数）+ 区间预测（95% 置信区间）。命名为 HARMONIE（可解释奖牌预测模型）。  
**备选模型 B：** XGBoost / LightGBM（黑盒集成学习）。  
**为什么选 A：** 题面要求"可解释的预测"和"不确定性量化"（区间预测）。Tobit 模型专门处理零膨胀数据（>60 国未获牌），能给出"GDP 提升 10% → 奖牌期望增加 X 枚"的可解释系数；Sobol 敏感度分析给出"GDP 解释了 42% 的方差"（全局敏感度指数），满足"可解释"要求。B（XGBoost）虽然预测准确但无法解释"为什么某国获 X 枚"，且难以给出校准的置信区间。美赛 C 类题评委盯不确定性量化和可解释性，不是刷 RMSE。^[problem-letter-strategies: MCM C 数据驱动，要不确定性 + 可解释; hard-rules 17: 美赛预测必须有误差或覆盖率]

**题面给定（巴黎 2024 表 1）：** 美国 40 金 / 总 126；中国 40 金 / 总 91；日本 20/45；澳大利亚 18/53；法国 16/64；荷兰 15/34；英国 14/65。>60 国仍未获牌。只用组委会给的数据集。^[raw/papers/statements/2025_MCM_Problem_C.pdf]

**模型链：** 数据清洗（历届奥运奖牌数 + GDP/人口/东道主标识）→ Tobit 模型（左截断 0，处理零膨胀）→ 可解释特征工程（GDP per capita、历史奖牌均值、东道主 dummy）→ 区间预测（95% 置信区间）→ Sobol 全局敏感度分析（分解方差贡献）→ 命名模型 HARMONIE（Hierarchical Adaptive Regression Model for Olympic National medal Interpretation and Estimation）。

**关键公式从题面推导：**

1. **Tobit 模型（处理零膨胀）：** 潜在奖牌数 $y_i^*$（可以是负数），观测到的奖牌数：
   $$
   y_i = \max(0, y_i^*) = \max(0, \mathbf{x}_i^T \boldsymbol{\beta} + \varepsilon_i)
   $$
   其中 $\mathbf{x}_i$ 是特征向量（GDP per capita、人口对数、东道主、历史奖牌均值），$\boldsymbol{\beta}$ 是回归系数，$\varepsilon_i \sim N(0, \sigma^2)$。

2. **可解释特征：**
   - GDP per capita（美元/人）：$x_1 = \text{GDP} / \text{人口}$
   - 人口对数：$x_2 = \ln(\text{人口})$（处理量级差异）
   - 东道主 dummy：$x_3 = \mathbb{1}(\text{主办国})$（主场优势）
   - 历史奖牌均值：$x_4 = \frac{1}{T} \sum_{t=1}^T \text{奖牌数}_t$（过去 $T$ 届均值）

3. **区间预测（95% 置信区间）：**
   $$
   \hat{y}_i \pm 1.96 \cdot \hat{\sigma} \sqrt{1 + \mathbf{x}_i^T (\mathbf{X}^T \mathbf{X})^{-1} \mathbf{x}_i}
   $$
   覆盖率（评价指标）：实际奖牌数落在预测区间内的比例，路径级记为 93.2%。

4. **Sobol 全局敏感度分析：** 分解总方差为各特征的贡献：
   $$
   \text{Var}(y) = \sum_{i} S_i + \sum_{i < j} S_{ij} + \cdots
   $$
   其中 $S_i = \text{Var}(\mathbb{E}[y | x_i]) / \text{Var}(y)$ 是特征 $x_i$ 的一阶敏感度指数（主效应），$S_{ij}$ 是交互效应。路径级记 GDP 的 $S_{\text{GDP}} = 0.42$（解释 42% 方差）。

5. **模型命名：** HARMONIE（Hierarchical Adaptive Regression Model for Olympic National medal Interpretation and Estimation），在 Summary Sheet 中写缩写，正文第一次出现时给全称。

## 假设例子

- **H1** 奖牌数在 0 处堆积，用 Tobit/ZIP，不用普通最小二乘。去哪用：计数模型。
- **H2** GDP、人口、东道主等进入可解释层。数值例子：GDP 的 Sobol 弹性路径级记为 0.42。去哪用：解释节。
- **H3** 每个模型必须起名+缩写，Summary 出现。去哪用：Summary Sheet。

## 摘要数字清单

- 模型名/缩写：HARMONIE
- 区间覆盖率 93.2%（路径级，待核对）
- GDP Sobol 弹性 0.42（路径级，待核对）
- 点预测金牌数（枚）只能当附表，不能当 Summary 唯一的数

见 [[abstract-numbers]]。美赛还要误差或覆盖率，见硬规则 17。

## 灵敏度写法

- 剔除 GDP：覆盖率降到约 81%（路径级）——推荐模型是否仍优于线性基线（结论变/不变）。
- 换一届留一法：覆盖率是否掉到 90% 以下。
- 见 [[sensitivity]]。

**可复用：** 美赛 C 要不确定性 + 可解释，不是再堆 XGBoost；模型要起名。  
**不要学：** 只报点预测金牌数；Summary 写 our model。见 [[error-book]] E7、E12。
