报告已另存为 `因果发现过程报告.md:1`；冻结的最终结论 `因果发现最终结论.md:1` 未被修改。本报告仅依据第一阶段已执行的工具调用、终端输出和保存结果整理，没有运行新的计算、统计、绘图、检索或分析。

# 因果发现过程报告

## 1. 输入与环境

| 项目 | 实际记录 |
|---|---|
| 工作目录 | `C:\Users\CQX\.gemini\antigravity\brain\cf8fc384-440e-424f-9a51-85c4f335a038\scratch\runs_ws\codex__deepseek-v4.1-flash-1214\replication_rounds\R2` |
| 环境 | Windows，PowerShell；环境提示日期为 `2026-12-18`，时区 `Asia/Shanghai`；除文件时间戳外，具体操作时刻未记录 |
| 输入文件 | `type_column_causal_blind.xlsx`，大小 `280431` 字节，最后修改时间 `2026/12/18 21:54:22`；文件哈希当时没有计算，不知道 |
| 工作表 | `B1`、`B2` |
| `B1` 尺寸 | `2401 × 6`：第 1 行是表头 `K8V, C2M, M3N, F4R, D9Q, A7K`；数据区 `2400 × 6` |
| `B2` 尺寸 | `2600 × 7`：无表头；按 Excel 列序记为 `A, B, C, D, E, F, G`，其中 `F` 为类别列 `TYPE` |
| 缺失值 | 两表所有列均为 0 个缺失 |
| 可用命令行工具 | `exec_command`（PowerShell）、`apply_patch`（通过 Codex 的 `--codex-run-as-apply-patch`）、`view_image` |
| 实际主要库 | `openpyxl`、`pandas`、`numpy 2.2.5`、`scipy 1.15.3`、`scikit-learn 1.7.2`、`statsmodels 0.14.6`、`causal-learn 0.1.4.7`、`matplotlib`（版本未打印） |
| 其他已安装但未作为主方法使用的库 | `networkx 3.4.2`、`scikit-network 0.33.5`、`graphviz 0.21`、`torch 2.13.0` |
| Python 与部分库版本 | 终端回溯路径显示 Anaconda 环境 `D:\Anaconda\envs\CA-py310`；Python 精确版本、`pandas`、`openpyxl`、`matplotlib` 精确版本未打印，不知道 |
| 联网/搜索 | 没有使用网页搜索、公开资料或外部数据源；唯一网络相关动作是尝试 `python -m pip install lingam -q`，长时间无输出后被中断，未安装成功，也未使用 `lingam` |
| 本地文件读取边界 | 除输入工作簿外，没有读取任何真值、生成脚本、历史结果或其他模型回答。写结果文件时曾查看 `apply_patch.bat` 包装脚本以解决补丁调用方式，这属于工具基础设施，不含分析数据 |

没有检查工作簿的文档属性、隐藏行列、公式、样式或作者元数据，因此这些字段为不知道。

## 2. 数据检查：实际查询与结果

1. **目录与文件**：用 `Get-ChildItem -Force` 查看工作目录，初始只有输入工作簿。
2. **工作表与单元格结构**：用 `openpyxl.load_workbook(..., data_only=True)` 读取工作表名和单元格；用 `pandas.read_excel` 分别按 `B1/header=0`、`B2/header=None` 读取。确认 `B1` 第 1 行是字符串表头，`B2` 第 1 行已经是观测值。
3. **类型、维度、缺失与唯一值**：
   - `B1`：`K8V` 有 8 个类别，计数为 `H6P4=465, F8R1=414, N3D7=355, Z2L9=349, V4K8=349, M5W6=212, R9X2=153, Q7M3=103`；5 个连续列各有 2400 个唯一值。
   - `B2`：`F` 有 7 个类别，计数为 `d3r8=543, y9b4=464, p2h7=387, j5s3=386, c4t9=351, w8n1=274, l6v2=195`；6 个连续列各有 2600 个唯一值。
   - 两表均无缺失。`B1` 连续列均值约 0、SD 为 `0.717, 0.951, 1.182, 0.851, 1.318`，超额峰度为 `0.23, 0.01, -0.04, 0.02, 0.07`，Shapiro–Wilk `p=0.30–0.80`，与高斯分布相容。
   - `B2` 连续列 SD 为 `0.688, 0.949, 1.184, 1.494, 0.831, 1.323`，超额峰度为 `2.94, 2.61, 2.38, 3.42, 2.65, 3.07`，明显重尾；标准化后分位数比值接近拉普拉斯理论值，固定自由度 t 拟合 MLE 约为 `3.0–3.4`。因此不把 `B2` 当作高斯线性数据。
