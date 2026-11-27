# 国赛排版与图片检查表（交卷前勾）

配合样张：`math-modeling-wiki/latex/cumcm-layout.tex`  
编译：`bash latex/compile_check.sh`  
环境：`~/.TinyTeX` + `xelatex`（本机已装）

---

## A. 版心与文字

- [ ] 纸张 A4；页边距约 2.5 cm（或学校模板规定）
- [ ] 正文约 12 pt；行距 1.2–1.5；中文用 XeLaTeX + ctex/xeCJK
- [ ] 标题层级不超过 3 级；不混用乱字号
- [ ] 页眉不遮挡正文；页码连续（摘要页策略按当年规范）
- [ ] 编译 **两次** 以上，交叉引用无 `??`

## B. 图片排版（重点）

- [ ] 图题 **在下**，表题 **在上**
- [ ] 正文均有「如图 x」「见表 x」，且 label/ref 匹配
- [ ] 单图宽度约 `0.72–0.88\textwidth`（不要过窄居中留白过大）
- [ ] 双栏子图：各 `0.45–0.48\textwidth` + `\hfill`，**总宽 ≤ 版心**
- [ ] 子图优先 `minipage`（或 subcaption，需宏包齐全）
- [ ] 轴/图内量有 **单位**；线型可区分（实线/虚线），不单靠颜色
- [ ] 矢量优先：TikZ / PDF；位图 ≥ 300 dpi
- [ ] 浮动体默认 `[htbp]`；节末 `\FloatBarrier` 防漂到下问
- [ ] 少用 `[H]`（易大片空白）
- [ ] 编译 log：**Overfull \hbox = 0**（图超出版心必查）
- [ ] 不把代码截图、Excel 灰底默认图直接塞正文

## C. 表格

- [ ] 三线表（`booktabs`：top/mid/bottom rule）
- [ ] 数字列对齐；无数据用 `---` 而非空白乱填
- [ ] 表宽不撑破版心；过宽改 `tabularx` 或拆表
- [ ] baseline / 灵敏度表含单位与判定列

## D. 公式与符号

- [ ] 符号表与正文一致；单位写明
- [ ] 公式编号且正文引用；行间公式不溢出
- [ ] 不在段落中裸写 `\figwidth` 这类长度宏（会报 Missing number）

## E. 编译验收命令

```bash
export PATH="$HOME/.TinyTeX/bin/x86_64-linux:$PATH"
cd ~/software/math-modeling-wiki/latex
bash compile_check.sh cumcm-layout.tex
# 期望：bang_errors=0  overfull_hbox=0
```

## F. 样张已验证项（2026-08-18）

| 项 | 结果 |
|---|---|
| XeLaTeX + ctex | 通过 |
| 单图 TikZ | 通过 |
| 双栏 minipage 子图 | 通过（缩到 0.46 后 Overfull=0） |
| 灵敏度图 + 三线表 | 通过 |
| FloatBarrier / 页眉 | 通过 |
| bang_errors | **0** |
| overfull_hbox | **0** |
| PDF | `latex/build/cumcm-layout.pdf`（4 页） |

## G. 尚未接入（正式交卷另做）

- [ ] 官方/学校封面、承诺书页
- [ ] 页眉「第 x 页共 y 页」若规范要求
- [ ] 附录代码 `listings` 长文
- [ ] matplotlib 外置图 `\includegraphics` 流水线（当前样张用 TikZ 自绘）
