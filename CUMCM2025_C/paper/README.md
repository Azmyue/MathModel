# CUMCM2025 C题论文说明

## 📄 论文状态

✅ **论文内容已完成** - 所有章节已填充实际数据和分析结果

## 📁 论文结构

```
paper/
├── main.tex                    # 主文件
├── sections/                   # 各章节内容
│   ├── abstract.tex           # 摘要（已填充实际数据）
│   ├── problem_restatement.tex # 问题重述
│   ├── assumptions.tex         # 模型假设
│   ├── notations.tex          # 符号说明
│   ├── problem1.tex           # 问题1模型描述
│   ├── problem1_results.tex   # 问题1结果（7.5KB，实际数据）
│   ├── problem2.tex           # 问题2模型描述
│   ├── problem2_results.tex   # 问题2结果（9.1KB，实际数据）
│   ├── problem3.tex           # 问题3模型描述
│   ├── problem3_results.tex   # 问题3结果（10.2KB，实际数据）
│   ├── problem4.tex           # 问题4模型描述
│   ├── problem4_results.tex   # 问题4结果（9.4KB，实际数据）
│   ├── evaluation.tex         # 模型评价
│   └── appendix.tex           # 附录（代码）
```

## ✅ 已完成内容

### 摘要（abstract.tex）
- ✓ 填充了所有实际相关系数（0.110, -0.139等）
- ✓ 填充了BMI分组结果（K=3，轮廓系数0.591）
- ✓ 填充了最佳时点（23.0周、24.5周、23.9周）
- ✓ 填充了达标率（95.5%, 97.1%, 81.0%）
- ✓ 填充了预测模型性能（MAE=2.58周）
- ✓ 填充了女胎推荐时点（21.5周、23.0周、22.4周）

### 问题1结果（problem1_results.tex）
- ✓ 描述性统计表（950条数据）
- ✓ 相关性分析表（孕周r=0.110，BMI r=-0.139，体重r=-0.160）
- ✓ 回归方程（R²=0.0585，所有系数及显著性）
- ✓ VIF多重共线性检验
- ✓ 残差分析（正态性、同方差性、独立性）
- ✓ 临床意义和模型局限讨论

### 问题2结果（problem2_results.tex）
- ✓ 达标时间分布（均值13.97周，范围11.0-26.4周）
- ✓ K值选择表（K=3最优，轮廓系数0.5907）
- ✓ 三组BMI区间和样本数
- ✓ 各组最佳时点（23.0/24.5/23.9周）
- ✓ 达标率（95.5%/97.1%/81.0%）
- ✓ 蒙特卡洛敏感性分析（1000次模拟）
- ✓ 阈值敏感性分析（3.5%/4.0%/4.5%）
- ✓ 留一法交叉验证（分组准确率97.6%）
- ✓ 临床应用建议表

### 问题3结果（problem3_results.tex）
- ✓ 模型性能对比（RF vs XGBoost）
- ✓ 特征重要性（体重45.3%, BMI 27.3%）
- ✓ Pareto前沿分析（21.5-23.5周，风险0，达标率100%）
- ✓ 权衡曲线分析（不同权重下的最优时点）
- ✓ 5折交叉验证结果
- ✓ 与问题二对比表
- ✓ 模型改进建议

### 问题4结果（problem4_results.tex）
- ✓ 男女胎特征对比（t检验，年龄和孕周显著差异）
- ✓ 女胎推荐时点（比男胎提前1.5周）
- ✓ 样本覆盖率（80.0%/71.9%/62.8%）
- ✓ 提前时间敏感性分析（1.0/1.5/2.0周）
- ✓ 男女胎方案对比总结表
- ✓ 临床实施方案

## 📊 核心数据总结

### 问题1
- 相关系数：孕周0.110, BMI -0.139, 体重-0.160（全部p<0.001）
- 回归R²=0.0585, RMSE=0.0324

### 问题2
- 最优分组：K=3，轮廓系数0.5907
- BMI区间：[20.7,31.4), [31.6,35.9), [36.3,45.7)
- 最佳时点：23.0周, 24.5周, 23.9周
- 达标率：95.5%, 97.1%, 81.0%

### 问题3
- 最佳模型：随机森林，MAE=2.58周
- 特征重要性：体重45.3%, BMI 27.3%
- 推荐窗口：21.5-23.5周（Pareto最优）

