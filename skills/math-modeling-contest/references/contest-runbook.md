# 国赛接到题目就走（可执行 runbook）

触发：用户丢题面 / PDF / 附件 / 「做 2024C」/ 「按国赛走」。  
目标：不追问一堆选项，按本文件从拆题走到可编译稿。  
正文体例只服从 `paper-writing-templates` + 本 skill；Nature 技能只做检索/精读/验真/数值图；MathModelAgent 只做编码/DrawIO/门禁/杯赛模板（见 `mathmodelagent-bridge.md`）。

---

## 0. 开工闸门（先判断，再动手）

| 已有 | 动作 |
|---|---|
| 题面文本或 PDF | 必须开跑 |
| 附件数据 | L2 真算；无附件则 L1 写满并声明口径，摘要不编最优 |
| 年份+字母未知 | 从文件名/页眉推断；推断不了用 `papers/scratch-<YYYYMMDD>/` |
| 用户只要拆题 | 停在 P1 产出拆题卡 |
| 用户只要论文 | P1→P6 全走 |

**默认不做（除非用户点名或题面强制）：**  
`nature-writing`、`nature-polishing`、`nature-citation`、`nature-paper2ppt`、`researchwrite`、开题前精读一堆 CNS、`1start-mathmodel`、Typst。

---

## P1 拆题（不写论文）

产出：`papers/<year>-cumcm-<letter>/L1-proof.md`

1. 读题面全文 + 附件目录（先列文件，再读表头）。  
2. 判 12 类本质（见 `problem-types.md`），**不要先认字母**。  
3. 按问列出交付物（表/数/方案）。  
4. 列出必须/不得 → 约束编号 C1,C2…（每条能指回题面原句）。  
5. 主备模型三行：A / B / 为什么选 A（指回题面）。  
6. 信息集：确定 / 分布 / 风险，对应到各问。  
7. 摘要数字清单：指标 + 单位 + `[待填]`。

可选：用 `2analysis-modeling` 把「假设敏感性预检」并进同一份 `L1-proof.md`，不要另起一份替代拆题卡。

闸门：没有主备三行和 C 列表，不准开写 `paper.tex` 正文。

---

## P2 落盘

```
papers/<year>-cumcm-<letter>/
  paper.docx  paper.tex  paper.pdf  figures/  data/  results/  L1-proof.md  code/
```
`paper.docx` 是交稿主文件（你直接改）。tex/pdf 是备份与对照。

套 `templates/cumcm-skeleton.tex` + `cumcm-layout.tex`。  
技术路线：TikZ 进正文，同步 `figures/tech-route.drawio`（`4drawio` 可补其它非数据图）。

---

## P3 L1 论证（数字可占位）

顺序：重述 → 假设（三件套）→ 符号 → 数据 → 分问（分析/建立/求解/结果）→ 综合 → 评价 → 结论。  
摘要最后写。占位：`\textbf{[XX]}`。

每小节 3–4 自然段（分析/结果 5–8）。公式前后要有话；表后写机制句（结构/为何/对照/代价）。  
大 tex **多次小 patch**。

---

## P4 L2 求解

附件 → 参数表。主结果必须是可声明的精确 LP/MILP（或题面指定方法）。  
启发式只当对照。灵敏度真扰动，并写判定句。  
编码用 `3coding-visual` + `/mnt/data20g/math-modeling/.venv/bin/python`，产出 `code/` 与 `results/RESULTS_REPORT.md`。  
无附件：保持占位，摘要禁止「最优 12.34 万」。

---

## P5 图

| 图类 | 工具 |
|---|---|
| 流程/技术路线 | TikZ + `4drawio`（`.drawio` 源） |
| 数值曲线、对照、灵敏度 | `nature-figure` 或 `mma figure` 模板 → 再按国赛图宽插入 |
| 泰勒/云雨/ROC 等科研图 | `mathmodel-figure-templates`（换成本题数据，禁止模拟数当结果） |
| 图题 | 中文，不用 Nature 英文 caption |

---

## P6 验收

- [ ] 假设三件套；约束能指回题面  
- [ ] 主备+为何选  
- [ ] baseline + 灵敏度判定句  
- [ ] 每小节段落数达标（bullet 不算）  
- [ ] 摘要按问报**已算**数  
- [ ] 已导出并打开 `paper.docx`：正文/表/公式均可改（WPS 或 Word）  
- [ ] `xelatex` 两遍出 PDF 对照，`bang_errors=0`（可选）  
- [ ] 正文无评委/演示/附件口语  
- [ ] 有参考文献才跑 `nature-ref-verifier`  
- [ ] 有统计推断才跑 `nature-statistics`（优化题不要套 p 值八股）  
- [ ] `mma writing-check --main paper.tex --figures-dir figures --internal-term 评委 --internal-term 演示口径`

---

## P7 回写（题做完才做）

坑出现 ≥2 次 → `hard-rules.md`。  
同类优秀论文对照 → `nature-paper-card` 写入 `cases/`，**不阻塞本题**。

---

## Nature 技能何时插进来

| 时机 | 技能 | 失败怎么办 |
|---|---|---|
| 题面方法不明、要机理对照 | `nature-academic-search` + `arxiv` | 跳过，用题面可计算化继续 |
| 读一篇已有 PDF 进 wiki | `nature-reader` / `nature-paper-card` | 不写进竞赛正文 |
| 正文已引用文献 | `nature-ref-verifier` | 删未核验条目 |
| 数值图 | `nature-figure` 或 `mma figure` | 退回 matplotlib 默认样式 |
| 统计报告审查 | `nature-statistics` | 只改口径，不改国赛结构 |
| L2 编码/数据图 | `3coding-visual` | 系统 python3（缺图库） |
| 非数据流程图 | `4drawio` | 丢掉正文 TikZ |
| 写完文本门禁 | `6verity` / `mma writing-check` | 只跑脚本就算段落深度过关 |
| 华为杯等非国赛 | `5writing` | 用它换国赛骨架 |

**禁止：** 用 `nature-citation` 堆 CNS；用 `nature-writing` 当国赛章节；把 Paper Card 粘进 `paper.tex`；用 `1start-mathmodel` 替代本 runbook；国赛改 Typst。

---

## 已知不合理点（已避开）

1. **先精读再做题**：赛时题面自洽，文献是加分不是开工条件。  
2. **workflow 里写「评委要什么」**：那是拆题动作，**不得写进 PDF**；提问改为「交付物/约束/信息集」。  
3. **L1 未拆清就铺 20 页**：先 P1 闸门。  
4. **无数据还写精确最优**：L2 缺附件则声明口径。  
5. **优化题套期刊统计八股**：CVaR/灵敏度不是 p 值游戏。  
6. **Nature 英文润色国赛中文**：话术冲突，已禁。  
7. **检索失败就停工**：文献支线，建模主线不停。