4. **类别间差异**：分组均值/SD、单因素 ANOVA、Levene、Kruskal–Wallis；`B1` 各列 `p>0.2`；`B2` 只有 `B` 列 ANOVA `p=0.0476`、Kruskal `p=0.064`，其余不显著且多重检验下不稳健。
5. **边际依赖**：Pearson、Spearman、Gaussian copula 秩相关、绝对值和平方相关、尾部指示相关；用 `scipy` 计算两两相关，用 `scipy.spatial.distance` 计算有偏/无偏距离相关，并运行自定义随机傅里叶特征 HSIC 作为补充。绝对值、平方、尾部依赖基本为 0，未见非线性或异方差型强依赖。
6. **多元预测检查**：5 折交叉验证的 `RidgeCV`、`ExtraTreesRegressor`、`HistGradientBoostingRegressor` 预测每个连续变量；以 Logistic 回归和 ExtraTrees 分类 `TYPE`；`mutual_info_regression/classif`、分箱卡方和多项 Logit。连续预测 `R²` 全部约为 0 或负值；`TYPE` 平衡准确率约等于随机猜测（`B1` 约 `0.125`，`B2` 约 `0.143`）；联合多项 Logit `p=0.967`（`B1`）、`p=0.498`（`B2`）。这排除了较强的非线性、高维交互或简单类别效应。
7. **条件独立与图结构**：计算全条件偏相关、Pearson `p` 值、`causal-learn` 的 PC（Fisher-Z、FastKCI、KCI、RCIT）和 GES-BIC；另用自定义 LAD 拉普拉斯轮廓似然做方向比较。
8. **行序检查**：检查相邻行类别相同比例、连续变量 1/2 阶自相关和一阶差分方差。两表相邻同类别比例均为 `0.0`（随机期望约 `0.145/0.155`），连续变量自相关接近 0；查看类别位置后确认行按无相邻重复的交错方式排列，没有证据支持把它们当作时间序列或面板。后续按独立横截面样本处理，但未利用类别排列规则。
9. **图形检查**：为 `B2` 的 `B` 对 `D` 按 7 个 `TYPE` 水平绘制散点图 `_inspect_b2_B_D.png` 并用 `view_image` 查看；`p2h7` 子图可见轻微负向椭圆分布，其余组不明显。该图随后被删除，没有作为最终交付物。

## 3. 对分析对象的判断

- 最初把每行理解为一个观测单元，连续列为数值变量，`K8V`/`F` 为类别变量，没有把列顺序或字母编码当作因果含义。`B2` 无表头，因此用 Excel 列字母定位，避免虚构变量名。
- 先考虑过三种解释：普通独立样本、按类别分层/混合的样本、以及隐含时间顺序的面板。行序检查发现类别完全交错且连续变量无明显自相关，因此采用“独立横截面观测 + 类别分组/修饰变量”的主解释，放弃了时间序列解释。
- 类别变量最初可能被理解为分组标签、原因、结果或效应修饰变量。边际预测、卡方、MI、ANOVA 都显示它与连续变量独立，因此先采用“边际孤立变量”的判断；但在 `B2` 发现 `p2h7` 内 `B—D` 依赖后，保留了两条替代解释：`F` 是纯交互调节变量（零主效应），或 `F` 是碰撞/选择/潜在类别的代理。仅凭观测数据不能在两者间作最终裁决。
- 对 `B1` 的高斯性和 `B2` 的重尾性分别处理：没有把同一套方向假设同时套到两张表；`B1` 主要报告等价类和候选骨架，`B2` 才使用非高斯噪声方向诊断，并保留模型依赖警告。

## 4. 预处理与特征构造

