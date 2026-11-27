# 2026 全国大学生数学建模竞赛 D题 LaTeX 工程

干净可编译源码包。表格均在 `.tex` 中以 booktabs 三线表给出，不另附图片表。

## 目录

```
CUMCM2026-D-latex/
  main/          主论文（完整稿）
    main.tex
    sections/    摘要、重述、分析、假设、符号、四问、评价、文献、支撑材料
    figures/     全部图片素材（正文引用 7 张 PNG）
  q1/ … q4/      各问独立报告源码
  README.md
```

## 编译主论文

需要 XeLaTeX（ctex + fandol）。在 `main/` 下执行：

```bash
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

独立报告同理，在对应目录编译 `q1_main.tex` / `q2_main.tex` / `q3_main.tex` / `q4_main.tex`。

## 主论文正文引用图

- figures/fig2_q1_data_processing.png
- figures/fig_flowchart.png
- figures/fig1_q1_occupancy_conflict.png
- figures/figB_delta_migration.png
- figures/figC_pack_bottleneck.png
- figures/figD_pareto_tightness.png
- figures/figF_alluvial_actions.png

其余 png/pdf/svg 为同题备用素材，正文未引用。
