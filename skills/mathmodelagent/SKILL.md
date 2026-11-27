---
name: mathmodelagent
description: "Use when MathModelAgent stages, 华为杯/华数杯 templates, or MMA figures/verify."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [CUMCM, MCM, MathModelAgent, drawio, verify, figures]
    category: research
    related_skills: [math-modeling-contest, paper-writing-templates, mathematical-modeling, nature-figure, 2analysis-modeling, 3coding-visual, 4drawio, 5writing, 6verity]
---

# MathModelAgent 接入层

上游：`jihe520/MathModelAgent`  
稳定副本：`/mnt/data20g/math-modeling/vendor/MathModelAgent/`  
Hermes 已挂载阶段 skill：`1start-mathmodel` … `6verity`、`mathmodel-figure-templates`、`typst-author`、`mathmodel-doctor`。

**国赛/美赛总控仍是 `math-modeling-contest` + `contest-runbook.md`。**  
本 skill 只把 MMA 的阶段工具接到现有 P1–P6，不替换话术、不默认 Typst、不改 wiki 正主。

完整路由与禁区：`math-modeling-contest/references/mathmodelagent-bridge.md`。

## When to Use

- 用户点名 MathModelAgent / MMA / 1start–6verity
- 华为杯、华数杯、五一杯、电工杯、MathorCup 等**非国赛模板**
- 要可复现代码目录、`RESULTS_REPORT.md`、DrawIO 非数据图、写作门禁脚本
- 要 MMA 科研图模板（泰勒图、云雨图、ROC 等）

Don't use for:

- 国赛中文正文体例 → `paper-writing-templates`
- 文献精读/DOI 验真 → Nature 技能
- 把 `1start-mathmodel` 当成国赛开工（它会先问 Typst，和 runbook 冲突）

## 布局

```
/mnt/data20g/math-modeling/
  vendor/MathModelAgent/          # git 上游（勿改业务逻辑）
  .venv/                          # numpy/scipy/pandas/matplotlib/sklearn/openpyxl
  bin/mma                         # 统一入口
  skills/mathmodelagent/          # 本 hub
  papers/<year>-cumcm-<letter>/   # 国赛题目录仍是正主
```

赛题工作目录 = `papers/<id>/`。MMA 文件名映射到本体系，不要另起一套根目录。

| MMA 约定 | 本体系 |
|---|---|
| `plan.md` / `todo.md` | 可写在题目录；国赛主方案仍是 `L1-proof.md` + runbook |
| `reports/ANALYSIS_MODELING_REPORT.md` | 并入或旁路 `L1-proof.md`（拆题卡优先本体系结构） |
| `reports/RESULTS_REPORT.md` | `results/RESULTS_REPORT.md` |
| `code/` | `code/`（L2 求解脚本） |
| `figures/*.drawio` + PDF | `figures/`（与 TikZ 并存） |
| `paper/main.tex` | **国赛用** `paper.tex`，不用 MMA 的 cumcm-latex 换骨架 |
| `reports/VERIFY_REPORT.md` | `results/VERIFY_REPORT.md` |

## 调用（任意 skill 可跑）

```bash
export MMA_ROOT=/mnt/data20g/math-modeling/vendor/MathModelAgent
export MMA_PY=/mnt/data20g/math-modeling/.venv/bin/python
export PATH="/mnt/data20g/math-modeling/bin:$PATH"

mma doctor
mma figure --list
mma figure taylor-diagram --out /tmp/mma-fig
mma writing-check --main /path/paper.tex --figures-dir /path/figures
mma word /path/paper.tex -o /path/paper.docx
```

编码/作图一律用 `$MMA_PY`，不要用系统 `python3`（缺 matplotlib）。

## 阶段怎么插进现有工作流

| 现有 | 用 MMA | 硬覆盖 |
|---|---|---|
| P1 拆题 | `2analysis-modeling` 的「假设敏感性预检」可并进 `L1-proof.md` | 12 类本质、约束指回题面、主备三行仍按 contest |
| P2 落盘 | 可加 `code/` `results/` | 骨架仍是 `paper.tex` + `cumcm-skeleton.tex` |
| P4 求解 | `3coding-visual`：逐问跑通、写 RESULTS_REPORT、数据图 PDF | 精确 LP/MILP 为主；启发式只对照 |
| P5 图 | `4drawio` 非数据图；`mathmodel-figure-templates` 科研图；数值曲线也可 `nature-figure` | 正文流程图仍要 TikZ；图题中文 |
| P6 验收 | `6verity` 的 `writing_check.sh` | 外加段落深度、本文话术、`xelatex` bang_errors=0 |
| 非国赛杯赛 | `5writing` 模板族（huaweibei/huashubei/…） | 国赛禁止用 5writing 换话术 |
| 用户点名全自动 MMA | 才走 `1start-mathmodel`→6verity | 默认引擎 **LaTeX**；国赛仍跑 runbook |

## 禁区

1. 国赛不要问 Typst；不要用 `typst-author` 写竞赛卷。
2. 不要把 MMA 的「评委/提交清单」腔写进 `paper.tex`。
3. `5writing` 的国赛模板 **不能覆盖** 本体系段落深度（3–4 段/小节）。
4. 图模板脚本用的是**模拟数据**，论文里必须换成本题结果，禁止声称复现了某篇 Nature 图。
5. 不要启动 MMA 的 FastAPI/Vue（Redis + docker-compose），除非用户明确要 Web UI。

## Verification

- [ ] `mma doctor` 必须项：python venv + numpy/pandas/matplotlib + xelatex
- [ ] `mma figure --list` 能列出 11 个 id
- [ ] 国赛题目录仍在 `papers/<id>/paper.tex`，没有被改成 `paper/main.typ`