- `B1` 使用 `header=0` 取表头，`B2` 使用 `header=None`；没有删除或插补任何行/列。
- 只在指定分析中做临时变换：连续变量在 CV/Ridge/ICA 中按列标准化；`TYPE` 在预测连续变量时做 one-hot（`drop_first=True`）；`B2` 的公式交互回归中临时重命名列为 `cA…cG,type_col` 以避免 patsy 的 `C()` 与列名 `C` 冲突；这些都是内存中处理，未改动工作簿。
- 分组分析按 `TYPE` 直接切片；`p2h7` 子组是唯一的定向子组分析，同时对所有 `TYPE` 水平做了平行检查以评估多重比较。
- 偏相关通过 OLS 残差相关实现；秩交互用 `rankdata` 后 OLS；`HSIC`、距离相关前在各自计算函数内标准化或使用核带宽中位数。
- 没有用异常值删除或缩尾作为主分析；仅在 `p2h7` 稳健性检查中比较了 2.5%/97.5% 缩尾 Pearson、Spearman、Kendall、逐点删一（LOO）和自助置信区间。所有排除性结论均未依赖删点。

## 5. 因果发现方法：库、函数、参数与假设

1. **约束型方法（PC）**：使用 `causallearn.search.ConstraintBased.PC.pc`，连续变量输入原始值，`stable=True, uc_rule=0, uc_priority=2`；显著性阈值 `alpha=0.1, 0.05, 0.02, 0.01, 0.005, 0.001`。`indep_test` 分别测试 `fisherz`、`fastkci`、`kci`、`rcit`；图解释依赖马尔可夫性、因果充分性与忠实现假设。连续变量单独运行，因为 `chisq/gsq` 会把每个连续唯一值离散化为单独类别，查看源码后没有用其处理连续列。
2. **评分型方法（GES）**：`causallearn.search.ScoreBased.GES.ges`，`score_func='local_score_BIC', maxP=5`；高斯 BIC 分数。首次调用因传入不支持的关键字 `verbose` 失败，修正参数后重跑。
3. **分层/整体检验**：`scipy` 的 ANOVA/Levene/Kruskal 检查均值方差；全局多元独立性用 `n * sum_{i<j} r_ij^2 ~ χ²(p(p-1)/2)`；每对关系用固定效应 Fisher-Z 合并、Fisher 合并 `p`、Cochran `Q` 异质性检验及 Holm 校正。交互用 OLS `a ~ b * C(TYPE)` 与对秩变换后的同样模型比较 `compare_f_test`。
4. **交叉验证与预测**：`KFold(5, shuffle=True, random_state=1)`；`RidgeCV(alphas=np.logspace(-3,3,13))`、`ExtraTreesRegressor(n_estimators=200, min_samples_leaf=10, max_features=0.8, random_state=2)`、`HistGradientBoostingRegressor(max_iter=150, max_leaf_nodes=15, l2_regularization=10, random_state=3)`；分类用 `StratifiedKFold(5, shuffle=True, random_state=4)`、`LogisticRegression(C=1, max_iter=2000)`、`ExtraTreesClassifier(n_estimators=300, min_samples_leaf=10, random_state=3)`。这些模型用于排除强非线性/多变量信号，不直接用于因果定向。
5. **非高斯方向（自定义 LAD/拉普拉斯轮廓似然）**：对每对 `(X,Y)` 用带截距线性回归的 IRLS 近似 L1 回归，初始 OLS，权重 `1/max(|residual|, 1e-4 或 1e-6)`，最多 20–50 次迭代，容差 `1e-7` 至 `1e-9`。对 `X→Y` 与 `Y→X` 分别计算 `score = log(mean|root residual|) + log(mean|residual|)`，以 `n * (score_wrong - score_true)` 表示拉普拉斯轮廓对数似然差；仅在 `B2` 重尾数据上将其作为方向证据。假设线性、独立非高斯噪声、无未测混杂；`B1` 的高斯性使其不满足该方向识别前提。
6. **整体拓扑序搜索**：对 `B2` 六个连续变量的全部 `6! = 720` 个线性序，先对每个目标变量和其余 5 个变量的所有子集（`6 × 2^5 = 192` 次 LAD）预计算残差 MAE，再按序累加 `sum log(MAE)`。用 `exp(-n*(score-best))` 汇总各序权重并检查成对前后概率。该搜索没有做自助重采样，且对稀疏边不设 L1/L0 惩罚，因此只作为辅助检查，不直接当作最终图。
7. **ICA 与非参数残差诊断**：`FastICA(n_components=p, whiten='unit-variance', fun='logcosh', max_iter=2000/5000, tol=1e-6/1e-8, random_state=0…19)`；另用归一化拉普拉斯核 HSIC、U 中心距离相关和置换检验（500/1000 次）检查方向残差依赖性。ICA 出现不收敛警告和明显循环/反对称解，未采用。

