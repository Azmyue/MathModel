# 公式与 LaTeX

## 铁律

1. 符号第一次出现就定义，带单位。全文同一对象同一符号。
2. 从本题变量推，不贴教科书通式。把教材公式里的 x,y 换成题面里的把手坐标、螺距、硬度。
3. 每个编号方程前写 1–2 句「为什么成立」（守恒、几何、定义、统计假定）。
4. 行内公式 `$...$`，独立公式用 `equation` 并编号。国赛/美赛都不要用无编号的 `\[ \]` 当主结果。
5. 多行对齐用 `align`。分段用 `cases`。矩阵用 `bmatrix`。
6. 单位用正体：`$v = 1.0\,\mathrm{m/s}$`，不要 `$m/s$` 当变量。
7. 下标：文字下标正体 `t_{\mathrm{end}}`，指标变量斜体 `x_{i}`。

## 国赛模板

- 引擎：XeLaTeX
- 选用仍在维护的 `EmpyreanHYR/CUMCM-Latex-template`（含 AI 使用报告）。老模板会缺这一页。
- 必备宏包：`amsmath`, `amssymb`, `booktabs`, `graphicx`, `siunitx`（可选）, `bm`
- 中文：模板自带 CTeX/fontspec。不要自己乱切 `ctexart` 又套一层。

最小公式环境：

```latex
% 为什么成立：第 i 个把手在等距螺线上，极径随累计转角线性增加
\begin{equation}
  r_i = r_0 + \frac{p}{2\pi}\theta_i
  \label{eq:spiral}
\end{equation}
其中 $r_i$ 为第 $i$ 个把手到盘心的距离（m），$p$ 为螺距（m），$\theta_i$ 为极角（rad）。
```

## 美赛模板

- 选用 Overleaf MCM/ICM：`latex-template-for-mcm-icm`（`rwgdhsxfxkwj`）或当年 COMAP 官方 zip。
- Summary Sheet 单独一页，不在此写公式推导。
- 模型第一次出现给缩写：`Wear-Informed Arrival Reconstruction (WIAR)`。
- 伪代码用 `algorithm` + `algorithmic`，或加框的 numbered list。不要贴 80 行 Python。

## 符号表

正文假设节后立刻放表，模板见 `templates/symbol-table.md`。列：符号 / 含义 / 单位 / 首次出现。不要把只在附录出现的临时循环变量放进来。

## 图表

```latex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.72\textwidth]{fig3-collision.pdf}
  \caption{调头段相邻板凳的最小间距随时间变化。虚线为板凳半宽，
  穿越虚线即判定碰撞。}
  \label{fig:collision}
\end{figure}
由图~\ref{fig:collision} 可知，……
```

- 图宽：单栏约 `0.72\textwidth`，双图 `0.48\textwidth`。
- 表用 `booktabs`：`\toprule \midrule \bottomrule`，禁止竖线。
- 数值表注明单位；对比表必须有 baseline 行。

## 不要做

- 用整页截图当公式
- 同一物理量中英文符号混用（v 和 速度 交替）
- 未引用的公式编号
- 把 MATLAB 默认图（灰底、无字号控制）直接塞进论文
