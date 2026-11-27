# CUMCM2025 C题 项目完成总结

## 📊 项目状态

✅ **全部完成！** 所有4个问题已完成分析并生成结果。

---

## 📁 目录结构

```
CUMCM2025_C题/
├── data/                          # 清洗后的数据
│   ├── male_cleaned.csv           # 男胎清洗数据（950行）
│   ├── female_cleaned.csv         # 女胎清洗数据（490行）
│   ├── compliance_time.csv        # 达标时间数据（249位孕妇）
│   └── data_quality_report.json   # 数据质量报告
│
├── code/                          # 分析代码
│   ├── eda.py                     # 探索性数据分析
│   ├── data_preprocessing.py      # 数据预处理
│   ├── problem1.py                # 问题1：相关性与回归
│   ├── problem2.py                # 问题2：BMI分组优化
│   ├── problem3.py                # 问题3：多因素预测
│   ├── problem4_fixed.py          # 问题4：女胎方案设计
│   └── summary.py                 # 项目总结
│
├── results/                       # 分析结果
│   ├── problem1/                  # 相关性、回归JSON和CSV
│   ├── problem2/                  # 最佳时点CSV
│   ├── problem3/                  # Pareto前沿、特征重要性
│   └── problem4/                  # 女胎推荐方案
│
├── figures/                       # 可视化图表（17个PDF）
│   ├── problem1/                  # 3个图（相关性、散点、分布）
│   ├── problem2/                  # 4个图（肘部法则、分组、风险）
│   ├── problem3/                  # 4个图（特征、Pareto、权衡）
│   └── problem4/                  # 3个图（对比、时点、表格）
│
└── ANALYSIS_REPORT.md             # 完整分析报告（本文件）
```

---

## ✅ 已完成任务清单

### 数据预处理
- [x] 探索性数据分析（EDA）
- [x] 缺失值处理（12.2%男胎，19%女胎）
- [x] 异常值检测与标记（0.84%）
- [x] 特征工程（孕周转换、BMI分类、达标标志）
- [x] 生成清洗数据集

### 问题1：Y染色体浓度影响因素
- [x] Pearson相关性分析（5个变量）
- [x] 多元线性回归建模（R²=0.0585）
- [x] 多项式回归（2次）
- [x] 3个可视化图表
- [x] 结果JSON和CSV保存

### 问题2：BMI分组与最佳时点
- [x] K-means聚类（K=3最优）
- [x] 轮廓系数分析（0.5907）
- [x] 各组最佳时点计算（95%达标）
- [x] 蒙特卡洛敏感性分析（1000次）
- [x] 4个可视化图表

### 问题3：多因素综合优化
- [x] 随机森林预测模型
- [x] XGBoost预测模型
- [x] 特征重要性分析
- [x] Pareto多目标优化
- [x] 5折交叉验证
- [x] 4个可视化图表

### 问题4：女胎NIPT方案
- [x] 男女胎特征对比（t检验）
- [x] 女胎推荐时点方案（3组）
- [x] 样本覆盖率验证
- [x] 3个可视化图表
- [x] 推荐方案JSON和CSV

---

## 🔍 核心发现

### 1. Y染色体浓度影响因素
- **孕周**：正相关（r=0.11, p<0.001）
- **BMI**：负相关（r=-0.14, p<0.001）
- **体重**：负相关最显著（r=-0.16, p<0.001）

### 2. BMI分组方案
| 组别 | BMI区间 | 样本数 | 达标时间均值 |
|------|---------|--------|-------------|
| 第1组 | 20.7-31.4 | 134 | 13.8周 |
| 第2组 | 31.6-35.9 | 105 | 13.7周 |
| 第3组 | 36.3-45.7 | 21 | 16.4周 |

### 3. 男胎NIPT最佳时点
| BMI组 | 最佳时点 | 达标比例 | 潜在风险 |
|-------|----------|----------|----------|
| 低BMI | 23.0周 | 95.5% | 3 |
| 中BMI | 24.5周 | 97.1% | 0 |
| 高BMI | 23.9周 | 81.0% | 3 |

### 4. 女胎NIPT推荐时点
比男胎提前1.5周：
- 低BMI：21.5周
- 中BMI：23.0周
- 高BMI：22.4周

**理由**：女胎NIPT检测染色体异常，不依赖Y染色体浓度达标。

---

## 📈 生成的图表（17个PDF）