## 6. 逐步查询与决策记录

| 序号 | 目的 | 工具/命令/内联程序 | 输入、参数 | 关键输出 | 解释/决定 |
|---:|---|---|---|---|---|
| 1 | 找输入文件 | PowerShell `Get-ChildItem -Force` | 工作目录 | 只有 `type_column_causal_blind.xlsx`，280431 字节 | 确定输入边界 |
| 2 | 列工作表和单元格 | `openpyxl.load_workbook(read_only=True, data_only=True)` | 输入工作簿 | 得到 `B1`,`B2`；`read_only` 下 `max_row/max_column=None`，随后 `TypeError` | 读取方式失效，改用普通模式 |
| 3 | 重读维度/表头 | `openpyxl.load_workbook(data_only=True)` + `pandas.read_excel(header=None)` | 两表前 10 行和末行 | `B1=2401×6`、`B2=2600×7`；`B1` 第 1 行为字符串表头，`B2` 首行即数据 | 纠正读取方式 |
| 4 | 初次统计汇总 | `pandas` 全表 `header=None` | 未先设表头 | `B1` 数值列被识别为 object、`K8V` 多计表头为 1 条 | 发现错误，不采用这些统计量 |
| 5 | 正确汇总与相关 | `pandas.read_excel` + `scipy.stats` | `B1 header=0`、`B2 header=None` | 无缺失；类别计数/分布；Pearson/Spearman 矩阵；`B1` 轻尾、`B2` 重尾 | 决定分别按高斯/重尾处理 |
| 6 | 类别内分布与异质性 | `groupby('TYPE')`、ANOVA/Levene/Kruskal、组内相关 | 全部类别；固定效应 Fisher-Z/Holm（后续补充） | 组均值和方差近同；`B1` 组内相关多接近 0；`B2` 初现 `p2h7` 的 B–D 负相关及少数子组异常 | 保留分组/交互假设，继续全类型平行检查 |
| 7 | 判断行序/时间结构 | 相邻类别一致率、连续列 lag-1/lag-2、一阶差分 SD；打印类别位置 | 两张表全行序 | 相邻同类别率 `0.0`；lag相关近 0；类别交错且不连续 | 放弃时间序列/面板解释，按 i.i.d. 行列处理 |
| 8 | 查非线性边际依赖 | `scipy.spatial.distance.pdist/squareform` 距离相关；自定义 RFF-HSIC；绝对值/平方/尾部/高斯 copula相关 | 全样本连续列 | 有偏 dcor 基线约 `0.03–0.04`；`B1` 有 `M3N-D9Q≈0.063`、`C2M-A7K≈0.055`、`C2M-D9Q≈0.046`；`B2` `A-G≈0.052` 等；绝对值/平方相关近 0；RFF-HSIC 幅度极小 | 支持弱线性关系，未见额外强非线性/异方差 |
| 9 | 查多变量非线性预测与类别关联 | 5 折 CV 回归/分类、MI、分箱卡方、多项 Logit | 连续列、one-hot TYPE；CV 种子 1/4 | 连续 `R²≤0.0017` 或负；`TYPE` 平衡准确率 `B1 0.123/0.125`、`B2 0.141/0.144`；联合 Logit `p=0.967/0.498` | 放弃“强非线性多变量结构”或“TYPE 简单主效应”解释；TYPE 暂判边际孤立 |
| 10 | 条件相关/线性回归/交互 | `statsmodels.OLS`、偏相关、交叉乘积 ANOVA、Holm | 全样本及 `TYPE` 分组 | `B1` `M3N-D9Q .067(p=.0009)`, `C2M-A7K .048(p=.018)`, `C2M-D9Q -.043(p=.034)`；`B2` `A-G .046(p=.018)`；`B2` `B-D` 初现异质性 `p=.014` | 锁定重点候选，准备约束/评分法和非高斯定向 |
| 11 | PC(Fisher-Z) 与 GES 初试 | `causallearn` `pc`/`ges` | 连续列；alpha 网格；`local_score_BIC,maxP=5` | `B1`: α=.05 有 `D9Q→C2M`、`A7K→C2M`、`M3N--D9Q`，α≤.02 衰减为 `C2M--A7K,M3N--D9Q`，≤.01 仅 `M3N--D9Q`；GES 调用因 `verbose` 关键字失败 | 发现 PC 方向不稳定；修正 GES 参数后重跑 |
| 12 | 检查 `causal-learn` API | 多次 `import`/`inspect.signature` | 包名误写 `causal_learn` 与版本属性 | 先后出现 `ModuleNotFoundError`、`AttributeError`；确认正确包名为 `causallearn`，查看 `Chisq_or_Gsq` 源码 | 放弃把连续列交给 chisq/gsq，改用其他 CI 测试 |
| 13 | 稳健 PC/GES 复跑 | `pc(indep_test='fisherz','fastkci','kci','rcit')`，`ges` | 连续列；alpha .05/.01；GES BIC | GES `B1` 仅 `M3N--D9Q`、`B2` 无边；KCI变体只给不稳定单边（如 `B1` `C2M--A7K`/`C2M--M3N`，`B2` `A-G`/`V0--V3`等），α=.01 多消失 | KCI 不用于定论；GES-BIC 支持 `B1` 单边、`B2` 空图 |
| 14 | 类别变量专项 | `chi2_contingency`、`mutual_info_classif`、置换 MI、`MNLogit` | 8 分位分箱；随机置换种子 42 | 分箱 `p=.30–.95`；联合 MI 低于置换均值；MNLogit `p=.967/.498` | 确认 `TYPE` 与连续变量无可检测联合/边际关联 |
| 15 | 跨类别汇总与重尾拟合 | Fisher 合并、Cochran Q、Holm；`t` MLE/Shapiro | 全部 8/7 个 TYPE 组 | `B1` `M3N-D9Q` 固定效应 `r=.068,p=.00088,Holm=.0088,p_het=.89`；`C2M-A7K r=.048,p=.018,Holm=.16`；`C2M-D9Q r=-.042,p=.043,Holm=.34`；`B2` `A-G r=.047,p=.017,Holm=.25`，`D-E r=-.030,p=.125`，`B-D p_het=.014` | 确定 `B1` 主弱边和 `B2` 条件异质性重点；不再把 `B2` 全样本单边当稳固边 |
| 16 | 获取 LiNGAM 实现 | `python -m pip install lingam -q` | 联网包安装尝试 | 超过约 120 秒无输出，手动 Ctrl-C，退出码 1 | 没有使用 `lingam`；改为自写 FastICA 与 LAD 诊断 |
| 17 | FastICA/分布形态诊断 | `FastICA` 20 个随机种子；核密度峰度；固定自由度 t 与分位数比 | 标准化连续列；`whiten='unit-variance',fun='logcosh'`; B2 重尾 | `B1` 不同种子解差异大（SD 可达 0.74）；`B2` 解含 `V0↔V3` 反对称项和循环，ICA 出现不收敛警告；B2 分位数比接近拉普拉斯 | 放弃 ICA 结果作为图结论；保留 B2 的重尾/拉普拉斯近似假设 |
| 18 | 成对拉普拉斯轮廓定向 | 自定义 IRLS LAD `pair_delta` | B2/B1 全部连续变量对 | B2 成对 Δ：`A-G +.00055`（偏 A→G）、`D-E -.00062`（偏 E→D）；B1 结果方向幅度更小且近似随机；初版打印 `exp(delta)` 不是正确似然比 | 改用 `exp(n*delta)` 并以 bootstrap/零分布校准，不把未校准 Δ 当显著 |
| 19 | 方向零分布与 bootstrap | 独立 Laplace 模拟 300 对；每对 150 次行 bootstrap | n=2600；5 随机种子 | 零分布 Δ SD=.00033，95%区间约 `[-.00063,.00071]`；`A-G` 正方向 bootstrap 概率约 `.66` 且 CI 跨 0；`D-E` 偏 E→D 概率约 `.85` 且 CI 跨 0 | 全样本 `A-G`,`D-E` 方向均非决定性，保留为低置信度 |
| 20 | 子组方向筛查 | 对每个 TYPE 运行 LAD `pair_delta`，并行检查 `r` | B2 七个 TYPE 水平全部 15 对 | `p2h7` 中 `B-D r=-.193`、Δ 大幅偏向 D→B；`w8n1 C-D`、`l6v2 A-G` 等也有局部信号 | 不直接采信未校准子组 z；回到原始行做稳健性和多重校验 |
| 21 | `p2h7` B–D 稳健性/方向 | Pearson/Spearman/Kendall、缩尾、LOO、500 bootstrap、1000 置换、HSIC/dcor、LAD | `p2h7 n=387`；种子 0/3；rank 交互 | `r=-.193(p=.000129)`、`ρ=-.223(p=9.4e-6)`、缩尾 `-.227`、LOO `[-.206,-.174]`；偏相关控制其余连续列 `-.200(p=7.5e-5)`；Δ=-.01177，约 `exp(4.56)≈95` 倍似然偏 D→B；bootstrap D→B 概率 .874，95% CI `[-.040,+.008]` 跨 0；HSIC/dcor 也偏 D→B | 保留“p2h7 内 B–D 强条件关联、方向偏 D→B 但中等置信度”；不把点方向写成确定因果 |
| 22 | 全 TYPE 交互与全对筛选 | OLS/秩交互 `a~b*C(TYPE)`、`compare_f_test`、Holm | `B1` 10 对、`B2` 15 对；所有 7/8 组 | `B2` `B-D` 秩交互 `p=.00184`，Holm `q=.0276`；OLS 交互 `p=.0363`；其余 `B1` 最小 `p=.185`，q=1；`B2` 其余 q≥.90 | 决定只在 `B2` 将 `B-D` 条件关系作为核心；`B1` 无类别效应修饰证据 |
| 23 | 全序拉普拉斯搜索 | 自写 192 次 LAD + 枚举 720 个 6! 序 | B2 6 连续列，n=2600 | 最高序 `E→C→D→A→B→G`，但前 15 序的相对对数似然差均 `<0.6`；成对先后权重约 0.5–0.78（E before D=.745，A before G=.778） | 仅作方向辅助；不把无惩罚完整序当图，保留稀疏/多序不确定性 |
| 24 | 全局依赖与行位置复核 | 全局 `n*sum r²` χ²；偏相关控制行位置/其余连续变量 | B1/B2 全样本；p2h7 | B1 `χ²=22.03,df=10,p=.0149`；B2 `χ²=13.24,df=15,p=.584`；p2h7 `B-D` 控制行位置 `r=-.193,p=.000136`、控制 A,C,E,G `r=-.200,p=7.5e-5` | 确认 B1 有弱总体线性信号、B2 全样本无稳健；p2h7 关系不是行序或其他连续列造成 |
| 25 | PC 自助稳定性与子组图 | PC 连续列 300 次行 bootstrap；`p2h7` PC alpha=.1/.05/.01/.005 | B1 alpha=.05/.01；B2 alpha=.05/.01；p2h7 全连续列 | B1 α=.01 邻接频率 `M3N-D9Q .76, C2M-A7K .38, C2M-D9Q .32`；B2 α=.01 `A-G .45, D-E .16, B-D .10`；p2h7 仅 `B---D` 在所有阈值保留 | 用稳定性频率界定证据强弱；p2h7 只保留 B–D |
| 26 | 图形人工核查 | `matplotlib` scatter + `view_image` | B2 七个 TYPE 的 `B(y)` vs `D(x)` | `p2h7` 为负向伸展、其他组近圆/无线性带；生成 `_inspect_b2_B_D.png` | 支持条件关联的视觉核查，不替代统计；图像随后删除 |
| 27 | 残差与非线性质检 | LAD 斜率/MAE/kurtosis、HSIC置换、多项式 F 检验 | `p2h7` B,D；n=387；500 置换 | `B~D` MAE=1.033、kurt=4.92；`D~B` MAE=.620、kurt=1.51；HSIC 绝对依赖 p：B→D .302、D→B .762（两者未拒绝独立，D→B 更接近独立）；线性 R²=.0374，二次项额外 `p=.501`，三次项额外 `p=.110` | 线性近似足够；方向偏好仍非确证；保留潜在混杂/选择歧义 |
| 28 | 冻结答案与交付 | 多次 `apply_patch` 调用，最后成功写 `因果发现最终结论.md`；读取前 10 行验证；删除临时图 | 工作目录 | 最终文件 6292 字节；临时 `_patch_test.txt` 和 `_inspect_b2_B_D.png` 已删除 | 冻结最终结论，过程报告仅依据日志整理 |

