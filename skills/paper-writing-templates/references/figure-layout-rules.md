# 图片排版铁律（国赛）

## 宽度

| 类型 | 推荐宽度 | 备注 |
|---|---|---|
| 单图 | 0.75–0.85 `\textwidth` | 过窄显空，过宽易 Overfull |
| 并排两图 | 各 0.45–0.48 | 中间 `\hfill`，总宽≤1.0 |
| 通栏大表转图 | ≤0.95 | 优先拆表 |

## 浮动

```latex
\begin{figure}[htbp]
  \centering
  % 内容
  \caption{……（含对象与单位）}
  \label{fig:xxx}
\end{figure}
% 节末：
\FloatBarrier
```

## 并排（不依赖 subcaption）

```latex
\begin{figure}[htbp]
  \centering
  \begin{minipage}[t]{0.46\textwidth}
    \centering
    % 左图
    \centerline{\small (a) ……}
  \end{minipage}
  \hfill
  \begin{minipage}[t]{0.46\textwidth}
    \centering
    % 右图
    \centerline{\small (b) ……}
  \end{minipage}
  \caption{总题：……}
  \label{fig:both}
\end{figure}
```

## 检验

```bash
grep -c 'Overfull \\hbox' build/*.log   # 目标 0
grep -c '^!' build/*.log                # 目标 0
```

Overfull 常见原因：minipage 0.48+0.48+间距 > 1；TikZ scale 过大；表列过多。

## 与内容图清单关系

「画什么图」见 `figures-and-tables-guide.md`；  
「图在页面怎么摆」见本文 + `layout-checklist.md`。
