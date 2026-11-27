# 按年-题的论文编写模式（从优秀论文提炼）
> 每题挑 1 篇可提取正文的 PDF，总结「怎么写」而不是复述赛题。扫描版/空文本会标注 **未提取**。
> 数据来源：`raw/papers/cumcm/`、`raw/papers/mcm-icm/`

## 国赛（CUMCM）
| 年-题 | 源 PDF | 页数 | 关键词/模型标签 | 章节骨架 |
|---|---|---:|---|---|
| 2018-B | `2018-cumcm-B-rgv-excellent.pdf` | 29 | 状态图模型 多阶段决策模型 非线性优化模型 RGV 最优调度 | 一、 问题背景与重述 → 二、 模型的假设 → 三、 符号约定 → 四、 问题分析 → 五、 模型的建立与分析 → 六、 模型的评价与改进 |
| 2021-A | `2021-cumcm-A-fast-telescope-paper.pdf` | 40 | 加权评分法 优化指标 逐步求精 | 一、 问题重述 → 二、 符号说明表 → 三、 问题 1— |
| 2021-B | `2021-cumcm-B-olefin-coupling-paper.pdf` | 34 | 多元逐步回归  C4 烯烃收率  循环遍历法  主成分分析  正交试验 | 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解 |
| 2021-C | `2021-cumcm-C-material-ordering-paper.pdf` | 22 | 原材料订购  蒙特卡洛模拟  规划模型  Topsis 评价法 | 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 问题一的模型建立与求解 |
| 2022-A | `2022-cumcm-A-wave-energy-paper.pdf` | 24 | 微分方程模型；龙格-库塔法；单目标优化；变步长搜索；灵敏性分析 | 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解 |
| 2022-B | `2022-cumcm-B-uav-positioning-paper.pdf` | 30 | 三角定位模型 最小二乘法 贪婪算法 计算机仿真 | 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解 |
| 2022-C | `2022-cumcm-C-ancient-glass-paper.pdf` | 41 | — | （目录弱） |
| 2023-A | `2023-cumcm-A-heliostat-paper.pdf` | 25 | 地平坐标系；旋转矩阵；优化目标；EB 布局；遗传算法 | 一、问题重述 → 二、模型假设 → 三、问题分析 → 四、符号说明 → 五、模型的建立与求解 |
| 2023-B | `2023-cumcm-B-multibeam-paper.pdf` | 40 | 覆盖宽度  穷举  几何求解  粒子群算法 | 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 |
| 2023-C | `2023-cumcm-C-vegetable-paper.pdf` | 16 | 自动定价与补货决策，数据分析，数学建模 | 二、三和四，要求根据给出的一定时间段内的销售数 |
| 2024-A | `2024-cumcm-A-bench-dragon-paper.pdf` | 16 | 等距螺线；改进欧拉算法；碰撞约束模型；二分区间搜索算法；遍历搜索 | 一、 问题重述 → 二、  问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解 |
| 2024-B | `2024-cumcm-B-production-paper.pdf` | 24 | 抽样检测，决策问题，遍历求解，模拟退火 | 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型建立与求解 |
| 2024-C | `2024-cumcm-C-planting-paper.pdf` | 18 | 混合整数线性规划 种植策略 聚类分析 Spearman 相关系数 鲁棒优化模 | 一、 问题重述 → 二、 问题分析 → 三、 模型的假设 → 四、 符号说明 → 五、 数据处理和可视化分析 → 六、 问题一模型建立与求解 |
| 2025-B | `2025-cumcm-B-sic-epitaxy-paper.pdf` | 105 | 双光束干涉模型；Cauchy 方程；峰谷检测；传输矩阵 TMM | 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 问题一模型的建立与求解 → 六、 问题二模型的建立与求解 |

### 国赛逐题写作要点

