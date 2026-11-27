---
name: paper-writing-templates
description: "Use when writing CUMCM papers: Word-first, structure, formulas."
version: 1.3.0
---

# 论文编写模板库（国赛为主）

写法 + 排版 + 图片。建模流程见 `math-modeling-contest`（`contest-runbook`、end-to-end-workflow、thinking-patterns）。

## 国赛标题体例

- 一级：`一、问题重述`（ctex `\chinese{section}`）
- 二级：`1.1 问题分析` / `1.2 模型建立` / `1.3 模型求解` / `1.4 结果分析`
- 禁止口语标题：如「为什么不够」「清单」「选用误区」

推荐章序：摘要 → 问题重述 → 假设 → 符号 → 数据预处理 → 分问（分析/建立/求解/结果）→ 多年扩展 → 综合比较 → 评价 → 结论

## 流程图

- **正文**：TikZ（随 PDF 编译）
- **可编辑**：`papers/<题>/figures/*.drawio`（`4drawio` / diagrams.net）
- 样张：`papers/2024-cumcm-c/figures/tech-route.drawio`
- 数值曲线 / 对照图可用 `nature-figure` 或 `mma figure`，再按本 skill 的图宽进 PDF；不要用 Nature 英文图注替换国赛图题。
- 华为杯/华数杯/五一杯等非国赛：用 `5writing` 的 `templates/zh/<杯赛>-latex/`，不要套本文件的国赛章序硬改对方模板。

## 图片排版

1. 单图 `0.75–0.85\textwidth`；双栏 minipage 各 0.45–0.46
2. 图题下、表题上；`[H]`/`[htbp]`；节末 `\FloatBarrier` 可选
3. 交稿主文件是 **Word**：`paper.docx`（可改正文和公式）。PDF 只作对照。

## format2025（国赛组委会 2025 修订，下次写必须遵守）

权威：`~/software/数学建模` → `source-materials/CUMCM2025Problems/format2025.doc`。

电子版（交稿 Word/PDF）：
- **第一页必须是摘要专用页**：标题 + 摘要 + 关键词，合计不超过一页；不要英文摘要
- **不要**承诺书、编号专用页、目录
- A4，上下左右页边距 **≥2.5cm**
- 页码从摘要页起，页脚中部阿拉伯数字 1,2,3…
- 正文尽量 **≤20 页**；其后附录不限页，须含支撑材料文件列表 + 可运行源程序（没有程序须写明）
- 摘要/正文/附录 **禁止**校名、队员、赛区等身份信息
- 引用须列参考文献并在正文标注
- 电子稿与纸质（除承诺书/编号页外）内容格式一致；单文件 Word 或 PDF，≤20MB，不压缩

纸质另加：第1页承诺书、第2页编号专用页（电子版严禁放入）。

## Word 是主流（交稿 + 你改稿）

交稿以 `paper.docx` 为准。用 **WPS / Microsoft Word** 打开即可改字、改表、双击改公式（OMML，不是图片）。

第一次从 tex 导出：

```bash
mma word papers/<题>/paper.tex
```

之后**不要反复从 tex 覆盖**。你在 Word 里改的才算数。整份重出必须显式 `--force`（会丢掉手工修改）。

体例：A4、页边 ≥2.5cm、宋体正文 / 黑体标题、1.5 倍行距、首行缩进 2 字、一级「一、」、二级「1.1」。公式可编辑。**三线表**（顶线、表头下线、底线，无竖线无底纹，拉满版心）。图灰度黑框，题注「图n」「表n」居中并在正文交叉引用。

样张：`/mnt/data20g/math-modeling/papers/2024-cumcm-c/paper.docx`

## 正文话术

国赛论文人称：本文建立/求解得到/分析表明。禁止评委、演示口径、附件口语堆砌。

## 样张

- Word（主）：`/mnt/data20g/math-modeling/papers/2024-cumcm-c/paper.docx`
- PDF（对照）：`/mnt/data20g/math-modeling/papers/2024-cumcm-c/paper.pdf`
