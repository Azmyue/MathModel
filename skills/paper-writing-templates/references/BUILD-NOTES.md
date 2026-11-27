# paper-writing-templates · 建立记录

## 目标
用户要求：每年每题挑一篇优秀论文，总结「怎么编写论文」，写成 skill。

## 做了什么
1. 扫描 `raw/papers/cumcm` + `mcm-icm` 可提取正文的 PDF
2. 国赛 14 题、美赛 14 题各保留 1 篇，写入 `references/per-problem-writing-patterns.md`
3. 增加 3 个 templates：国赛章节骨架 / 美赛 Summary / 摘要数字清单
4. 主技能 `math-modeling-contest` 增加指向 `paper-writing-templates` 的入口

## 限制
- 大量国赛/美赛 PDF 为扫描或带广告页，pypdf 无正文 → 标为未覆盖，未编造
- 本 skill 管「写法/结构/摘要模板」；模型选型/硬规则仍归 `math-modeling-contest`

## 下一步
- OCR 补 2020、2025 国赛 A/C/D/E 与部分美赛扫描 Outstanding
- 从每篇再抽「图表类型清单」与「假设原文样例」进 templates