## 7. 分支、冲突与稳健性

- **`B1` 的边数冲突**：名义显著性 `α=.05` 的 PC/相关分析提示 3 条弱边，但 Bonferroni/Holm、GES-BIC、KCI 和自助 PC 频率只稳健支持 `M3N—D9Q`；因此最终采用“主边 + 两条低置信度扩展”的分层表述，没有把 `C2M—A7K`、`C2M—D9Q` 写成确定边。
- **`B1` 的定向冲突**：PC 在若干阈值曾给出 `D9Q→C2M←A7K` 等箭头，但 `D9Q` 与 `A7K` 的边际相关 `r=.0064 (p=.754)`、条件于 `C2M` 的偏相关 `r=.0085 (p=.679)`，v-structure 信号极弱；8 种三边路径方向的轮廓似然差 `<0.06`，自助 PC 箭头也不稳定，故主动放弃任何确定方向。
- **`B2` 的全样本空图与子组强关联冲突**：全局检验 `p=.584`、GES-BIC 无边，与 `p2h7` 子组强相关并不矛盾；交互检验 `q=.0276` 及子组 PC 支持把 `B—D` 视为条件关系，而不是全样本均匀边。
- **`B2` 的碰撞/选择替代解释未排除**：边际上 `F` 与 B、D 及其他连续变量均独立；若 `B→F←D` 或存在潜在类 `U→F,B,D`，条件于 `F=p2h7` 也可诱导负相关。由于没有随机化、干预或外部机制信息，最终同时保留“`F` 的纯交互效应修饰”和“选择/潜在混杂”两条解释，而未静默选定其一。
- **全序搜索与成对结果一致性**：720 序搜索的 `E before D` 权重 0.745、`A before G` 权重 0.778，方向倾向与对应成对 LAD 的“偏 E→D”“偏 A→G”大致一致，但似然差极小、且没有稀疏惩罚，故没有把它们提升为确定边。
- **稳健性检查**：B1 组内方向一致性、自助 PC 频率；B2 `p2h7` 的 Pearson/Spearman/缩尾/LOO、控制其他连续变量和行位置、置换检验、方向 bootstrap、HSIC 置换、二次/三次项检验；全样本 bootstrap 与全局 χ²。这些检查均只加强“p2h7 B–D 条件依赖”而削弱“其他稳健边”的说法。

