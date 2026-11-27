# MathModelAgent × 本体系

上游：`jihe520/MathModelAgent`  
稳定副本：`/mnt/data20g/math-modeling/vendor/MathModelAgent/`  
Hub：`mathmodelagent`（`/mnt/data20g/math-modeling/skills/mathmodelagent/`）  
Python：`/mnt/data20g/math-modeling/.venv/bin/python`  
CLI：`/mnt/data20g/math-modeling/bin/mma`

国赛/美赛正文规则仍以 `math-modeling-contest` + `paper-writing-templates` 为准。MMA 的 Typst 默认、杯赛模板、Web UI **不得覆盖** runbook。

## 谁当总控

| 场景 | 总控 | MMA 角色 |
|---|---|---|
| 国赛/美赛做题 | `contest-runbook.md` P1–P6 | 阶段工具（分析预检、编码、DrawIO、门禁、图模板） |
| 华为杯/华数杯/五一杯/电工杯/MathorCup | `5writing` 选对应模板 | 写稿引擎 |
| 用户点名「按 MathModelAgent 全自动」 | `1start-mathmodel` | 全流水线；引擎默认 LaTeX |
| 文献/DOI/Paper Card | Nature 技能 | 不动 |

## 路由（每个工作流都能用）

| 竞赛任务 | 用 | 不要用 |
|---|---|---|
| 拆题、约束、主备模型 | 本 skill P1 + 可选 `2analysis-modeling` 假设敏感性预检 | 只用 MMA 分析报告替代 `L1-proof.md` |
| 国赛正文 | `paper-writing-templates` | `5writing` 的 cumcm 模板换骨架；`typst-author` |
| 杯赛正文（非国赛） | `5writing` `templates/zh/<杯赛>-latex/` | 硬套国赛 3–4 段体例到对方模板（先看杯赛格式） |
| L2 编码与数据图 | `3coding-visual` + `$MMA_PY` | 系统 python3（无 matplotlib） |
| 技术路线/流程图 | 正文 TikZ + `4drawio` 的 `.drawio` | 只用 DrawIO、丢掉 TikZ |
| 泰勒图/云雨图/ROC 等科研图 | `mathmodel-figure-templates` | 把模拟数据当本题结果 |
| 数值曲线/对照/灵敏度 | `nature-figure` 或 MMA 图模板 | Nature 英文 caption |
| 写完门禁 | `6verity` `writing_check.sh` + 本 skill 段落/话术清单 | 只跑 MMA 脚本就当验收完 |
| 环境检查 | `mathmodel-doctor` 或 `mma doctor` | 静默 `apt install` |

## 目录映射

工作目录固定为 `papers/<year>-cumcm-<letter>/`（或杯赛等价目录）：

```
L1-proof.md                    # P1 正主
results/RESULTS_REPORT.md      # 3coding-visual
results/VERIFY_REPORT.md       # 6verity
code/                          # 求解脚本
figures/*.drawio *.pdf         # 4drawio + 数据图
paper.tex                      # 国赛正主（不是 paper/main.tex）
```

调用 `writing_check.sh` 时显式传路径：

```bash
mma writing-check \
  --paper-dir "$PAPER_DIR" \
  --main "$PAPER_DIR/paper.tex" \
  --figures-dir "$PAPER_DIR/figures" \
  --results-file "$PAPER_DIR/results/RESULTS_REPORT.md" \
  --problem-analysis "$PAPER_DIR/L1-proof.md" \
  --internal-term "评委" --internal-term "演示口径" --internal-term "附件口语"
```

## 国赛硬覆盖（相对 MMA）

1. 人称：本文建立 / 求解得到 / 分析表明。禁止评委、演示口径、附件口语。
2. 每小节默认 3–4 自然段（重点 5–8）；bullet/公式不算段。
3. 标题：一、二、三…；二级 1.1 问题分析 / 模型建立 / 模型求解 / 结果分析。
4. 图：正文 TikZ；可编辑 `figures/*.drawio`。
5. 大 tex 多次小 patch。
6. 默认 LaTeX/xelatex，不问 Typst。

## 建议闭环

赛题主线：runbook P1–P6。  
MMA 支线（不阻塞）：P1 可加假设预检；P4 用 3coding-visual；P5 用 4drawio + 图模板；P6 加 writing_check。  
文献支线仍是 Nature。
