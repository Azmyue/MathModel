# 相关性建模

当题面要求"考虑作物间替代性/互补性"、"销量与价格相关"时，需要建模相关性。

## 三种建模方式

| 方法 | 适用场景 | 可解释性 | 计算成本 |
|---|---|---|---|
| 协方差矩阵约束 | 相关性线性、正态分布 | 高（相关系数一目了然）| 低（二次规划）|
| Copula 联合分布 | 复杂尾部依赖、非正态 | 中（需要解释 Copula 参数）| 高（蒙特卡洛采样）|
| 需求函数 + 替代弹性 | 经济学场景（价格–需求）| 高（弹性有经济学意义）| 低（回归估计）|

**国赛 C 类题推荐：** 方法 1 或 3（可解释性强）。

## 方法 1：协方差矩阵约束

### 估计协方差矩阵

**从历史数据估计：**

假设有 $n$ 种作物，$T$ 期历史数据（例如 2020–2023 年，$T=4$）。

每期观测到收益向量 $\mathbf{r}_t = (r_{1t}, r_{2t}, \ldots, r_{nt})^T$。

**样本协方差矩阵：**
$$
\Sigma = \frac{1}{T-1} \sum_{t=1}^T (\mathbf{r}_t - \bar{\mathbf{r}})(\mathbf{r}_t - \bar{\mathbf{r}})^T
$$

其中 $\bar{\mathbf{r}} = \frac{1}{T} \sum_{t=1}^T \mathbf{r}_t$。

**相关系数矩阵：**
$$
\rho_{ij} = \frac{\Sigma_{ij}}{\sqrt{\Sigma_{ii} \Sigma_{jj}}}
$$

**Python 代码：**

```python
import pandas as pd
import numpy as np

# 读历史数据（每行一期，每列一种作物的收益）
df = pd.read_excel('历史收益.xlsx')
returns = df[['黄豆收益', '水稻收益', '西红柿收益']].values  # T × n 矩阵

# 计算协方差矩阵
cov_matrix = np.cov(returns, rowvar=False)  # n × n

# 计算相关系数矩阵
corr_matrix = np.corrcoef(returns, rowvar=False)
print(corr_matrix)
```

### 优化问题中加入方差约束

**Markowitz 均值–方差模型：**

决策变量 $\mathbf{w} = (w_1, w_2, \ldots, w_n)^T$（各作物种植面积占比）。

$$
\begin{align}
\max \quad & \mathbf{\mu}^T \mathbf{w} - \lambda \mathbf{w}^T \Sigma \mathbf{w} \\
\text{s.t.} \quad & \sum_{i=1}^n w_i = 1 \\
& w_i \ge 0
\end{align}
$$

其中 $\mathbf{\mu} = (\mu_1, \mu_2, \ldots, \mu_n)^T$ 是期望收益向量，$\lambda$ 是风险厌恶系数。

**或者用方差约束：**

$$
\begin{align}
\max \quad & \mathbf{\mu}^T \mathbf{w} \\
\text{s.t.} \quad & \mathbf{w}^T \Sigma \mathbf{w} \le V_{\max} \\
& \sum_{i=1}^n w_i = 1 \\
& w_i \ge 0
\end{align}
$$

**Python 代码（cvxpy）：**

```python
import cvxpy as cp

# 决策变量
w = cp.Variable(n)

# 目标函数：最大化期望收益
objective = cp.Maximize(mu @ w)

# 约束
constraints = [
    w >= 0,
    cp.sum(w) == 1,
    cp.quad_form(w, cov_matrix) <= V_max  # 方差约束
]

prob = cp.Problem(objective, constraints)
prob.solve()
print(f'最优组合: {w.value}')
```

### 对比分析（问题 2 vs 问题 3）

**问题 2（独立假设）：** 方差是 $\sum_i \sigma_i^2 w_i^2$

**问题 3（考虑相关性）：** 方差是 $\mathbf{w}^T \Sigma \mathbf{w} = \sum_i \sum_j w_i w_j \Sigma_{ij}$

**对比表：**

| 方案 | 期望收益（万元）| 标准差（万元）| 夏普比率 | 相对问题 2 方差降低（%）|
|---|---:|---:|---:|---:|
| 问题 2（独立）| 2156 | 187 | 1.15 | — |
| 问题 3（相关性）| 2143 | 164 | 1.31 | 12.3 |

**判定句：** 考虑作物间负相关（黄豆和水稻相关系数 -0.3）后，通过分散化降低方差 12.3%，夏普比率从 1.15 提升到 1.31，组合更稳健。

## 方法 2：Copula 联合分布

**何时用：** 边际分布不是正态、需要捕捉尾部依赖（极端情景相关性）。

**步骤：**

1. **估计边际分布**：每个作物的收益分布 $F_i(x)$（可以是正态、对数正态、t 分布）
2. **估计 Copula 参数**：用历史数据拟合 Gaussian Copula 或 t-Copula
3. **联合采样**：从 Copula 生成相关的均匀分布 $U_1, U_2, \ldots, U_n$，再通过 $X_i = F_i^{-1}(U_i)$ 转换为原变量

