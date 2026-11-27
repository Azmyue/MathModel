# 约束线性化技巧

优化问题求解器（Gurobi / CPLEX / PuLP）只能处理线性约束和目标函数。非线性约束需要线性化。

## 1. 示性函数 $\mathbb{1}(x > 0)$ → 0-1 变量 + 大 M 法

**原问题：**
$$
y = \mathbb{1}(x > 0) = \begin{cases} 1 & \text{if } x > 0 \\ 0 & \text{otherwise} \end{cases}
$$

**线性化：**

引入 0-1 变量 $z \in \{0, 1\}$ 和大常数 $M$（远大于 $x$ 的上界）：

$$
\begin{align}
x &\le M z \\
x &\ge \epsilon (2z - 1) \\
z &\in \{0, 1\}
\end{align}
$$

其中 $\epsilon$ 是小正数（例如 0.001）。

**效果：**
- 当 $x > 0$ 时，第二个约束强制 $z = 1$
- 当 $x \le 0$ 时，第一个约束允许 $z = 0$

**M 怎么选：**
- $M$ 必须 $\ge$ $x$ 的上界（例如种植面积 $\le 1201$ 亩，取 $M = 1500$）
- $M$ 不能太大（会导致数值不稳定），一般取上界的 1.5–2 倍

**例子（3 年不重茬）：**

原约束：在 $t, t+1, t+2$ 三年内，地块 $i$ 种作物 $j$ 的次数 $\le 1$。

$$
\sum_{\tau=t}^{t+2} \mathbb{1}(x_{ij\tau} > 0) \le 1
$$

线性化：
$$
\begin{align}
x_{ij\tau} &\le M z_{ij\tau}, \quad \forall \tau \in \{t, t+1, t+2\} \\
\sum_{\tau=t}^{t+2} z_{ij\tau} &\le 1 \\
z_{ij\tau} &\in \{0, 1\}
\end{align}
$$

## 2. 绝对值 $|x|$ → 辅助变量

**原问题：**
$$
\min |x|
$$

**线性化：**

引入辅助变量 $y \ge 0$：

$$
\begin{align}
\min \quad & y \\
\text{s.t.} \quad & y \ge x \\
& y \ge -x
\end{align}
$$

**效果：** $y$ 必须同时 $\ge x$ 和 $\ge -x$，即 $y \ge |x|$。目标函数 $\min y$ 会让 $y$ 取到 $|x|$。

**例子（最小化调头偏差）：**

$$
\min \sum_{i} |x_i - x_i^{\text{target}}|
$$

线性化：
$$
\begin{align}
\min \quad & \sum_i y_i \\
\text{s.t.} \quad & y_i \ge x_i - x_i^{\text{target}} \\
& y_i \ge x_i^{\text{target}} - x_i \\
& y_i \ge 0
\end{align}
$$

## 3. $\min(a, b)$ / $\max(a, b)$ → 辅助变量

### $\min(a, b)$

**原问题：**
$$
y = \min(a, b)
$$

**线性化：**

$$
\begin{align}
y &\le a \\
y &\le b
\end{align}
$$

如果目标函数是 $\max y$，则 $y$ 会取到 $\min(a, b)$。

**例子（销售量受预期上限约束）：**

$$
\text{收益} = \min(\text{产量}, \text{预期销售量}) \times \text{价格}
$$

设 $Q = \min(\text{产量}, D)$，线性化：
$$
\begin{align}
Q &\le \text{产量} \\
Q &\le D
\end{align}
$$

目标函数 $\max Q \times P$ 会让 $Q$ 取到 $\min(\text{产量}, D)$。

### $\max(a, b)$

**原问题：**
$$
y = \max(a, b)
$$

**线性化：**

引入 0-1 变量 $z$：

$$
\begin{align}
y &\ge a \\
y &\ge b \\
y &\le a + M(1 - z) \\
y &\le b + Mz \\
z &\in \{0, 1\}
\end{align}
$$

## 4. 分段线性函数 → SOS2

**原问题：**

$$
y = f(x) = \begin{cases}
2x & \text{if } x \le 10 \\
20 + 1.5(x - 10) & \text{if } 10 < x \le 20 \\
35 + 1(x - 20) & \text{if } x > 20
\end{cases}
$$

**线性化（SOS2 方法）：**

定义断点 $x_1 = 0, x_2 = 10, x_3 = 20, x_4 = 30$，对应函数值 $y_1 = 0, y_2 = 20, y_3 = 35, y_4 = 45$。

引入权重 $\lambda_i \ge 0$：

$$
\begin{align}
x &= \sum_{i=1}^4 \lambda_i x_i \\
y &= \sum_{i=1}^4 \lambda_i y_i \\
\sum_{i=1}^4 \lambda_i &= 1 \\
\lambda_i &\ge 0, \quad \text{SOS2}(\lambda_1, \lambda_2, \lambda_3, \lambda_4)
\end{align}
$$

