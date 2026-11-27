# 符号表

复制到论文「符号说明」。只收正文用到的量。循环下标 i,j,t 若含义固定可收一条。

| 符号 | 含义 | 单位 | 首次出现 |
|---|---|---|---|
| $L$ | 相邻把手中心距 | m | §3.1 |
| $p$ | 螺距 | m | §3.1 |
| $\theta_i$ | 第 $i$ 个把手极角 | rad | §3.1 |
| $r_i$ | 第 $i$ 个把手极径 | m | §3.1 |
| $v_0$ | 龙头把手速度 | m/s | §3.2 |
| $d_{\min}$ | 调头段最小间距 | m | §3.4 |
| $K$ | Archard 磨损系数 | — | §4.1 |
| $H$ | 材料硬度 | Pa | §4.1 |

LaTeX：

```latex
\begin{table}[htbp]
  \centering
  \caption{主要符号}
  \label{tab:symbols}
  \begin{tabular}{llll}
    \toprule
    符号 & 含义 & 单位 & 首次出现 \\
    \midrule
    $L$ & 相邻把手中心距 & m & §3.1 \\
    $p$ & 螺距 & m & §3.1 \\
    \bottomrule
  \end{tabular}
\end{table}
```