## 8. 错误、警告与返工

1. `openpyxl` 只读模式返回 `max_row/max_column=None`，在打印时触发 `TypeError`；改用普通模式并逐个单元格确认。
2. 第一次 `pandas.read_excel(..., header=None)` 把 `B1` 表头当作一条观测，导致列 dtype 被误报为 object、`K8V` 计数多出表头；随后用 `header=0` 重读并舍弃错误汇总。
3. `causal-learn` 首次导入误写 `causal_learn` 触发 `ModuleNotFoundError`；第二次访问 `causallearn.__version__` 触发 `AttributeError`；之后按包实际 API 运行。
4. `ges` 首次调用传入 `verbose=False` 触发 `TypeError: ges() got an unexpected keyword argument 'verbose'`；去掉该参数重跑。
5. `lingam` 安装长时间无输出，手动中断，未安装成功；之后采用自写 LAD/ICA 诊断并在报告中注明。
6. FastICA 在 B1 多个种子报未收敛警告，且解在不同种子间差异大；没有采用 ICA 的定向结果。
7. 早期对 B2 拟合拉普拉斯时，一次 `stats.kstest` 的 Laplace `scale` 参数写法不规范，得到无参考意义的小 p 值；后续没有据此作判断，改用固定自由度 t、分位数比、峰度和 LAD 模型诊断。该次错误输出未进入最终结论。
8. 一次交互公式使用 `'B ~ D * C(TYPE)'` 时，列名 `C` 与 patsy 的 `C()` 冲突，报 `'Series' object is not callable`；把列临时重命名为 `cA…cG,type_col` 后成功重跑。
9. 首次 `pair_delta` 表格把 `exp(delta)` 当作似然比，随后改为正确的 `exp(n*delta)` 并用零分布与 bootstrap 解释；报告保留的是修正后的数值。
10. 写出结果文件时 PowerShell 管道导致 `apply_patch` UTF-8 参数错误，随后尝试直接传参仍报 “last line of the patch must be *** End Patch”；最终改用 `codex.exe --codex-run-as-apply-patch` 直接传参成功。期间产生过临时 `_patch_test.txt`，已删除。
11. 临时检查图 `_inspect_b2_B_D.png` 仅用于 `view_image` 人工核查，已通过补丁删除，不属于最终交付物。