**SOS2 约束：** 至多 2 个相邻的 $\lambda_i$ 可以非零（例如 $\lambda_2, \lambda_3$）。

Gurobi / CPLEX 支持 SOS2 类型，直接声明即可。

## 5. 乘积 $xy$（双线性） → McCormick 松弛

**原问题：**
$$
z = xy, \quad x \in [x_L, x_U], \quad y \in [y_L, y_U]
$$

**线性化（McCormick 包络）：**

$$
\begin{align}
z &\ge x_L y + y_L x - x_L y_L \\
z &\ge x_U y + y_U x - x_U y_U \\
z &\le x_L y + y_U x - x_L y_U \\
z &\le x_U y + y_L x - x_U y_L
\end{align}
$$

**效果：** 这 4 个不等式围成的凸包包含 $z = xy$ 的可行域。

**注意：** 这是松弛（relaxation），不是精确线性化。只有当 $x$ 或 $y$ 之一是常数时，才退化为精确。

**例子（价格×需求）：**

如果价格 $P$ 是决策变量，需求 $Q$ 也是决策变量，收益 $R = PQ$ 是双线性的。

- **方案 1：** 固定价格 $P$，需求 $Q$ 变成线性（需求函数 $Q = a - bP$）
- **方案 2：** 引入辅助变量 $R$，用 McCormick 松弛约束

## 6. 逻辑约束 → 0-1 变量

### 「如果 A 则 B」

**原问题：**
$$
x > 0 \implies y \le 5
$$

**线性化：**

引入 0-1 变量 $z$：

$$
\begin{align}
x &\le Mz \\
y &\le 5 + M(1 - z) \\
z &\in \{0, 1\}
\end{align}
$$

**效果：**
- 当 $z = 1$（$x > 0$）时，$y \le 5$
- 当 $z = 0$（$x \le 0$）时，$y$ 无约束

### 「A 或 B」

**原问题：**
$$
x \le 5 \quad \text{OR} \quad x \ge 10
$$

**线性化：**

引入 0-1 变量 $z$：

$$
\begin{align}
x &\le 5 + M z \\
x &\ge 10 - M(1 - z) \\
z &\in \{0, 1\}
\end{align}
$$

## 工具选择

| 求解器 | 支持功能 | 适用场景 |
|---|---|---|
| Gurobi / CPLEX | 0-1 变量、SOS2、指示约束（indicator）| 商业场景、大规模问题 |
| PuLP（Python）| 0-1 变量、调用 GLPK/CBC/Gurobi 后端 | 学生免费、中小规模 |
| OR-Tools（Google）| 0-1 变量、约束规划 | 组合优化、调度 |

**国赛/美赛推荐：** PuLP（免费）或 Gurobi 学术版（需注册）。

## 例子代码（Python PuLP）

```python
from pulp import LpProblem, LpVariable, LpMaximize, lpSum, LpBinary

# 创建问题
prob = LpProblem("种植策略", LpMaximize)

# 决策变量
x = {}  # x[i,j,t] = 地块 i 种作物 j 在年 t 的面积
z = {}  # z[i,j,t] = 是否种植（0-1 变量）

for i in range(54):
    for j in range(41):
        for t in range(2024, 2031):
            x[i,j,t] = LpVariable(f"x_{i}_{j}_{t}", lowBound=0)
            z[i,j,t] = LpVariable(f"z_{i}_{j}_{t}", cat=LpBinary)

# 示性函数线性化：x[i,j,t] > 0 <=> z[i,j,t] = 1
M = 1500  # 大 M（面积上界）
for i in range(54):
    for j in range(41):
        for t in range(2024, 2031):
            prob += x[i,j,t] <= M * z[i,j,t]

# 3 年不重茬约束
for i in range(54):
    for j in range(41):
        if j not in 豆类:  # 豆类可连续种植
            for t in range(2024, 2029):  # 2024-2028，检查 t, t+1, t+2
                prob += lpSum(z[i,j,tau] for tau in range(t, min(t+3, 2031))) <= 1

# 求解
prob.solve()
```

## 对照（案例）

- **RGV（2018 B）：** 0-1 指派变量（RGV 是否服务该 CNC）
- **种植策略（2024 C）：** 示性函数线性化（3 年不重茬）
- **生产决策（2024 B）：** 0-1 决策变量（是否检测、是否拆解）

## 下一步

约束线性化后：
1. **检查 M 的选择**：太小 → 约束错误，太大 → 数值不稳定
2. **检查 0-1 变量数量**：太多（> 10000）→ 求解慢，考虑启发式
3. **检查目标函数**：是否也需要线性化（例如双线性项 $xy$）
