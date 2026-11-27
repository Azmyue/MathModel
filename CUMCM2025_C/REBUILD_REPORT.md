# 四问重做交付报告（科学版）
## 总原则
- 不虚报最优；指标与任务匹配
- 问题1避免孕周泄漏；问题3不以点预测R²硬刚
- 问题2统一K-means口径；问题4删除错误覆盖率

## 问题1 人级达标概率
- 主时点: **20.0 周**
- GBC: AUC=0.710, ACC=0.875, majority=0.898, n=255, pos=0.898
- Logit: AUC=0.556, ACC=0.635, majority=0.898
- 结论: 区分度中等偏好，可用于辅助分层
- 全时点结果见 `results/problem1/rebuild.json`

## 问题2 统一分组与时点
- K=3（轮廓系数候选最优K=2, sil={2: 0.5858310968937497, 3: 0.5715399871888862, 4: 0.5390600334282228, 5: 0.5321890369594674, 6: 0.538072859298459}）
- 组1: n=122, BMI[20.7,31.5], t95=21.0, rate=96.7%, feasible95=True
- 组2: n=96, BMI[31.6,35.3], t95=19.5, rate=95.8%, feasible95=True
- 组3: n=31, BMI[35.7,43.7], t95=24.0, rate=96.8%, feasible95=True
  - 复查策略: 首检21.0w(90.3%) + 复查24.0w(96.8%)

## 问题3 概率/分位数交付
- 点预测RF: R²=-0.114, MAE=2.20周（如实差）
- 分位数pinball: {'0.5': {'mae_to_quantile_pred': 1.8655688966655843, 'pinball': 0.9327844483327922}, '0.9': {'mae_to_quantile_pred': 4.17824973057371, 'pinball': 0.7707308772092537}}
- 分时点logistic: {'16': 0.531, '20': 0.578}
- 主图: `figures/problem3/rebuild_prob_curves.pdf`

## 问题4 女胎方案
- 推荐 Δ=1.5 周（并给 0.5/1.0/1.5/2.0 敏感性）
- 已删除错误覆盖率指标
- 组1: 男21.0w → 女19.5w （女胎该组n=79）
- 组2: 男19.5w → 女18.0w （女胎该组n=50）
- 组3: 男21.0w → 女19.5w （女胎该组n=16）

## 文件
- results/problem1/rebuild.json
- results/problem2/rebuild.json
- results/problem3/rebuild.json
- results/problem4/rebuild.json
- results/REBUILD_SUMMARY.json
- data/person_compliance_grouped.csv
