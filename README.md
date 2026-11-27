# MathModel

个人数学建模竞赛工作区：各题的 **代码、数据、结果、图表、LaTeX/Word 论文**。  
仓库只收复现所需文件，不含 API Key、`.env`、Python 虚拟环境和历年资料包。

- 仓库：https://github.com/Azmyue/MathModel
- 许可证：见 `LICENSE`（MIT）

---

## 目录一览

| 路径 | 赛事 / 用途 | 题目（论文标题） |
|------|-------------|------------------|
| [`A2025/`](A2025/) | 2025 国赛 A | 烟幕干扰弹投放策略（视线驻留带 + 接力协同） |
| [`B2025/`](B2025/) | 2025 国赛 B | 碳化硅外延层红外干涉测厚 |
| [`D2025/`](D2025/) | 2025 国赛 D | 矿井突水漫延与逃生路径 |
| [`CUMCM2025_C/`](CUMCM2025_C/) | 2025 国赛 C | 无创产前检测的时点选择与胎儿异常判定 |
| [`A2026_Huashu/`](A2026_Huashu/) | 2026 华数杯 A | 微构体导电渗流与混合介质成本优化 |
| [`C2026_Huashu/`](C2026_Huashu/) | 2026 华数杯 C | 面向算电协同的多目标调度 |
| [`CUMCM2026_D/`](CUMCM2026_D/) | 2026 国赛 D | 复杂电磁环境时频冲突检测与消解 |
| [`skills/`](skills/) | 工作流 | 竞赛分工、论文模板、建模规范 |
| [`bin/`](bin/) | 脚本 | `mma`、`tex_to_docx.py` |
| [`wiki/`](wiki/) | 笔记 | 概念索引 + 国赛 LaTeX 样张 |

每道赛题目录约定（CUMCM2026_D 除外）：

```
code/       求解与作图脚本
data/       题目附件或清洗后数据（A2025 无独立 data，参数写在代码里）
results/    JSON / CSV / xlsx 数值结果
figures/    论文用图
paper/      LaTeX 源码 + 编译出的 PDF / Word
```

`CUMCM2026_D/` 按问拆开：`main/` 为完整稿，`q1/`–`q4/` 为分问独立报告。

---

## 环境

论文统一用 **XeLaTeX + ctex（fandol）**。代码侧以 Python 3 为主。

```bash
# TeX（任选其一）
# TinyTeX / TeX Live，需带 ctex、amsmath、booktabs、geometry、graphicx、hyperref

# Python（按题目用到的包安装）
pip install numpy scipy pandas matplotlib scikit-learn \
            xgboost openpyxl seaborn
```

可选：`pandoc`（tex → docx）、`git`。

本仓库 **没有** 附带 `.venv` 和 Pandoc 二进制。`bin/mma` 里的路径仍指向原数据盘（`/mnt/data20g/math-modeling`），在本机克隆后需自行改环境变量，或直接用各题目录下的脚本。

---

## 编译论文

多数题目：

```bash
cd <题目录>/paper
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex   # 二次编译交叉引用
```

2026 国赛 D：

```bash
cd CUMCM2026_D/main
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
# 分问：q1/q1_main.tex … q4/q4_main.tex
```

国赛排版样张：

```bash
cd wiki/latex
bash compile_check.sh          # 默认 cumcm-layout.tex
```

已提交的 `paper/main.pdf`、`paper/paper.docx` 可直接阅读，不必先编译。

---

## 各题说明

摘要、模型细节以各题 `paper/` 正文为准，这里只写仓库里有什么、怎么跑。

### A2025 · 烟幕干扰弹

- **问题**：假目标坐标系下导弹 / 无人机 / 干扰弹三层运动学；圆柱真目标离散采样，保守遮蔽判定；投放参数优化。
- **代码**：`solve_q2.py`、`solve_q3.py`、`solve_q34.py`、`solve_q3_de.py`、`solve_q4_de.py`（差分进化 / Nelder–Mead）；`q5_*.py` 为第五问指派与联合精化；`geometry.py` / `fastgeom.py` 几何核；`redraw_figs.py` 出图。
- **结果**：`results/result{1,2,3}.xlsx`，以及 `q3_solution.json`、`q4_solution.json`、`q5_plan_final.json` 等。
- **论文**：`paper/main.tex` 按节 `\input{sections/00_abstract}` … `A_appendix.tex`。

### B2025 · 红外干涉测厚

- **问题**：碳化硅 / 硅外延层反射光谱，条纹周期反演光学厚度，色散修正与双角互证。
- **数据**：`data/附件1.xlsx` … `附件4.xlsx`，`data/clean1.npz`。
- **代码**：`eda.py`、`thickness.py`、`refractive.py`、`reliability.py`、`multibeam.py`、`make_figs.py`、`make_result_xlsx.py`；`build.sh` / `rebuild_b2025.sh` 一键流程。
- **论文图**：`paper/fig_b0_geometry.png` 等。

### D2025 · 矿井突水

