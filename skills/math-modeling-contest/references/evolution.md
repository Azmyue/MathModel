# 知识库进化

wiki：`~/software/math-modeling-wiki`  
skill 进化记录：本 skill 的 `evolution/round-NN.md`（用 write_file 写，不要塞进 references）

按 `llm-wiki` 操作。每轮先读 SCHEMA + index + log 末尾。

## 何时跑一轮

- 用户说「继续进化 / 灌论文 / lint wiki」
- 刚写完一题或刚读完一篇获奖论文
- 定时任务触发（若已挂 cron）

## 一轮动作（按序）

1. **收集 3–8 篇**可抽取文本的优秀论文或复现笔记（本地 PDF、arxiv、期刊、开源题解）。远程抓取失败就换源，不要停。
2. **ingest**：原文进 `raw/papers/`（加 source_url / ingested / sha256）。不可改 raw。
3. **抽路径**：题型、对象、假设、模型链、关键数、灵敏度做法、篇章诡计（摘要怎么写数）。
4. **写/更新** `cases/` 一页 + 相关 `concepts/` + 必要时 `errors/error-book.md`。
5. **互链**：新页至少 2 条 `[[wikilinks]]`；老页补回链。
6. **稳定规则**：同一教训 ≥2 个案例 → 补 `references/hard-rules.md`，并在本轮 `evolution/round-NN.md` 写 diff。
7. **lint**：孤儿页、断链、index 遗漏、缺 frontmatter、缺单位的「关键数」。
8. **对照**：本轮结束在 log 里写页数、链接数、新增规则数。要前后数字，不要「有所完善」。

## 论文从哪来（自己决定，按这个顺序试）

1. 本机已有 PDF：`~/software/**/cumcm*`, `~/Downloads`, wiki `raw/`
2. 开源复现仓库 README / 笔记（GitHub）
3. 期刊公开 PDF（实验科学与技术等讲评）
4. arXiv / COMAP 公开获奖页
5. 已在 `evolution/round-01.md` 里对照过、但还没有原文的题：补原文；补不到就保持「路径级」案例，confidence: medium

不要一次装社区 skill 来代替 ingest。

## 案例页最低字段

见 wiki SCHEMA。缺「关键数+单位」的案例页视为未完成。

## 不要做

- 用对话里的印象冒充读过全文（confidence 标 low/medium）
- 把社区 SKILL 原文整段抄进 wiki
- 为了凑页数把一句话拆成新页
- 进化轮次只改 skill 不改 wiki，或反过来
