# Evolution round-02 · 2026-08-18

不新搜网。在 round-01 的 15 题路径 + 已入库 3 份原文上做规则提升。

## 前后对照

| 指标 | round-01 结束 | 本轮后 |
|---|---|---|
| skill 版本 | 1.0.0 | 1.1.0 |
| 硬规则 | 19 | 23 |
| wiki 内容页 | 25 | 29 |
| Error Book | E1–E10 | E1–E12 |
| 对照页 | 0 | 1（先几何后优化） |
| skill 参考/模板 | 9+3 | 10+4 |
| lint 脚本 | 无 | `scripts/lint_wiki.py` |
| 断链 / 孤儿 | 0 / 0 | 跑脚本验收 |

## 从 15 题里新钉死的规则（各 ≥2 案例）

20. 先可计算判定，再求解器 — [[geometry-then-optimize]]：板凳龙 / 烟幕 / 定日镜
21. 特征必须能搬走 — 信贷 23 特征迁无标签；玻璃问题二模型鉴别未知样本
22. 美赛模型起名+缩写 — 奥运 HARMONIE + Summary 体例
23. 分类灵敏度用加噪跳变 — 玻璃、信贷分级

## 本轮落盘

- wiki：`concepts/sensitivity.md`、`concepts/feature-transfer.md`、`comparisons/geometry-then-optimize.md`、`cases/icm-f-quantified-policy.md`（F 从 E 拆出）
- skill：`references/paper-paths.md`、`templates/dissection-table.md`、`scripts/lint_wiki.py`
- `hard-rules.md` 20–23；Error Book E11/E12
- 玻璃案例已在 round-01 用 README 升到 high，本轮不改其路径

## 刻意没做

- 没有再开网页去「找论文」。用户本轮指令是立刻落盘、不要调研。
- E/F 仍 low：没有单篇全文就不装 high。

## 下一轮（round-03）

有原文再升 confidence。优先本地 PDF。规则没有第二次出现不准再往 hard-rules 加。