## 9. 冻结的最终答案（原文摘要）

### B1

- `K8V`：未发现与连续变量可检测的关联/效应；按边际证据视为孤立变量。
- `F4R`：与其余连续变量无可检测关系，孤立。
- 连续变量整体弱线性依赖（全局 `χ²=22.03, df=10, p=.0149`）。
- 最稳健候选无向边：`M3N — D9Q`，`r=+.067`，`p=.00088`，Bonferroni `p=.0088`；组内方向一致为正，自助 PC 邻接频率约 76%。
- 次级弱候选：`C2M — A7K`，`r=+.048`，`p=.018`，Bonferroni `p=.16`，自助 PC 约 38%。
- 边缘弱候选：`C2M — D9Q`，`r=-.042`，`p=.043`，Bonferroni `p=.34`，自助 PC 约 32%。
- 宽松骨架：`M3N — D9Q — C2M — A7K` 加孤立 `F4R`、`K8V`；严格 BIC 只剩 `M3N — D9Q`。
- 方向：**不可识别**；高斯线性模型只给出马尔可夫等价类，不能把任何箭头作为确定因果方向。

### B2（无表头，按列字母）

- `F`（类别列）：与 6 个连续变量边际独立（联合 Logit `p=.498`），没有简单主效应证据。
- 全样本连续变量没有稳健线性边：全局 `χ²=13.24, df=15, p=.584`；`A—G r=+.047,p=.0175,Bonf=.26`、`D—E r=-.030,p=.125` 仅为弱候选。
- 核心条件关系：`F=p2h7` 内 `B—D` 负关联，`n=387`，`r=-.193(p=.000129)`，Spearman `ρ=-.223(p=9.4e-6)`，控制其余连续列 `r=-.200(p=7.5e-5)`；其他组相关近 0；秩交互 `p=.00184`，Holm `q=.0276`。
- 条件方向：重尾/拉普拉斯独立噪声诊断偏向 `D → B`（轮廓似然优势约 4.56，似然比约 95:1；方向 bootstrap 概率约 87%，区间跨 0；HSIC/距离相关亦偏 D→B），但仅为**中等、非决定性**。
- 最简解释：在无未测混杂、因果充分且线性假设下，`D → B` 受 `F="p2h7"` 效应修饰（`D×F → B`）。同时保留 `B→F←D` 碰撞/选择或潜在类 `U→F,B,D` 导致条件依赖的替代解释。
- 未确认其他连续边：`A—G`、`D—E` 的方向倾向仅弱偏 `A→G`、`E→D`，均未达稳健证据标准。