#### 2018-B
- **源文件：** `2018-cumcm-B-rgv-excellent.pdf`（29 页）
- **关键词写法：** 状态图模型 多阶段决策模型 非线性优化模型 RGV 最优调度
- **章节顺序：** 一、 问题背景与重述 → 二、 模型的假设 → 三、 符号约定 → 四、 问题分析 → 五、 模型的建立与分析 → 六、 模型的评价与改进 → 一、二紧邻是系统高效率的指导原则，我们修改状
- **摘要写法摘录（清洗后）：** 本文对智能加工系统中 RGV 的动态调度优化问题进行研究。 针对任务一，我们首先对系统进行分析，给出了几个重要定义和优化指导原则，例 如 RGV 工作循环定义、系统效率均衡原则、CNC 满载工作上限等。同时，给出了相关 分析和证明，包括在一定条件下的 RGV 循环的最短用时证明，系统最优上限的证明等。 这些理论为我们建立最优化模型和模型评估指标提供了依据。 对于情景一， 我们对原有模型进行转化， 将其转化为时间维度上的多队列任务调度 优化模型，并基于事件对时间进行离散化，为减少迭代步数，根据划分结果构建最优状 态转移图模型， 利用状态向量和状态转移矩阵完成系统工作的模拟和决策优化。 考虑到 求解该优化问题计算开销较大， 采用多阶段决策模型进行求解， 即将最优状态转移图模 型中的优化原则结合已明确的优化准则构建各个阶段的决策方案，从而完成问题的求 解，得到在 8 个小时内三组参数下系统可产生最大熟料数量分别为 382、359、391；经 检验，在求解效率和求解质量上都达到了很好的效果。 对于情景二，我们分析了两类 CNC 在系统中共存时产生的复杂约束情况，结合系 统效率均衡对应系统整体较…
- **写法共性（B 开放/调度）：** 先规则/基线 → 再优化或仿真；摘要必须给多组参数下的对照数字。
- **摘要句式：** 情景一/二/三分别报最优产量或成本，最后写评价指标。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2021-A
- **源文件：** `2021-cumcm-A-fast-telescope-paper.pdf`（40 页）
- **关键词写法：** 加权评分法 优化指标 逐步求精
- **章节顺序：** 一、 问题重述 → 二、 符号说明表 → 三、 问题 1—
- **摘要写法摘录（清洗后）：** 500 米口径球面射电望远镜“FAST”有特殊的使用功能， 由主索节点构成的主动反 射面主要分为两个状态——基准态（球面） 、工作态（近似旋转抛物面） 。 “FAST”在工 作中，支撑其结构的控制众多，而本论文主要研究其主动反射面的形状调节策略。 问题 1 是一个优化问题——在考虑反射面板调节因素（促动器径向伸缩范围为- 0.6～+0.6 米） 的情况下， 满足约束的理想抛物面可能不唯一， 需要制定合理的优化指标 择优选取。 “FAST”主索网受下拉索-促动器结构施加的位移影响实现由基准球面到工 作抛物面的变形， 该位移沿径向且存在严格的运动范围限制， 因此变位时促动器的运动 行程是判定理想抛物面优劣的指标之一；此外，对于一个理想抛物面更重要的是，获得 天体电磁波经反射面反射后的最佳接收效果。综上两点，我们定义了三项优化指标（1. 促动器的总行程 2. 工作抛物面与基准球面之间的距离幅值 3. 工作抛物面的相对反射有 效值） ，结合逐步求精算法，在满足反射面板调节约束的抛物面中择优，确定理想抛物 面方程为：(x + y)2 = 560.84(z + 300.81)。 问题 2 是问题 …
- **写法共性（A 物理/工程）：** 先机理方程/几何对象 → 再数值求解 → 最后优化；关键词里常出现微分方程/几何/搜索算法。
- **摘要句式：** 「针对问题一，建立…；通过…求解，得到…（单位）」分层报数。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2021-B
- **源文件：** `2021-cumcm-B-olefin-coupling-paper.pdf`（34 页）
- **关键词写法：** 多元逐步回归  C4 烯烃收率  循环遍历法  主成分分析  正交试验
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解
- **写法共性（B 开放/调度）：** 先规则/基线 → 再优化或仿真；摘要必须给多组参数下的对照数字。
- **摘要句式：** 情景一/二/三分别报最优产量或成本，最后写评价指标。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2021-C
- **源文件：** `2021-cumcm-C-material-ordering-paper.pdf`（22 页）
- **关键词写法：** 原材料订购  蒙特卡洛模拟  规划模型  Topsis 评价法
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 问题一的模型建立与求解
- **写法共性（C 数据）：** 数据处理专节（可视化/相关/聚类）往往独立成章；特征先于模型名。
- **摘要句式：** 先报预处理结论，再报规划/预测结果，强调可决策输出（表/方案）。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2022-A
- **源文件：** `2022-cumcm-A-wave-energy-paper.pdf`（24 页）
- **关键词写法：** 微分方程模型；龙格-库塔法；单目标优化；变步长搜索；灵敏性分析
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解
- **摘要写法摘录（清洗后）：** 波浪能的转化具有极为广阔的应用前景，而提高波浪能装置的能量转换效率对波 浪能的大规模使用有着重要的意义。 本文针对波浪能转换装置的运动状态和参数设置， 通过建立微分方程模型，实现了对于其运动状态的拟合以及功率最优化的求解。 针对问题一，考虑浮子在波浪中只做垂荡运动，对装置整体和振子分别进行竖直 方向的动力学分析， 结合牛顿运动定律， 构建了浮子与振子的二阶常微分方程模型。基 于阻力系数为常数与变量的情况，分别使用四阶龙格-库塔法进行求解，得到浮子和振 子的垂荡位移与速度的曲线图， 并将所求结果存放在result1-1.xlsx 和 result1-2.xlsx 中。 针对问题二，在运动达到稳定状态后，选取一定时长，构建平均输出功率的表达 式， 并以其为目标函数， 分别建立单参数和双参数的单目标优化模型。 对于以阻尼系数 为单参数的优化模型，使用 变步长策略的搜索遍历算法进行求解。对于以比例系数与 幂参数为双参数的优化模型，采用变步长搜索算法得到初始解，然后采用模拟退火算 法进行解的优化，以提高求解的速度和精度。最终得到最优阻尼系数为 37409 𝒌𝒈/𝒔， 且相应的最大输出功率为 22…
- **写法共性（A 物理/工程）：** 先机理方程/几何对象 → 再数值求解 → 最后优化；关键词里常出现微分方程/几何/搜索算法。
- **摘要句式：** 「针对问题一，建立…；通过…求解，得到…（单位）」分层报数。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2022-B
- **源文件：** `2022-cumcm-B-uav-positioning-paper.pdf`（30 页）
- **关键词写法：** 三角定位模型 最小二乘法 贪婪算法 计算机仿真
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解
- **写法共性（B 开放/调度）：** 先规则/基线 → 再优化或仿真；摘要必须给多组参数下的对照数字。
- **摘要句式：** 情景一/二/三分别报最优产量或成本，最后写评价指标。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2022-C
- **源文件：** `2022-cumcm-C-ancient-glass-paper.pdf`（41 页）
- **写法共性（C 数据）：** 数据处理专节（可视化/相关/聚类）往往独立成章；特征先于模型名。
- **摘要句式：** 先报预处理结论，再报规划/预测结果，强调可决策输出（表/方案）。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2023-A
- **源文件：** `2023-cumcm-A-heliostat-paper.pdf`（25 页）
- **关键词写法：** 地平坐标系；旋转矩阵；优化目标；EB 布局；遗传算法
- **章节顺序：** 一、问题重述 → 二、模型假设 → 三、问题分析 → 四、符号说明 → 五、模型的建立与求解
- **摘要写法摘录（清洗后）：** 随着科技的发展和能源的改革，塔式太阳能热发电系统以其比其它能源系统 更多的优势受到了各个国家的重视和大力发展。本文针对塔式太阳能热发电系统 中太阳能入射到定日镜并反射到接收器这一过程中定日镜场的利用效率以及对 影响其效率的各种因素进行了分析，对如何通过定日镜场的控制策略来提高系统 效率进行了具体的研究。 针对问题一，求定日镜的光学效率的难点在于阴影遮挡效率和余弦效率。第 一步求阴影遮挡效率：首先建立地平坐标系中，将太阳与坐标系原点之间的连线 与地平面之间的夹角称为太阳高度角。将太阳与坐标系原点之间的连线在基础平 面上的投影与 Y 轴正向之间的夹角称为太阳方位角。然后以任意一个镜面建立镜 面坐标系，借助旋转矩阵，此时光线在每个坐标系的值均可求出来，最后利用软 件 Matlab 计算出每月 21 日的平均阴影遮挡效率。第二步求余弦效率：同样是建 立坐标系，采用几何向量法，将余弦效率的公式转换成向量之间的计算，结合地 皮坐标系中的向量求得平均余弦效率。第三步根据题目给定公式利用 Matlab 计 算出年平均光学效率、年平均输出热功率以及单位镜面面积年平均输出热功率， 分别为 80％、81％、…
- **写法共性（A 物理/工程）：** 先机理方程/几何对象 → 再数值求解 → 最后优化；关键词里常出现微分方程/几何/搜索算法。
- **摘要句式：** 「针对问题一，建立…；通过…求解，得到…（单位）」分层报数。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2023-B
- **源文件：** `2023-cumcm-B-multibeam-paper.pdf`（40 页）
- **关键词写法：** 覆盖宽度  穷举  几何求解  粒子群算法
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明
- **写法共性（B 开放/调度）：** 先规则/基线 → 再优化或仿真；摘要必须给多组参数下的对照数字。
- **摘要句式：** 情景一/二/三分别报最优产量或成本，最后写评价指标。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2023-C
- **源文件：** `2023-cumcm-C-vegetable-paper.pdf`（16 页）
- **关键词写法：** 自动定价与补货决策，数据分析，数学建模
- **章节顺序：** 二、三和四，要求根据给出的一定时间段内的销售数
- **摘要写法摘录（清洗后）：** ：本研究通过分析某商超 3 年内的销售、批发和损耗数据，通过搭建多种 数学模型， 分析各种蔬菜销量和单价等关键因素之间的关系， 利用迭代优化算法 求出特定时间条件下的最优销售单价与进货量， 使得商超总利润达到最大。 该研 究对于各种商业模式下的数据分析和营销策略制定等都具有一定参考价值。…
- **写法共性（C 数据）：** 数据处理专节（可视化/相关/聚类）往往独立成章；特征先于模型名。
- **摘要句式：** 先报预处理结论，再报规划/预测结果，强调可决策输出（表/方案）。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2024-A
- **源文件：** `2024-cumcm-A-bench-dragon-paper.pdf`（16 页）
- **关键词写法：** 等距螺线；改进欧拉算法；碰撞约束模型；二分区间搜索算法；遍历搜索
- **章节顺序：** 一、 问题重述 → 二、  问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型的建立与求解
- **写法共性（A 物理/工程）：** 先机理方程/几何对象 → 再数值求解 → 最后优化；关键词里常出现微分方程/几何/搜索算法。
- **摘要句式：** 「针对问题一，建立…；通过…求解，得到…（单位）」分层报数。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2024-B
- **源文件：** `2024-cumcm-B-production-paper.pdf`（24 页）
- **关键词写法：** 抽样检测，决策问题，遍历求解，模拟退火
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 模型建立与求解
- **摘要写法摘录（清洗后）：** 本文主要研究企业生产过程中原料质量监测、商品生产销售过程中涉及的决策优化问题， 建立抽样检测模型来辅助企业做好原料 质量把控，并就生产过程的多过程复杂情况提出决策方 案。 针对问题一，本文将企业遇到的原料总体供应量划为大样本和小样本两种情况，分析得到在 小样本情况下，零件的次品数量服从二项分布，在大样本情况下，次品数量 均值近似服从正 态分布，通过建立统计检验量和显著性水平所对应临界值的大小关系， 采用迭代遍历的方法， 得到了 I. 在小样本下，两种情况的抽样样本数与次品界值对应 表。（详见正文）。II. 在大样本下， 求解出在 95% 的信度和 90% 的信度下下认定零配件次品率是否合格的最小样本数分别为 138 和 97，对应抽取的次品界值分别为 20 和 13。 针对问题二，在具体生产过程中，选取四种决策关键点：零件 1 是否检测，零件 2 是否检测，成品是否检测，次品是否拆解，通过排列组合出 16 种情况，以利润最大化为决 策目标，穷举遍历 16 种情况，对于这四种决策关键点，假定 1 表示执行，0 表示不执行，则可以 得到在问题二的六种情况下，最优策略分别为 {0, 0, 0…
- **写法共性（B 开放/调度）：** 先规则/基线 → 再优化或仿真；摘要必须给多组参数下的对照数字。
- **摘要句式：** 情景一/二/三分别报最优产量或成本，最后写评价指标。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2024-C
- **源文件：** `2024-cumcm-C-planting-paper.pdf`（18 页）
- **关键词写法：** 混合整数线性规划 种植策略 聚类分析 Spearman 相关系数 鲁棒优化模
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型的假设 → 四、 符号说明 → 五、 数据处理和可视化分析 → 六、 问题一模型建立与求解
- **摘要写法摘录（清洗后）：** 农业是我国经济的重要组成部分，尤其在华北山区，气候条件和土地资源的多样 性给农作物种植带来了挑战。本文基于实际情况和所给数据，设计了一套为期七年的 最优农作物种植策略，以提高农作物的生产效率和经济效益。研究重点考虑了不同地 块类型，以及作物轮作等种植规律的要求，构建了 混合整数线性规划模型和鲁棒优化 模型来应对未来的不确定性因素，如销售量、亩产量、种植成本和销售价格的波动。 在问题一中， 我们以利润最大化为目标， 针对农作物是否预期销售量的不同情景， 分别建立了两个混合整数线性规划模型。第一个模型假设超额部分无法销售，因而造 成浪费；在此情景下，利润的优化需要聚焦于产量和预期销售量的关系，避免农作物过 剩。第二个模型则假设超额部分以 2023 年市场价的 50% 降价出售。最终结果为：情 景一的最低利润为 5010903，最高为 5434751，波动幅度约为 8.5%。而情景二的最低 利润为 5741635，最高为 6224332，波动幅度接近 8.4%。并且由于豆类种植条件，利 润呈现周期为 3 的波动性。 在问题二中， 则进一步考虑了未来多种不确定因素， 包括小麦和玉米的年增长率、…
- **写法共性（C 数据）：** 数据处理专节（可视化/相关/聚类）往往独立成章；特征先于模型名。
- **摘要句式：** 先报预处理结论，再报规划/预测结果，强调可决策输出（表/方案）。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

#### 2025-B
- **源文件：** `2025-cumcm-B-sic-epitaxy-paper.pdf`（105 页）
- **关键词写法：** 双光束干涉模型；Cauchy 方程；峰谷检测；传输矩阵 TMM
- **章节顺序：** 一、 问题重述 → 二、 问题分析 → 三、 模型假设 → 四、 符号说明 → 五、 问题一模型的建立与求解 → 六、 问题二模型的建立与求解
- **摘要写法摘录（清洗后）：** 碳化硅是第三代半导体材料，因其综合性能优越而备受关注。其中碳化硅外延层的厚度对器件 的性能有着重要影响。我们以红外干涉法为核心技术，建立一套能针对不同场景，处理双光束和多 光束情况的通用模型，并结合实验数据进行分析和验证。 针对问题一，本文以双光束干涉模型为切入点研究了如何测量碳化硅外延层的厚度。通过分析 两束光的光程差，相位差等基本光学参数进而探索干涉条纹的特点，借助Snell 定律得到折射率， 从而依次推导出光程差，进而得到相位差。从干涉条件的角度分析并建模，通过推导相邻波谷差值 法，最后求得外延层的厚度公式。考虑到外延层的折射率与波长之间存在色散效应关系,本文使用 Cauchy 方程来修正外延层的折射率，代入附件1 的数据并通过使用非线性最小二乘法和优化算法拟 合得出了参数A、B、C 的值从而输出目标函数，降低了误差，使计算结果更加稳健。 针对问题二，首先对数据进行预处理，进而构建厚度计算模型，先对平滑处理后的曲线通过峰 谷检测提取波峰波谷所在位置，再通过傅里叶变换FFT 找到主峰位置及对应的干涉条纹频率，然后 通过最小二乘拟合将波数和对应级次关系线性化，进而得到厚度d 的闭式解…
- **写法共性（B 开放/调度）：** 先规则/基线 → 再优化或仿真；摘要必须给多组参数下的对照数字。
- **摘要句式：** 情景一/二/三分别报最优产量或成本，最后写评价指标。
- **可抄结构：** 问题重述 → 问题分析 → 假设 → 符号 →（数据处理）→ 分问建模求解 → 灵敏度/评价。

## 美赛/ICM（MCM/ICM）
| 年-题 | 源 PDF | 页数 | Team | Summary 关键词线索 |
|---|---|---:|---|---|
| 2022-A | `2022-mcm-A-cyclist-power-outstanding-2200289.pdf` | 25 | 2200289 | Sheet Team Control Number 2200289 Game Theory in Cycling Summary The rider’s str… |
| 2022-B | `2022-mcm-B-hydro-sharing-outstanding-2200084.pdf` | 24 | 2200084 | Sheet Team Control Number 2200084 A Model for Better Use of Water Resources Base… |
| 2022-C | `2022-mcm-C-trading-outstanding-2204883.pdf` | 25 | 2204883 | Sheet Team Control Number 2204883 gold strategy for gold F bitcoi¯ traders Summa… |
| 2022-D | `2022-mcm-D-data-paralysis-outstanding-2208928.pdf` | 22 | 2208928 | Sheet Team Control Number 2208928 A Maturity Evaluation Model of D&A Systems Sum… |
| 2022-E | `2022-mcm-E-forestry-carbon-outstanding-2202171.pdf` | 24 | 2202171 | Sheet Team Control Number 2202171 Better Strategy: Carbon Sequestration by Fores… |
| 2022-F | `2022-mcm-F-space-for-all-outstanding-2204803.pdf` | 23 | — | Sheet T eam Control Number 2204803 Space For Global Equity Summary The Outer Spa… |
| 2023-B | `2023-mcm-B-maasai-mara-finalist.pdf` | 25 | — | Sheet 2307381 Brand New Maasai Mara“s” Abstract How to balance the development o… |
| 2023-C | `2023-mcm-C-wordle-outstanding-2300348.pdf` | 26 | 2300348 | Sheet Team Control Number 2300348 Revitalizing a Classic Game: Uncovering the Se… |
| 2023-E | `2023-mcm-E-light-pollution-paper.pdf` | 24 | 2320137 | Sheet Team Control Number 2320137 Turn Off the Light, Turn On the Night Summary … |
| 2024-C | `2024-mcm-C-tennis-outstanding-2401298.pdf` | 25 | 2401298 | Sheet Team Control Number 2401298 "Momentum" Exists In Tennis Game As Residual E… |
| 2024-E | `2024-mcm-E-property-insurance-outstanding.pdf` | 25 | — | Sheet Team Control Number xxxxxx Sustainability Study of the Property Insurance … |
| 2025-A | `mcm2025_2524924.pdf` | 20 | 2524924 | Sheet Team Control Number 2524924 Staircases exhibit wear patterns as they endur… |
| 2025-E | `2025-mcm-E-agriculture-outstanding.pdf` | 27 | 2508861 | The global expansion of agricultural land has led to problems such as ecosystem … |
| 2025-F | `2025-mcm-F-cyber-strong-outstanding-2504223.pdf` | 25 | 2504223 | Sheet Team Control Number 2504223 Changing rules on the virtual battleﬁeld Summa… |

### 美赛逐题写作要点

#### 2022-A
- **源文件：** `2022-mcm-A-cyclist-power-outstanding-2200289.pdf`（25 页，Team 2200289）
- **Summary 标题风格：** Game Theory in Cycling
- **英文目录线索：** 2022 MCM/ICM | 2200289 Game Theory in Cycling | 1 Introduction 3 | 3 The Data 5 | 4 Notations 5 | 5 Analysis and Modeling 6 | 6 Sensitivity Analysis 16 | 7 Extend Our Model 20 | 8 Discussion 21 | 9 Guidance 22
- **Summary 摘录：** Sheet Team Control Number 2200289 Game Theory in Cycling Summary The rider’s strategy has a huge impact on the outcome of the race. In this article, we analyze the physiological and dynamic model of the rider’s power output, on the basis of which we obtain the optimal power output strategy over the entire course using Simulated Annealing Algorithm. We then conduct sensitivity analysis of possible inﬂuential factors. We extend our model to Team time trial. In Model 1, we establish a model describing the rider’s power limit and physical strength …
- **写法共性（MCM A）：** Summary 先点出物理/机理模型 + 算法名；正文 Introduction→Assumptions→Model→Sensitivity。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2022-B
- **源文件：** `2022-mcm-B-hydro-sharing-outstanding-2200084.pdf`（24 页，Team 2200084）
- **Summary 标题风格：** A Model for Better Use of Water Resources Based on
- **英文目录线索：** 2022 MCM/ICM | 2200084 A Model for Better Use of Water Resources Based on | 1 Introduction 2 | 2 Assumptions 4 | 3 List of Notation 4 | 4 A Resources Allocation Network of River Colorado 4 | 7 Sensitivity Analysis | 8 Discussion 19 | 9 Conclusion 20 | 1 Introduction
- **Summary 摘录：** Sheet Team Control Number 2200084 A Model for Better Use of Water Resources Based on Marginal Utility and Auction Theory Summary WiththeintensificationofdroughtinsouthwesternUnitedStatesduringthepast20years,Lake Mead and Lake Powell, as important water suppliers, are facing water shortage. To solve a series of problems of optimizing water resources allocation, here are three models. For Model 1,the whole process of resources allocation carefully simulated, we propose a Resources Allocation Network(RAN)of water availability and electricity requi…
- **写法共性（MCM B）：** 资源/策略题，Summary 报情景与政策含义，常含优化/拍卖/效用。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2022-C
- **源文件：** `2022-mcm-C-trading-outstanding-2204883.pdf`（25 页，Team 2204883）
- **Summary 标题风格：** gold strategy for gold F bitcoi¯ traders
- **英文目录线索：** 2022 MCM/ICM | 1 Introduction 1 | 2 Model Assumptions and Notations 2 | 3 Data Preprocessing 3 | 4 Task 1: Price Predictions & The Best Trading Strategy 3 | 5 Task 2: Proof of The Best Strategy 15 | 6 Task 3: Sensitivity of Transaction Costs for The Strategy 19 | 7 Task 4: Memorandum for The Trader 22 | 8 Strengths and Weaknesses of Our Strategy 23 | 1 Introduction
- **Summary 摘录：** Sheet Team Control Number 2204883 gold strategy for gold F bitcoi¯ traders Summary i¯todayGssocietyLwiththeco¯ti¯uousdevelopme¯toftheeco¯omyLmorea¯dmorepeople try to i¯crease their i¯come by mea¯s of asset i¯vestme¯tN howeverL i¯ the face of a large ¯umber of ﬁ¯a¯cial products i¯ the marketL how to accurately predict their price moveme¯tsL maximize returns and minimize risksthrough the right way of buyi¯g a¯d selli¯g is what every market trader wa¯ts to k¯owN a trader who o¯ly focus o¯ two ﬁ¯a¯cial productsL gold a¯d bitcoi¯L comes to us for he…
- **写法共性（MCM C）：** Summary 必须有预测误差/覆盖率/模型名缩写；数据驱动 + 可解释。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2022-D
- **源文件：** `2022-mcm-D-data-paralysis-outstanding-2208928.pdf`（22 页，Team 2208928）
- **Summary 标题风格：** A Maturity Evaluation Model of D&A Systems
- **英文目录线索：** 2022 MCM/ICM | 2208928 A Maturity Evaluation Model of D&A Systems | 1 Introduction 1 | 3 Notations 3 | 4 Maturity Assessment: DAS Maturity Assessment Model 3 | 5 Upgrade the Level: Vector Optimization Model 9 | 7 Model Extension 15 | 8 Discussion 18 | 9 A Letter to Port Users 19 | 1 Introduction
- **Summary 摘录：** Sheet Team Control Number 2208928 A Maturity Evaluation Model of D&A Systems Summary Data and analytics(D&A) systems, with which corporations utilize to manage data and analytics, are of great signiﬁcance in this era of big data. The more mature a D&A system is, the more beneﬁt a corporation can obtain from its database, and the more commercial advantages a company can gain. Thus, the maturity of a D&A system reﬂecting to what extent data is managed and taken advantage of, is worthy of attention. Aware of this, we establish a set of assessment …
- **写法共性（ICM D）：** 网络/运筹 + Memo；公式少放 Memo。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2022-E
- **源文件：** `2022-mcm-E-forestry-carbon-outstanding-2202171.pdf`（24 页，Team 2202171）
- **Summary 标题风格：** Better Strategy: Carbon Sequestration by Forests Logging
- **英文目录线索：** 2022 MCM/ICM | 2202171 Better Strategy: Carbon Sequestration by Forests Logging | 1.1 Background | 1.2 Our work | 4.1 Carbon stock changes in forest systems | 4.1.1 Characteristics of temporal changes in forest carbon stocks | 4.1.2 Forecast of carbon stock in forest system | 4.2 Forest management plan selection
- **Summary 摘录：** Sheet Team Control Number 2202171 Better Strategy: Carbon Sequestration by Forests Logging Summary Carbon neutrality is mainly achieved by reducing carbon emission and increasing carbon sequestration. Forests have an important impact on enhancing carbon sequestration. In this paper, we developed a forest system carbon sequestration prediction model and a forest value balance decision model to study the carbon stock changes of forest system (forest and forest products) and the optimal management plan, and to reveal the beneficial effects of cert…
- **写法共性（ICM E）：** 可持续过程 + 参数出处 + 可迁移。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2022-F
- **源文件：** `2022-mcm-F-space-for-all-outstanding-2204803.pdf`（23 页，Team ?）
- **英文目录线索：** 2022 MCM/ICM | 2204803 Space For Global Equity | 1 Introduction 2 | 2 Preparation of the Models 3 | 3 National Development Level Index Model 4 | 4 Impact of Asteroid Mining on Future Global Equity 12 | 5 Policies Could Be Implemented 18 | 6 Sensitive Analysis 21 | 7 Strengths and Weaknesses 21 | 8 Conclusion 22
- **Summary 摘录：** Sheet T eam Control Number 2204803 Space For Global Equity Summary The Outer Space Treaty is the main international treaty that is widely accepted to regulate the exploitation of space resources. However, it only makes the provisions in principle but cannot provide speciﬁc guidance. Given the possibility of asteroid mining, there are still many open questions. Therefore, a reasonable solution is needed to deﬁne "global equity". Based on it, we further explore the impacts of asteroid mining and propose policies to promote global equity . To meas…
- **写法共性（ICM F）：** Policy Brief，必须写出可测 Δ 与 18 个月验收。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2023-B
- **源文件：** `2023-mcm-B-maasai-mara-finalist.pdf`（25 页，Team ?）
- **英文目录线索：** 1.1 Problem Background | 1.2 Problem Restatement | 1.3 Our Work | 2.1 Assumptions | 2.2 Notations | 3.1 Overall Model for Assessment | 3.1.1 Evaluating Profit of Tourism
- **Summary 摘录：** Sheet 2307381 Brand New Maasai Mara“s” Abstract How to balance the development of economy and the protection of wildlife in Maasai Mara has been a focus of global concern for a long time. The wildlife quantity has declined sharply in the past ten years. Worse still local economy has been negatively influenced by conflict between local people and wildlife and the covid 19 epidemic. Adjusting policy and management of Maasai Mara is extremely urgent. For the first task, we sperate the preserve and its surrounding area into nine regions according t…
- **写法共性（MCM B）：** 资源/策略题，Summary 报情景与政策含义，常含优化/拍卖/效用。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2023-C
- **源文件：** `2023-mcm-C-wordle-outstanding-2300348.pdf`（26 页，Team 2300348）
- **Summary 标题风格：** Revitalizing a Classic Game: Uncovering the Secrets of
- **英文目录线索：** 2023 MCM/ICM | 2300348 Revitalizing a Classic Game: Uncovering the Secrets of | 1 Introduction 3 | 2 Assumptions 5 | 3 Notations 5 | 4 GRU Prediction Model 5 | 5 Relationship of Word Attributes and Scores from Percentage 8 | 6 GSRF Prediction Model 13 | 8 Interesting Features of Data 19 | 9 Model Sensitivity Analysis 21
- **Summary 摘录：** Sheet Team Control Number 2300348 Revitalizing a Classic Game: Uncovering the Secrets of Wordle through Data Analysis Summary In the digital era, language is often conveyed through abbreviations, emojis, and voice messages. However,theWordlegame,providedbytheNewYorkTimes,offersachancetoreturntothebasics of language. Thus, we conducted a data analysis of the results yielded by Wordle. Firstly, we established aGRU Prediction Modelto predict the number of reported results on March 1, 2023. The model uses the effective Gated Recurrent Unit (GRU) al…
- **写法共性（MCM C）：** Summary 必须有预测误差/覆盖率/模型名缩写；数据驱动 + 可解释。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2023-E
- **源文件：** `2023-mcm-E-light-pollution-paper.pdf`（24 页，Team 2320137）
- **Summary 标题风格：** Turn Off the Light, Turn On the Night
- **英文目录线索：** 2023 MCM/ICM | 2320137 Turn Off the Light, Turn On the Night | 1 Introduction 1 | 2 Assumptions and Notations 3 | 3 Light Pollution Risk Level Assessment Model 4 | 4 Intervention Strategies to Reduce Light Pollution 11 | 5 Case Study: Applying Our Strategies 13 | 6 Model Evaluation 16 | 1 Introduction | 1.1 Problem Background
- **Summary 摘录：** Sheet Team Control Number 2320137 Turn Off the Light, Turn On the Night Summary Light pollution, caused by excessive or improper use of artificial light, brings adverse effects on both humans and the ecology. For community officials, it is significant to consider the balance between the light pollution and other factors such as public security when establishing intervention strategies. This report’s target is building a suitable model to quantify the risk level of light pollution in different locations and giving governance measures accordingly…
- **写法共性（ICM E）：** 可持续过程 + 参数出处 + 可迁移。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2024-C
- **源文件：** `2024-mcm-C-tennis-outstanding-2401298.pdf`（25 页，Team 2401298）
- **Summary 标题风格：** "Momentum" Exists In Tennis Game As Residual Effect -
- **英文目录线索：** 2024 MCM/ICM | 1 Introduction 3 | 2 Preparation for Modeling 4 | 3 Problem 1: Probability Difference Evaluation Strategy 5 | 4 Problem 2: Momentum Existence 8 | 5 Problem 3: Momentum Prediction 11 | 6 Problem 4 : Swings Prediction and Model Generalization 20 | 7 Model Analysis 22 | 8 Memorandum 23 | 1 Introduction
- **Summary 摘录：** Sheet Team Control Number 2401298 "Momentum" Exists In Tennis Game As Residual Effect - A Dual-Temporal Bayesian Network Model Summary This study investigates tennis match dynamics through sophisticated statistical mod- eling and a novel Dual-Temporal Bayesian Networkapproach. By analyzing Wimble- don data, we address five key questions: Performance Metrics (Problem 1) : We introduce a server/returner reweighting strategy to accurately evaluate the performance of a player. We further utilize sliding window and Area Under Curve (AUC)methods to e…
- **写法共性（MCM C）：** Summary 必须有预测误差/覆盖率/模型名缩写；数据驱动 + 可解释。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2024-E
- **源文件：** `2024-mcm-E-property-insurance-outstanding.pdf`（25 页，Team ?）
- **英文目录线索：** 2024 MCM/ICM | 1 Introduction 1 | 2 Preparation of the Models 3 | 3 Introduction 4 | 4 Insurance Strategy Formulation Model 4 | 5 Community Building Protection Strategies 11 | 6 Preservation of Historical Landmarks 17 | 7 Senitivity Analysis 19 | 8 Strengths and Weaknesses 20 | 1 Introduction
- **Summary 摘录：** Sheet Team Control Number xxxxxx Sustainability Study of the Property Insurance Industry Under Extreme Weather Conditions Summary In the context of global climate change, the increasing frequency of extreme weather events poses significant challenges to the property insurance industry. This study presents a comprehensive analytical framework addressing the sustainability of the property insurance sector under extreme weather conditions. Initially, we employed a Multi-Scale Geographically Weighted Regression (MGWR) model, integrating climate dat…
- **写法共性（ICM E）：** 可持续过程 + 参数出处 + 可迁移。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2025-A
- **源文件：** `mcm2025_2524924.pdf`（20 页，Team 2524924）
- **Summary 标题风格：** Staircases exhibit wear patterns as they endure use by pedestrians. These wear patterns provide
- **英文目录线索：** 2025 MCM/ICM | 1 Introduction 3 | 2 Computing Topography 6 | 3 Quantifying Erosion from Foot Traffic 8 | 5 Lane Identification 13 | 6 Conclusions 17 | 7 AI Use Report 20 | 1 Introduction | 1.1 Required Measurements and Usage | 1.2 Representations of a Stair
- **Summary 摘录：** Sheet Team Control Number 2524924 Staircases exhibit wear patterns as they endure use by pedestrians. These wear patterns provide insights into how a staircase was used, such as frequency and direction. We detect pedestrian foot traffic patterns by analyzing wearing on the surface of a stair. We quantify a stair surface’s topographical information by thedepth and prominenceof its indents and holes. We utilize topological data analysis to provide a precise calculation of topographical features. To detect simultaneous staircase usage , we compile…
- **写法共性（MCM A）：** Summary 先点出物理/机理模型 + 算法名；正文 Introduction→Assumptions→Model→Sensitivity。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2025-E
- **源文件：** `2025-mcm-E-agriculture-outstanding.pdf`（27 页，Team 2508861）
- **Summary 标题风格：** TEAM # 2508861                        Page  2 of 25
- **英文目录线索：** 2025 MCM/ICM | 1 Introduction | 1.1 Background | 1.2 Restatement of the Problem | 1.3 Literature Review | 1.4 Our Work | 2 Assumptions and Justifications | 3 Notations and Data Sources | 3.1 Notations | 3.2 Data Sources
- **Summary 摘录：** The global expansion of agricultural land has led to problems such as ecosystem imbal- ance, biodiversity loss, and reduced agricultural productivity. To address these challenges, we developed two models: Model I, the Forest-to-Agriculture Transition Ecosystem (FATE) Model; Model II, the Comprehensive Organic Management and Planning (COMAP) Model. In Model I, the biggest innovation is the combination of the Lotka-V olterra model with a generalized Logistic model, incorporating a spatial diffusion term to describe population migration. We also e…
- **写法共性（ICM E）：** 可持续过程 + 参数出处 + 可迁移。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

#### 2025-F
- **源文件：** `2025-mcm-F-cyber-strong-outstanding-2504223.pdf`（25 页，Team 2504223）
- **Summary 标题风格：** Changing rules on the virtual battleﬁeld
- **英文目录线索：** 2025 MCM/ICM | 1 Introduction 3 | 3 Notations 5 | 4 Data Pre-processing 5 | 5 Task1: Multi-level cybercrime risk assessment and response model 6 | 6 Task2:Cybersecurity policy effectiveness evaluation model 11 | 7 Task3:CyberDemographic Resilience Model 18 | 9 Strengths and Weaknesses 22 | 1 Introduction | 1.1 Problem Background
- **Summary 摘录：** Sheet Team Control Number 2504223 Changing rules on the virtual battleﬁeld Summary As the digitalization process accelerates, cybercrime has become a transnational threat. Although countries have successively introduced cybersecurity policies, due to differences in implementation time, resource allocation and national conditions, there is an urgent need to quantify policy effectiveness and identify best practices through data-driven methods. This problem aims to reveal the global distribution of cyber- crime, evaluate the heterogeneous effects …
- **写法共性（ICM F）：** Policy Brief，必须写出可测 Δ 与 18 个月验收。
- **可抄结构：** Summary Sheet（单独页）→ Introduction → Assumptions → Model by task → Sensitivity → Conclusion（D/F 加 Memo/Brief）。

## 跨论文共性（真正可写成 skill 的部分）

### 国赛固定骨架（高频）
1. 问题重述（压缩题面，不抄）
2. 问题分析（每问 1 段：本质 + 方法路线）
3. 模型假设（可检验、带数值）
4. 符号说明（表）
5. （C 题常见）数据预处理与可视化
6. 分问：模型建立与求解（每问独立小节）
7. 灵敏度/评价/改进
8. 参考文献 + 附录代码

### 美赛固定骨架（Outstanding 共性）
1. **Summary Sheet 单独一页**：模型名/缩写 + 分层结果 + 优缺点三行
2. Introduction：背景 + 文献一句 + Our work 三 bullet
3. Assumptions and Justifications（每条 justification）
4. Model Development 按 Problem 分节，节内 Formulation → Solution → Results
5. Sensitivity / Validation
6. Conclusion；ICM 再加 **one-page Memo/Brief**

### 摘要/Summary 数字纪律
- 国赛：按「问题一/二/三」分层报数，单位齐全；关键词 4–6 个，模型名优先于形容词
- 美赛：先报模型名缩写，再报关键指标（%、覆盖率、改进幅度）；禁止只写 our model

### 章节命名习惯
| 国赛 | 美赛 |
|---|---|
| 问题重述 | Problem Restatement / Introduction |
| 问题分析 | Our Approach |
| 模型假设 | Assumptions and Justifications |
| 符号说明 | 正文首次出现时定义 |
| 模型建立与求解 | Model Development |
| 灵敏度分析 | Sensitivity Analysis |
| 模型评价 | Strengths and Weaknesses |
| （无） | Memo / Policy Brief（D/F） |

### 未覆盖缺口（下次补）
- 国赛：2019/2020 多题扫描版；2025 A/C/D/E 缺可提取全文
- 美赛：2023 A/D、2024 A/B/D/F、2025 B/C/D 扫描或空文本
