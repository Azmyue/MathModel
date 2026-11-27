---
title: 2024 ICM 五大湖
created: 2026-08-18
updated: 2026-08-18
type: case
tags: [icm, problem-d, network, memo]
sources: [evolution/round-01, evolution/round-03, raw/papers/statements/2024_ICM_Problem_D.pdf]
confidence: medium
---

# 2024 ICM 五大湖

**对象：** 五大湖水量管理，平衡多利益方（航运、发电、环境、防洪）。  
**本质：** 主 [[graph-networks]]（网络流优化），辅 [[policy-modeling]]（利益方平衡）。  
**confidence：** medium（已读 2024 ICM D 题面 *Great Lakes Water Problem*；未读获奖全文）。

**奖级：** 暂无 Outstanding 论文 PDF（2024 年刚结束）。

**主模型 A：** 网络流模型（节点 = 湖/控制断面，边 = 河道/运河，边上标容量）+ 多目标优化（最小成本流，平衡航运/发电/环境/防洪）+ 情景分析（旱季入流降低 20%）+ 鲁棒性测试（移除 Welland Canal 或 Chicago Diversion）+ 一页 Memo（只写结论和关键数字，不写公式）。  
**备选模型 B：** 动态规划（时间步长 1 天，状态 = 各湖水位，决策 = 各断面放水量）。  
**为什么选 A：** 题面要求"给管理委员会一页 Memo"，说明输出格式是政策建议（简洁、可操作），不是技术报告。网络流模型可以直观展示拓扑（五大湖串联 + Welland Canal / Chicago Diversion 分流）和容量约束（Soo Locks 最大流量、Moses-Saunders Dam 最大发电流量），且多目标优化可以显式写出各利益方的权重（航运 30%、发电 25%、环境 20%、防洪 25%），Memo 可以直接写"在旱季时优先保障航运（权重 30%），建议增加 Soo Locks 放水 15%"。B（动态规划）虽然能给出逐日最优决策，但输出是 365 × 5 的水位表格，管理委员会读不懂，且难以解释"为什么某天放水 X m³/s"。美赛 D 类题评委盯 Memo 是否简洁、图是否清晰、公式是否藏在附录。^[problem-letter-strategies: ICM D 运筹/网络，Memo 不许堆公式; graph-networks: 拓扑清晰，容量写边上]

**题面给定：** 五大湖是世界最大淡水湖群；主要人工控制点两处：Soo Locks / Compensating Works（Sault Ste. Marie）与 Moses-Saunders Dam（Cornwall）；水位偏高淹没沿岸、偏低碍航；正常年变幅约 2–3 英尺即可显著影响部分利益方。^[raw/papers/statements/2024_ICM_Problem_D.pdf]

**模型链：** 五大湖–河流拓扑建模（节点 = 湖/控制断面，边 = 河道/运河，边上标容量和流量）→ 水量平衡方程（节点流入 = 流出 + 蓄水变化）→ 网络流优化（最小成本流或多目标规划，平衡航运/水力发电/环境/防洪）→ 旱季情景（入流降低 20%）→ 鲁棒性测试（移除 Welland Canal 或 Chicago Diversion）→ 一页 Memo（给管理委员会，只写结论和关键数字，不写公式）。

**关键公式从题面推导：**

1. **水量平衡方程（每个湖节点）：**
   $$
   \frac{dV_i}{dt} = Q_{\text{in},i} - Q_{\text{out},i} + P_i - E_i
   $$
   其中 $V_i$ 是湖 $i$ 的蓄水量（m³），$Q_{\text{in},i}$ 是上游流入（m³/s），$Q_{\text{out},i}$ 是下游流出（m³/s），$P_i$ 是降水（m³/s），$E_i$ 是蒸发（m³/s）。

2. **网络流约束（边容量）：**
   $$
   0 \le Q_{ij} \le C_{ij}
   $$
   其中 $Q_{ij}$ 是边 $(i,j)$ 的流量，$C_{ij}$ 是容量（例如 Soo Locks 最大通过流量 75,000 cfs = 2,124 m³/s，Moses-Saunders Dam 最大发电流量约 2,500 m³/s）。

3. **多目标优化（利益方平衡）：**
   $$
   \min \sum_{k} w_k \cdot \text{penalty}_k(\mathbf{Q})
   $$
   其中 $k$ 是利益方（航运、水力发电、环境、防洪、沿岸居民），$w_k$ 是权重，$\text{penalty}_k$ 是惩罚函数（例如航运：水位低于最低通航水位的累计天数；发电：流量偏离最优流量的平方）。

4. **旱季情景（入流降低）：**
   $$
   Q_{\text{in},i}^{\text{drought}} = 0.8 \cdot Q_{\text{in},i}^{\text{baseline}}
   $$
   测试在入流降低 20% 时，各湖水位是否跌破最低通航水位（例如 Superior 174.8 m，Michigan-Huron 175.6 m）。

5. **鲁棒性测试（移除边）：** 移除 Welland Canal（绕过 Niagara Falls 的运河，连接 Erie 和 Ontario）或 Chicago Diversion（从 Michigan 引水到密西西比河系统），检查备用路径是否满足最小流量需求：
   $$
   Q_{\text{alternative}} \ge Q_{\text{min}}
   $$

6. **Memo 格式（一页，给管理委员会）：** 只写结论、关键数字、推荐调节规则，不写公式、不写模型细节。例如："旱季（入流降低 20%）时，Superior 水位将下降 0.8 m，建议在 Soo Locks 增加 15% 放水以维持下游 Michigan-Huron 最低通航水位。"

## 假设例子

- **H1** 节点是湖/控制断面，边是河道或人工通道，容量写在边上。数值例子：某边最大流量 $Q_{\max}$（m³/s）。去哪用：流方程。
- **H2** 旱季入流按历史分位缩放，不另建天气 GCM。去哪用：情景。
- **H3** Memo 读者是管理委员会，不读 KKT。去哪用：Memo 页。

## 摘要数字清单

- 关键断面基线流量 (m³/s) 或水位 (m)
- 旱季情景相对基线的变化 (m³/s 或 m，及 %)
- 抽掉一条通道后的备用指标（同一单位）
- Memo：18 个月验收用哪个断面的哪个数

见 [[abstract-numbers]]。不编造某队的最优放水量。

## 灵敏度写法

- 抽边、缩容量：备用路径是否仍满足最小流量（结论变/不变）。
- 入流再降 20%：推荐调节规则是否换档。
- 见 [[sensitivity]]、[[graph-networks]]。

**可复用：** 图画清、容量写在边上；Memo 不许堆公式。  
**不要学：** 只有一张漂亮地图没有流方程；给委员会写拉格朗日乘子。见 [[error-book]] E9。
