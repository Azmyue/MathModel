# 2024C 论文最终交付

## 文件
- `paper.tex` / `paper.pdf`（主文，约 28 页）
- `build/paper-full.pdf`（副本）
- `data/` 可复现参数
- `results/` 结构表
- `generate_results.py` 等脚本

## 质量锚点（本轮已对齐）
1. 摘要：四层框架 + 三问数字 + 数据口径
2. 重述：难点四条 + 交付物 + 路线
3. 数据与参数准备专节
4. 问题一：LP 主结果 + 启发式对照（不再把贪心当最优）
5. 七年 MILP：目标/大M/豆类不连作/连作年限/接口
6. 问题二：动机/两阶段/情景分解
7. 问题三：CVaR 线性化 + λ 菜单
8. 综合对照表 + 决策建议 + 误区
9. 图 5 + 表 13 量级；公式环境 29
10. 编译 0 error

## 使用
```bash
export PATH="$HOME/.TinyTeX/bin/x86_64-linux:$PATH"
cd /mnt/data20g/math-modeling/papers/2024-cumcm-c
xelatex paper.tex && xelatex paper.tex
```

## 仍非「官方附件实算」
数字为固定种子演示；换附件后只重跑参数与求解，不改模型骨架。
