# Wiki Log

> Chronological record. Append-only.
> Format: `## [YYYY-MM-DD] action | subject`

## [2026-08-18] create | Wiki initialized

- Domain: CUMCM / MCM / ICM mathematical modeling
- Structure: SCHEMA, index, log, raw/, concepts/, cases/, errors/
- Seeded from math-modeling-contest evolution round-01 (15-problem path synthesis)
- Pages created: 8 concepts + 15 cases + error-book
- Hard rules synced to skill references/hard-rules.md (19 rules)
- Original full-text PDFs not yet in raw/papers/ — cases marked confidence: medium

## [2026-08-18] create | skill math-modeling-contest v1.0.0

- Path: ~/.hermes/skills/research/math-modeling-contest/
- SKILL.md + 9 references + 3 templates + evolution/round-01.md

## [2026-08-18] ingest | 3 raw sources + lint

- raw/papers/2022-cumcm-c-glass-repro-readme.md（玻璃复现 README，印证 CLR/Fisher/分布匹配/R-Q 聚类）
- raw/papers/lupynow-model-selection-matrix.md（社区 12 类矩阵，只参考；冲突裁决写回 skill 矩阵）
- raw/papers/empyrean-cumcm-latex-readme.md（国赛模板含 2025 AI 使用报告）
- lint：25 页，断链 0，孤儿 0，出链<2 为 0，index 齐
- [[2022-cumcm-c-glass]] confidence medium→high；补 [[baseline]]

## [2026-08-18] lint | 0 issues found

- pages=25 broken=0 orphans=0 missing_index=0

## [2026-08-18] update | evolution round-02

- skill 1.0.0 → 1.1.0；hard-rules 19 → 23
- new wiki: sensitivity, feature-transfer, geometry-then-optimize, icm-f-quantified-policy
- Error Book E11/E12；paper-paths + dissection-table + scripts/lint_wiki.py
- pages 25 → 29

## [2026-08-18] lint | round-02

- 见 scripts/lint_wiki.py 当场输出

## [2026-08-18] ingest | round-03 盘点 raw/papers

- 根目录 3 个 md 已有 frontmatter，正文未改
- 采集进程落入 `raw/papers/statements/`：完整 PDF 35 份（跳过同体积 `.tmp`），全部用 pypdf 抽文本，旁路写 `*.pdf.meta.md`（sha256 / pages / extract_chars）
- 获奖论文目录 `cumcm/`、`mcm-icm/` 仍空
- 题面回写：2024 国赛 A/B、2025 国赛 A 烟幕、2025 MCM A/C、2024–25 ICM D/E/F
- 社区矩阵 lupynow 只参考，不整段抄进 wiki
- 不为每份 statement 新建案例页（防凑页）

## [2026-08-18] update | evolution round-03

- 加厚 16 个 cases：假设例子 + 摘要数字清单 + 灵敏度判定句 + 题面真数
- 新概念 [[abstract-numbers]]；concepts 全部补「本题怎么用」
- 烟幕题号纠偏：2025 国赛 A（round-01 误标 B）
- E/F 仍 low；除玻璃（README）外不升 high
- hard-rules 23 → 25（规则 24 假设三件套，25 摘要清单不编最优）
- Error Book E13/E14
- skill 1.1.0 → 1.2.0
- pages 29 → 30
- 对照表见 skill evolution/round-03.md

## [2026-08-18] ingest | official statements + 2 outstanding

- statements: CUMCM 2021-2025 A-E = 25/25; MCM/ICM 2022-2026 = 25/30 (缺 2023 A/C/D/E/F)
- outstanding: raw/papers/mcm-icm/mcm2025_2524924.pdf (6.3MB), mcm2025_2524926.pdf (楼梯磨损, 16页)
- MANIFEST.md written
- stair-wear case 挂上 2524926 来源

