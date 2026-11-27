---
title: 特征迁移
created: 2026-08-18
updated: 2026-08-18
type: concept
tags: [forecast, evaluation]
sources: [evolution/round-02, evolution/round-03]
confidence: high
---

# 特征迁移

有标签域上训出的不是「一个准确率」，是一套可搬走的特征或规则。

## 本题怎么用

- [[2020-cumcm-c-credit]]：约 23 个发票特征在有违约标签的企业上训完，打到无标签企业。正文写留下哪些、缺什么时怎么降级。
- [[2022-cumcm-c-glass]]：问题二的分类器直接鉴别表单 3 未知样本，不再另训一套黑盒。
- [[2021-cumcm-olefin]]：机理特征比算法名先搬走；换一套工况先检查特征是否还定义得清。

只报 Voting / XGBoost 名字见 [[error-book]] E10。相关：[[evaluation]]、[[prediction]]。