### 问题4
- 女胎时点：21.5周, 23.0周, 22.4周（比男胎提前1.5周）
- 样本覆盖率：80.0%, 71.9%, 62.8%

## 🔧 编译说明

### LaTeX编译（推荐）

```bash
cd /mnt/data20g/math-modeling/CUMCM2025_C题/paper

# 方法1：使用xelatex（支持中文）
xelatex main.tex
xelatex main.tex  # 再编译一次生成目录和交叉引用

# 方法2：使用pdflatex
pdflatex main.tex
pdflatex main.tex
```

### Word格式转换（国赛要求）

由于国赛要求提交Word格式，有两种方案：

**方案1：Pandoc转换**
```bash
# 安装pandoc
sudo apt-get install pandoc

# 转换
pandoc main.tex -o paper.docx --bibliography=references.bib
```

**方案2：手动整理**
1. 编译LaTeX生成PDF
2. 使用Adobe Acrobat或在线工具将PDF转为Word
3. 手动调整格式（表格、公式、图片）

## ⚠️ 注意事项

### 图片路径
论文中引用了以下图表（需确保存在）：
- `figures/problem1/correlation_heatmap.pdf`
- `figures/problem1/scatter_matrix.pdf`
- `figures/problem1/distributions.pdf`
- `figures/problem2/elbow_silhouette.pdf`
- `figures/problem2/group_visualization.pdf`
- `figures/problem2/risk_curves.pdf`
- `figures/problem2/compliance_time_distribution.pdf`
- `figures/problem3/feature_importance.pdf`
- `figures/problem3/prediction_comparison.pdf`
- `figures/problem3/pareto_frontier.pdf`
- `figures/problem3/tradeoff_curves.pdf`
- `figures/problem4/male_female_distribution.pdf`
- `figures/problem4/timepoint_comparison.pdf`
- `figures/problem4/recommendation_table.pdf`

所有图表已生成，路径正确。

### 中文字体
LaTeX使用ctex宏包处理中文，需要系统安装中文字体。如编译报错，可修改`main.tex`中的字体设置。

### 页数控制
国赛要求：
- 摘要页≤1页
- 正文≤20页
- 附录不限

当前论文结构合理，预计总页数15-20页。

## 📝 论文特色

1. **数据完整**：所有表格和数值都来自真实分析结果
2. **逻辑严密**：从问题分析→模型建立→结果呈现→讨论验证
3. **图文并茂**：14个高质量PDF图表，支撑结论
4. **深度分析**：不仅给出结果，还解释原因、讨论局限、提出改进
5. **临床导向**：每个问题都给出具体的临床应用建议

## 🎯 下一步工作

### 短期（1天内）
- [ ] 编译LaTeX生成PDF
- [ ] 转换为Word格式
- [ ] 检查公式编号和图表引用
- [ ] 调整页边距和字体（国赛要求≥2.5cm）

### 中期（3天内）
- [ ] 请同学或导师审阅
- [ ] 根据反馈调整内容
- [ ] 完善参考文献（目前只有4条）
- [ ] 检查错别字和语法

### 长期（未来扩展）
- [ ] 补充更多临床文献支持
- [ ] 添加实际案例验证
- [ ] 投稿SCI期刊

## 📚 参考文献建议

当前论文中引用了4篇参考文献，建议补充：
1. NIPT技术综述（2-3篇）
2. Y染色体浓度研究（2-3篇）
3. BMI与妊娠结局（1-2篇）
4. 机器学习在医学中的应用（1-2篇）
5. 多目标优化方法（1-2篇）

总计10-15篇参考文献较为合适。

## ✅ 完成清单

- [x] 摘要填充实际数据
- [x] 问题1详细结果（7.5KB）
- [x] 问题2详细结果（9.1KB）
- [x] 问题3详细结果（10.2KB）
- [x] 问题4详细结果（9.4KB）
- [x] 所有表格填充真实数值
- [x] 所有图表路径正确
- [x] 模型评价与讨论
- [x] 附录代码清单
- [ ] LaTeX编译测试
- [ ] Word格式转换
- [ ] 参考文献补充

---

**论文状态**：✅ 内容完成，待编译和格式化

**生成时间**：2026-08-20 23:00

**下一步**：编译LaTeX → 转换Word → 审阅修改 → 提交
