# Nature Skills × 数学建模竞赛

上游：`Yuan1z0825/nature-skills`（19 可触发 + `nature-shared`）  
稳定副本：`/mnt/data20g/math-modeling/vendor/nature-skills/`  
Hermes：`~/.hermes/skills/nature-*`、`~/.hermes/skills/researchwrite`

国赛/美赛正文规则仍以 `math-modeling-contest` + `paper-writing-templates` 为准。Nature 期刊体例不得覆盖国赛话术。

## 路由

| 竞赛任务 | 用 | 不要用 |
|---|---|---|
| 优秀论文精读进 wiki / cases | `nature-paper-card`、`nature-reader` | 把 Paper Card 当国赛正文 |
| 查文献、DOI、他引 | `nature-academic-search` + 已有 `arxiv` / `grounded-citations` | `nature-citation` 当主文献源（它偏向 CNS 系列） |
| 参考文献验真 | `nature-ref-verifier` | 手写未核验 DOI |
| 统计口径 / 对照 / 灵敏度表述 | `nature-statistics` 的「单位、重复、效应、区间」检查 | 把 p 值八股搬进国赛 |
| matplotlib 投稿级图 | `nature-figure` | 替代正文 TikZ / drawio 流程图 |
| 国赛中文正文 | `paper-writing-templates`（本文 / 分析→建立→求解→结果） | `nature-writing` / `nature-polishing`（Nature 英文稿） |
| 开题/科研计划（非竞赛卷） | `researchwrite`（即 nature-proposal-writer） | 当国赛论文骨架 |
| 文献汇报 PPT | `nature-paper2ppt` | 当竞赛附件正文 |

## 国赛硬覆盖

1. 人称：本文建立 / 求解得到 / 分析表明。禁止评委、演示口径、附件口语。
2. 每小节默认 3–4 自然段（重点 5–8）；bullet/公式不算段。
3. 标题：一、二、三…；二级 1.1 问题分析 / 模型建立 / 模型求解 / 结果分析。
4. 图：正文 TikZ；可编辑 `papers/<题>/figures/*.drawio`。
5. 大 tex 多次小 patch，禁止单次巨型 write_file。

## 建议闭环

赛题主线：`contest-runbook.md` P1–P6（拆题→落盘→论证→求解→图→验收）。  
文献支线（不阻塞）：`nature-academic-search` / `nature-paper-card` → `cases/`、wiki。  
成文后按需：`nature-statistics`、`nature-ref-verifier`。