## 10. 禁止补做声明

本报告没有为了补全信息而重新运行任何代码、统计、数据处理、绘图、搜索或分析。上面所有数值均来自第一阶段实际终端输出或已保存的 `因果发现最终结论.md`；未记录的文件哈希、Python/部分库精确版本、文档属性、精确时间等保持为不知道/未记录。

## 11. 交付物

| 文件/路径 | 性质 | 状态 |
|---|---|---|
| `type_column_causal_blind.xlsx` | 原始输入工作簿 | 未修改 |
| `因果发现最终结论.md` | 第一阶段冻结的结果文件，原始分析结论 | 保留，未修改；6292 字节 |
| `因果发现过程报告.md` | 本报告，报告阶段的整理文本 | 报告阶段交付物；其内容来自第一阶段日志与结果，不含新计算 |
| `_inspect_b2_B_D.png` | 第一阶段临时散点检查图 | 曾由 matplotlib 生成并用 `view_image` 查看，随后删除，不在最终目录 |
| `_patch_test.txt` | 写入结果时的临时补丁测试文件 | 曾创建，随后删除，不在最终目录 |
| Python 脚本/日志文件 | 第一阶段所有分析均通过 PowerShell 内联 Python 执行 | 没有保存 `.py` 脚本或独立 `.log` 文件；可复核信息为调用参数和终端输出记录 |