### 问题1（3个）
1. `correlation_heatmap.pdf` - 相关性热力图
2. `scatter_matrix.pdf` - 散点图矩阵
3. `distributions.pdf` - 变量分布图

### 问题2（4个）
1. `elbow_silhouette.pdf` - 肘部法则+轮廓系数
2. `group_visualization.pdf` - 分组可视化
3. `risk_curves.pdf` - 风险曲线
4. `compliance_time_distribution.pdf` - 达标时间分布

### 问题3（4个）
1. `feature_importance.pdf` - 特征重要性
2. `prediction_comparison.pdf` - 预测对比（RF vs XGBoost）
3. `pareto_frontier.pdf` - Pareto前沿
4. `tradeoff_curves.pdf` - 双目标权衡曲线

### 问题4（3个）
1. `male_female_distribution.pdf` - 男女胎分布对比
2. `timepoint_comparison.pdf` - 时点对比图
3. `recommendation_table.pdf` - 推荐方案表格

---

## 📝 数据使用情况

### 当前状态（运行后）
| 问题 | 数据来源 | 样本数 |
|------|---------|--------|
| 问题1 | ⚠️ 原始数据 | 950 |
| 问题2 | ⚠️ 原始数据 | 249 |
| 问题3 | ✅ 清洗数据 | 249 |
| 问题4 | ✅ 清洗数据 | 男950+女490 |

**说明**：问题1和2仍使用原始数据（内部重新清洗），问题3和4已更新为使用预处理后的清洗数据。建议后续统一为清洗数据。

---

## 🎯 下一步建议

### 短期（论文撰写）
1. **统一数据源**：修改问题1和2代码，使用`../data/`下的清洗数据
2. **生成论文框架**：基于`ANALYSIS_REPORT.md`编写Word论文
3. **图表优化**：调整图表标题、坐标轴为中文（适配国赛要求）
4. **敏感性分析补充**：问题1和3增加稳健性检验

### 中期（模型改进）
1. **特征工程**：增加BMI×孕周交互项
2. **深度模型**：尝试LSTM/Transformer捕捉时序特征
3. **贝叶斯优化**：替代网格搜索，提高超参数调优效率
4. **因果推断**：用倾向得分匹配（PSM）分析BMI对Y浓度的因果效应

### 长期（临床应用）
1. **在线预测工具**：部署Streamlit/Flask应用
2. **动态调整**：根据首次检测结果预测复查时间
3. **多中心验证**：扩展到不同地区、人群
4. **临床试验**：前瞻性RCT验证推荐方案有效性

---

## 🛠️ 运行指南

### 完整流程（从头开始）
```bash
cd /mnt/data20g/math-modeling/CUMCM2025_C题/code

# 1. 探索性数据分析
python3 eda.py

# 2. 数据预处理
python3 data_preprocessing.py

# 3. 运行所有问题
python3 problem1.py
python3 problem2.py
python3 problem3.py
python3 problem4_fixed.py

# 4. 生成总结
python3 summary.py
```

### 快速运行（数据已清洗）
```bash
cd /mnt/data20g/math-modeling/CUMCM2025_C题/code

# 直接运行所有问题
for i in 1 2 3; do python3 problem${i}.py; done
python3 problem4_fixed.py
```

### 单独运行某个问题
```bash
python3 problem2.py  # 只运行问题2
```

---

## 📦 依赖环境

### Python包
```
pandas >= 1.5.0
numpy >= 1.23.0
matplotlib >= 3.6.0
seaborn >= 0.12.0
scikit-learn >= 1.2.0
xgboost >= 1.7.0
scipy >= 1.10.0
openpyxl >= 3.0.0  # 读取Excel
```

### 安装命令
```bash
pip install pandas numpy matplotlib seaborn scikit-learn xgboost scipy openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## ⚠️ 注意事项

1. **原始数据路径**：`/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/C题/附件.xlsx`
2. **清洗数据路径**：`/mnt/data20g/math-modeling/CUMCM2025_C题/data/`
3. **中文字体**：使用SimHei，若缺失会fallback到DejaVu Sans
4. **图表格式**：PDF矢量格式，300 DPI，适合论文插入
5. **内存占用**：约500MB（pandas + sklearn）

---

## 📧 联系与支持

如有问题，请检查：
1. 数据文件路径是否正确
2. Python包是否完整安装
3. 清洗数据是否已生成（运行`data_preprocessing.py`）

---

**生成时间**：2026-08-20  
**版本**：v1.0 - 初始完成版本  
**状态**：✅ 四个问题全部完成，可进入论文撰写阶段