- **问题**：巷道图上的波前漫延、充满时刻、时间依赖最短路逃生；单源 / 双源与方案调整。
- **数据**：`data/附件1.xlsx`、`附件2.xlsx`（两套矿井网络）。
- **代码入口**：`solve_all.py`；核心 `flood_core.py`、`cascade_fill.py`、`escape.py`；`export_tables.py`、`make_figs.py` 出表出图。
- **结果**：`results/result1-1.xlsx` … `result4-2.xlsx`，以及 `sim*.npz`、`summary.json`。

### CUMCM2025_C · NIPT 时点

- **问题**：Y 染色体浓度影响因素、BMI 分组最佳检测时点、多因素预测、女胎方案。
- **数据**：`data/male_cleaned.csv`（约 950 行）、`female_cleaned.csv`（约 490 行）、`compliance_time.csv`、`data_quality_report.json`。
- **代码**：`code/eda.py` → `data_preprocessing.py` → `problem1.py` … `problem4_fixed.py`；汇总 `rebuild_all.py`、`summary.py`。
- **结果 / 图**：`results/problem{1–4}/`、`figures/problem{1–4}/`。
- **成稿 PDF**：目录根下三份 `CUMCM2025_C题_论文*.pdf`；LaTeX 在 `paper/`（`main.tex` 标题即题名）。分析备忘见 `PROJECT_SUMMARY.md`、`ANALYSIS_REPORT.md`、`FINAL_SUMMARY.md`。

### A2026_Huashu · 微构体渗流

- **问题**：微构体内一维圆柱 / 零维球体导电网络：导通判定、渗流概率、临界填充量、成本优化。
- **数据**：`data/附件.xlsx`。
- **代码**：`fast_sim.py`、`hybrid_sim.py`、`run_q2_q3.py`、`run_q4_opt.py`、`run_ultra_precise.py`、`scan_N.py`；作图 `make_figures*.py`；`compile.sh` / `recompile.sh` 编论文。
- **结果**：`results/q2_*.csv`、`q3_*.csv`、`q4_*.csv`。
- **注意**：`paper/figures` 是指向 `../figures` 的相对符号链接。

### C2026_Huashu · 算电协同

- **问题**：跨区域算力任务调度、碳感知迁移、储能充放电、多区域联合优化。
- **代码**：`make_figures.py`、`copy_results.py`、`compile.sh`、`print_all_tables.py` 等。
- **结构**：`code/` `data/` `figures/` `paper/` `reports/` `results/`。

### CUMCM2026_D · 时频冲突

- **问题**：用频装备时频占用冲突检测、单参数平移消解、梳状装填、周期重构。
- **结构**：详见 [`CUMCM2026_D/README.md`](CUMCM2026_D/README.md)。表格写在 `.tex` 三线表里，不另附图。
- **正文引用图**（`main/figures/`）：`fig2_q1_data_processing.png`、`fig_flowchart.png`、`fig1_q1_occupancy_conflict.png`、`figB_delta_migration.png`、`figC_pack_bottleneck.png`、`figD_pareto_tightness.png`、`figF_alluvial_actions.png`。其余 png/pdf/svg 为备用素材。

---

## skills / bin / wiki

| 路径 | 作用 |
|------|------|
| `skills/math-modeling-contest/` | 国赛/美赛端到端流程：编码与论文分工、检查清单、模板 |
| `skills/paper-writing-templates/` | 摘要数字清单、章节骨架、图表规范、Word 参考文档 |
| `skills/mathematical-modeling/` | 通用建模方法 |
| `skills/mathmodelagent/` | 与 MathModelAgent 的衔接说明 |
| `bin/mma` | doctor / figure / writing-check / word（依赖原数据盘路径，克隆后需改） |
| `bin/tex_to_docx.py` | TeX 转 Word 辅助 |
| `wiki/index.md` | 概念与往年案例索引（仅 markdown，未收录 raw PDF） |
| `wiki/latex/` | `cumcm-layout.tex` 排版样张 |

---

## 未收录（有意省略）

- `.env`、API Key、证书、凭证文件
- `.venv/`、`opt/`（Pandoc 等本地二进制）
- `tmp/`、`logs/`、`__pycache__/`、LaTeX 中间文件（`.aux` `.log` `.toc`）
- `source-materials/`：历年赛题合集、书籍 PDF、他人论文包（体积大且不宜公开）
- `vendor/`：上游 MathModelAgent / nature-skills 完整副本
- `wiki/raw/`：知识库原始 PDF 归档

需要这些本地文件时，仍在原数据盘 `/data/disk/math-modeling`（或旧路径 `/mnt/data20g/math-modeling`）。

---

## 复现建议

1. 先读该题 `paper/main.pdf` 或 `sections/`，对问题编号。
2. 有 `data/` 的题目，确认附件 xlsx/csv 已在目录中。
3. 从 `code/` 里带 `solve` / `problem` / `run_` / `rebuild` 的脚本跑，结果写到 `results/`。
4. `xelatex` 两遍编 `paper/main.tex`，对照已提交 PDF。

各题具体入口脚本以目录内文件名为准，没有统一的 `Makefile`。
