# Wiki Schema

## Domain

国赛（CUMCM）与美赛（MCM/ICM）数学建模：问题本质、模型族、假设写法、求解与检验、篇章/公式规范、获奖论文路径、失败记录。

不收录：会议 ML 论文实验设置、竞赛报名事务、与建模无关的学校通知。

## Conventions

- File names: lowercase, hyphens, no spaces
- Every wiki page starts with YAML frontmatter (below)
- Use `[[wikilinks]]`；每页至少 2 条出链
- 更新页必须 bump `updated`
- 新页必须写入 `index.md` 对应节
- 每个动作追加 `log.md`
- 案例页必须有「关键数+单位」，否则视为未完成
- 路径级（未读全文）标 `confidence: medium` 或 `low`
- Provenance：3 个以上来源的综合页，段末加 `^[raw/papers/...]`

## Frontmatter

```yaml
---
title: Page Title
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: entity | concept | comparison | query | summary | case | error
tags: [from taxonomy]
sources: [raw/papers/..., evolution/round-01]
confidence: high | medium | low
---
```

## Tag Taxonomy

- Problem class: geometry, conservation, combinatorial, continuous-opt, evaluation, forecast, cluster, network, game, simulation, inference, policy
- Contest: cumcm, mcm, icm
- Letter: problem-a, problem-b, problem-c, problem-d, problem-e, problem-f
- Artifact: assumption, formula, sensitivity, summary, memo, baseline
- Meta: error, evolution, contested

新标签先加本表再使用。

## Page Thresholds

- 概念页：一种问题本质或一种稳定方法
- 案例页：一道具体赛题（年+赛事+题号）
- Error Book：只收会再犯的坑，每条指向 ≥1 个案例
- 不要为一次口误建页
- 超 200 行拆页

## 案例页结构（强制）

1. 题面对象（一句话）
2. 本质类（主+辅）
3. 模型链（箭头）
4. 关键数（带单位）
5. 灵敏度怎么做
6. 可复用规则（链到 [[hard rule 对应概念]]）
7. 不要学什么

## Update Policy

新信息与旧冲突：保留两者+日期+来源；frontmatter 标 `contested: true`。不要静默覆盖。

## Division of labor

- 本 wiki 是知识正主
- 稳定规则同步到 `~/.hermes/skills/research/math-modeling-contest/references/hard-rules.md`
- 计算底座仍用 `mathematical-modeling` skill
