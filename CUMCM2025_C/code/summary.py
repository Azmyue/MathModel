"""
数据预处理总结和下一步方案

根据EDA和预处理结果：

## 数据质量
✓ 男胎：1082 → 950 行（87.8%保留率）
✓ 女胎：605 → 490 行（81.0%保留率）
✓ 异常值：仅8条（0.84%），已标记但保留

## 关键发现
1. Y染色体浓度：均值0.077，范围0.01-0.23
2. 达标孕妇（Y≥4%）：249人 / 260人（95.8%）
3. 孕周分布：11-28周，集中在13-20周
4. BMI分布：20.7-46.9，均值32.3（超重）

## 已完成
- [x] EDA探索性分析
- [x] 数据清洗和特征工程
- [x] 问题1：相关性分析 ✓
- [x] 问题2：BMI分组优化 ✓
- [x] 问题3：多因素预测 ✓（需修复）
- [ ] 问题4：女胎方案设计（待修复）

## 下一步
1. 修复问题4（女胎数据无Y染色体列）
2. 生成完整分析报告
3. 编写论文框架
"""

print(__doc__)

# 列出已生成的结果文件
import os

print("\n" + "="*80)
print("已生成的分析结果")
print("="*80)

results_dir = '../results'
figures_dir = '../figures'

for problem in ['problem1', 'problem2', 'problem3', 'problem4']:
    print(f"\n{problem.upper()}:")
    
    prob_results = os.path.join(results_dir, problem)
    prob_figures = os.path.join(figures_dir, problem)
    
    if os.path.exists(prob_results):
        files = os.listdir(prob_results)
        if files:
            print("  结果文件：")
            for f in sorted(files):
                print(f"    - {f}")
        else:
            print("  结果文件：（无）")
    
    if os.path.exists(prob_figures):
        files = os.listdir(prob_figures)
        if files:
            print("  图表文件：")
            for f in sorted(files):
                print(f"    - {f}")
        else:
            print("  图表文件：（无）")

print("\n" + "="*80)
