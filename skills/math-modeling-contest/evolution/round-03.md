# Evolution round-03 · 2026-08-18

开轮时 PDF 子目录为空，按规则先加厚 16 个案例。采集进程随后落入 35 份完整赛题 PDF：抽文本 + `.meta.md`，题面真数回写对应案例。不编造读过获奖全文。

## 前后对照

| 指标 | round-02 结束 | 本轮后 |
|---|---|---|
| skill 版本 | 1.1.0 | 1.2.0 |
| 硬规则 | 23 | 25（+24 假设三件套，+25 摘要清单不编最优） |
| wiki 内容页 | 29 | 30（+ abstract-numbers） |
| cases 字节合计 | 12672（大多 600–900） | 见落盘后 `wc -c cases/*.md` |
| Error Book | E1–E12 | E1–E14 |
| 新 ingest 完整 PDF | 0 | 35（`statements/*.pdf`，旁路 `.meta.md`） |
| 跳过 | — | 同体积 `.tmp`；`cumcm/` `mcm-icm/` 仍空 |
| 复核 raw md | 3 | 3（有 frontmatter，未改正文） |
| E/F confidence | low | 仍 low |
| 玻璃 confidence | high | 仍 high（只读 README，不编正确率） |
| lint 断链 / 孤儿 | 0 / 0 | 跑脚本验收 |

## 盘点（动作 A）

| 路径 | 结果 |
|---|---|
| `raw/papers/*.md` ×3 | 已 ingest；玻璃 README 用于加厚；lupynow 不抄；LaTeX 模板不建案例 |
| `raw/papers/statements/*.pdf` ×35 | pypdf 可抽文本；写 `*.pdf.meta.md` |
| `raw/papers/statements/*.tmp` | 与对应 pdf 同体积，视为下载残件，不二次 ingest |
| `raw/papers/cumcm/`、`mcm-icm/` | 空（无获奖全文） |

## 本轮落盘

- 16 个 `cases/`：假设例子、摘要数字清单、灵敏度判定句；板凳龙/生产/烟幕/奥运/楼梯/五大湖/巴尔的摩/E/F 写回题面真数
- 烟幕题号纠偏为 2025 国赛 A
- `concepts/abstract-numbers.md` + 11 个旧概念「本题怎么用」
- `comparisons/geometry-then-optimize.md` 补摘要写法
- `errors/error-book.md` E13（编精确最优）、E14（灵敏度无判定句）
- `references/hard-rules.md` 24–25
- `index.md`、`log.md`、本文件

## 新规则（各 ≥2 案例）

24. 假设三件套 — 板凳龙 / 回焊炉 / 蔬菜 / 五大湖
25. 先列数字清单、路径级不编最优 — 玻璃 / 烟幕 / E 类 / abstract-numbers

## 刻意没做

- 没有为 35 份 statement 各建一页案例
- 没有把社区 skill 整段抄进 wiki
- 没有为凑页数拆一句话成新页（abstract-numbers 与 baseline/sensitivity 同级）
- 没有把烟幕分层秒数、奥运 93.2%/0.42 升成 high
- 没有给 E/F 编过程最优 ton/年

## 下一轮（round-04）

有获奖全文再升 confidence。优先 `raw/papers/cumcm/` 与 `mcm-icm/`。规则没有第二次出现不准再往 hard-rules 加。