**Python 代码（copulae 库）：**

```python
from copulae import GaussianCopula
import numpy as np

# 历史数据（T × n）
data = np.array([[...], [...], ...])  # 每行一期，每列一种作物

# 拟合 Gaussian Copula
copula = GaussianCopula(dim=n)
copula.fit(data)

# 采样
samples = copula.random(1000)  # 生成 1000 个情景

# 转换为原变量（假设边际分布是正态）
from scipy.stats import norm
X = norm.ppf(samples, loc=mu, scale=sigma)
```

**对比分析：**

| 方法 | 极端情景（收益 < 5% 分位）出现次数 | 计算时间（s）|
|---|---:|---:|
| 独立采样 | 23 | 1.2 |
| 协方差矩阵 | 18 | 1.5 |
| t-Copula | 15 | 12.8 |

**判定句：** t-Copula 捕捉到尾部依赖（两种作物同时减产的概率更高），极端情景减少到 15 次，但计算成本增加 10 倍。

## 方法 3：需求函数 + 替代弹性

**何时用：** 题面明确提到"作物间替代性"、"销量与价格相关"。

### 替代弹性定义

**交叉价格弹性：**
$$
\epsilon_{ij} = \frac{\partial Q_i / Q_i}{\partial P_j / P_j} = \frac{\partial \ln Q_i}{\partial \ln P_j}
$$

**意义：**
- $\epsilon_{ij} > 0$：替代品（黄豆价格涨 → 黑豆需求涨）
- $\epsilon_{ij} < 0$：互补品（化肥价格涨 → 作物需求降）
- $\epsilon_{ij} = 0$：无关

### 从历史数据估计弹性

**对数线性回归：**

$$
\ln Q_{it} = \alpha_i + \sum_{j=1}^n \epsilon_{ij} \ln P_{jt} + \varepsilon_{it}
$$

**Python 代码：**

```python
import statsmodels.api as sm
import numpy as np

# 历史数据（T 期）
df = pd.DataFrame({
    'ln_Q_黄豆': np.log(黄豆销量),
    'ln_P_黄豆': np.log(黄豆价格),
    'ln_P_黑豆': np.log(黑豆价格),
    'ln_P_水稻': np.log(水稻价格)
})

# 回归
X = df[['ln_P_黄豆', 'ln_P_黑豆', 'ln_P_水稻']]
X = sm.add_constant(X)
y = df['ln_Q_黄豆']

model = sm.OLS(y, X).fit()
print(model.summary())
print(f'替代弹性（黑豆）: {model.params["ln_P_黑豆"]:.3f}')
```

### 优化问题中加入需求函数

**原始需求（无替代）：**
$$
Q_i = D_i
$$

**考虑替代性后：**
$$
Q_i = D_{i0} \prod_{j=1}^n \left( \frac{P_j}{P_{j0}} \right)^{\epsilon_{ij}}
$$

取对数线性化：
$$
\ln Q_i = \ln D_{i0} + \sum_{j=1}^n \epsilon_{ij} (\ln P_j - \ln P_{j0})
$$

如果价格 $P_j$ 是决策变量，这是非线性的，需要：
- **方案 1：** 固定价格，需求变成常数
- **方案 2：** 分段线性化（离散化价格）
- **方案 3：** 用一阶泰勒展开近似

**对比分析：**

| 方案 | 期望收益（万元）| 黄豆种植面积（亩）| 黑豆种植面积（亩）|
|---|---:|---:|---:|
| 无替代性 | 2156 | 287 | 134 |
| 考虑替代性（$\epsilon = 0.3$）| 2189 | 312 | 156 |

**判定句：** 考虑黄豆–黑豆替代性（弹性 0.3）后，当黄豆价格高时，部分需求转向黑豆，最优方案增加黑豆种植面积 22 亩，总收益提升 1.5%。

## 选哪种方法

| 题面线索 | 推荐方法 |
|---|---|
| "考虑相关性"、"不确定性相关" | 协方差矩阵 |
| "替代性"、"互补性"、"价格影响需求" | 替代弹性 |
| "极端情景下联动风险"、"尾部依赖" | Copula |
| "通过模拟数据求解" | 协方差矩阵（可解释）|

**国赛 C 类禁止：** 只报 Copula 名字不解释参数、只写"考虑了相关性"不给相关系数矩阵。

## 对照（案例）

- **种植策略（2024 C）：** 协方差矩阵 + 替代弹性矩阵
- **信贷（2020 C）：** 特征间相关性（不是时间序列相关）
- **奥运奖牌（2025 美赛 C）：** Tobit 模型 + Sobol 敏感度（不是相关性建模）

## 下一步

相关性建模后：
1. **对比分析**：问题 2（独立）vs 问题 3（相关），必须有对比表
2. **可视化**：画相关系数热图（heatmap）、有效前沿（efficient frontier）
3. **判定句**：相关性如何影响决策（方差降低多少、组合结构如何变化）
