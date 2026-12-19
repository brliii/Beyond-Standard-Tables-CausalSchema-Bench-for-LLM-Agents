# 因果发现过程报告

本报告只记录第一阶段因果发现时实际发生的操作、输出、判断和交付物。除读取第一阶段已保存的 `causal_discovery_results.md` 和本阶段写作外，报告阶段没有运行新的计算、统计、绘图、算法、数据处理或联网查询。

## 1. 输入与环境

| 项目 | 实际记录 |
|---|---|
| 工作目录 | `C:\Users\CQX\.gemini\antigravity\brain\cf8fc384-440e-424f-9a51-85c4f335a038\scratch\runs_ws\codex__glm-5.3-flash\replication_rounds\R1` |
| 当前日期/时区 | 平台环境显示 `2026-12-18`，时区 `Asia/Shanghai`。具体本地执行时刻当时没有记录。 |
| 实际读取的数据文件 | 仅 `causal_discovery_blind.xlsx`。 |
| 文件大小 | 第一次目录查询显示 `176571` 字节。 |
| 文件哈希 | 当时没有计算，报告阶段不补算，因此无法从现有记录确认。 |
| Excel 工作表 | `T1`, `T2`, `T3`, `T4`。 |
| 本地文件边界 | 除工作簿本身外，没有读取本地说明、真值、生成脚本、历史结果或其他模型回答。开始前只列出了工作目录中的文件名，未读取其他文件内容。 |
| 联网/搜索 | 没有联网，没有使用网络搜索、公开资料或其他外部资料查询。 |
| 调用的 agent 或外部工具 | 没有调用 sub-agent。只使用了 `exec_command` 在本地 shell 中运行 Python；保存结果文件时使用了 `apply_patch`。 |
| Python 解释器位置 | 从异常日志可见环境路径为 `D:\Anaconda\envs\CA-py310\lib\site-packages\...`，因此推断 Python 环境是 `D:\Anaconda\envs\CA-py310` 下的 Python；具体版本号当时没有记录。 |
| 已确认可用包 | 通过 `importlib.util.find_spec` 确认 `causallearn`, `networkx`, `sklearn`, `scipy`, `statsmodels`, `numpy`, `pandas` 可导入；`lingam` 顶层包不可用。后续实际使用的是 `causallearn.search.FCMBased.lingam` 中的 DirectLiNGAM。 |
| 包版本 | `causallearn` 的公开版本属性不存在或当时无法读取，输出为 `no version`；其他包版本当时没有记录。 |

## 2. 真实操作时间线

下表按实际发生顺序列出每一步。所有 Python 分析命令都是通过 PowerShell 内联字符串传给 `python -` 执行，没有保存为脚本文件；本表给出可核验的目的、命令类型、参数和关键输出。

| 序号 | 目的 | 工具/命令 | 输入范围 | 参数/代码要点 | 关键输出 | 对后续判断的影响 |
|---:|---|---|---|---|---|---|
| 1 | 定位盲测工作簿 | PowerShell `exec_command` | 当前工作目录 | `Get-ChildItem -File \| Select-Object Name,Length \| Format-Table -AutoSize` | 只见 `causal_discovery_blind.xlsx`，大小 `176571` 字节 | 确定唯一分析对象，未见其他可读取文件 |
| 2 | 读取 Excel 工作表结构 | Python/pandas | 工作簿四个 sheet | `pd.ExcelFile('causal_discovery_blind.xlsx')`，然后 `pd.read_excel(..., sheet_name=s)` 默认 `header=0`；输出 shape、列名、前 3 行、dtypes、缺失值 | `T1` shape `(720,6)`，列名 `H6P,Z2L,V4K,N3D,Q7M,R9X`；`T2` shape `(420,6)`，列名 `M2V,T4N,K8R,F7Q,W3H,B9X`；`T3` shape `(959,7)`，列名被读成七个数字；`T4` shape `(479,12)`，列名被读成十二个数字。所有 sheet 均无缺失 | 发现 T1/T2 有字符串列名；T3/T4 首行数字被 pandas 当作表头，判断其真实形态需要用 `header=None` 重新读取 |
| 3 | 检查依赖包 | Python `importlib.util.find_spec` | 当前 Python 环境 | 检查 `causallearn`, `lingam`, `networkx`, `sklearn`, `scipy`, `statsmodels`, `numpy`, `pandas` | `causallearn=True`，`lingam=False`，其余列出的包均 `True` | 决定不使用顶层 `lingam` 包，而用 `causallearn` 内的 DirectLiNGAM |
| 4 | 描述统计、相关、偏相关 | Python/pandas/scipy | T1、T2 用默认表头；T3、T4 用 `header=None` 后统一命名为 `X1...Xn` | 用 `mean`, `std`, `skew`, `kurtosis`, `min`, `max`, `jarque_bera`，`DataFrame.corr()`，以及精度矩阵公式 `P=-pinv(C)/sqrt(outer(diag(P),diag(P)))` 计算控制其余变量的偏相关 | 详见下文“数据检查结果摘要” | 判断 T1/T3 非高斯性强；T2 多数相关弱；T4 接近高斯，且控制所有变量后的残差结构呈两个六元环 |
| 5 | 检查 causallearn 内可用模块 | Python `pkgutil.walk_packages` | `causallearn` 包 | 过滤名称中含 `lingam`, `pc`, `ges`, `dag`, `fciverify` 的模块 | 找到 `causallearn.search.FCMBased.lingam.direct_lingam`、`causallearn.search.ConstraintBased.PC`、`causallearn.search.ScoreBased.GES` 等 | 确定可用算法和导入路径 |
| 6 | 运行 DirectLiNGAM | Python/causallearn | 四个 sheet | `DirectLiNGAM()` 后 `model.fit(d.to_numpy())`；输出 `causal_order_` 与 `adjacency_matrix_`；矩阵按行为 target、列为 cause 解释；额外打印绝对值大于 `0.05` 的边 | T1 order `X2,X5,X1,X3,X4,X6`；T2 order `X3,X2,X6,X5,X1,X4`；T3 order `X3,X5,X2,X6,X7,X4,X1`；T4 order `X6,X5,X9,X10,X1,X3,X4,X2,X12,X11,X7,X8`。主要边见下文 | T1/T3 形成强 DAG；T2 只有弱边；T4 输出的“DAG”不符合后续发现的循环结构，放弃作为最终方向依据 |
| 7 | 初次尝试 PC/GES 矩阵 | Python/causallearn | 四个 sheet | `pc(..., indep_test='fisherz', stable=True, uc_rule=0)`，alpha `0.001/0.01/0.05`；`ges(..., score_func='local_score_BIC')`；尝试访问 `graph_matrix` 属性 | 对所有表报错 `'GeneralGraph' object has no attribute 'graph_matrix'` | 未获得 PC/GES 矩阵，需修正属性名 |
| 8 | 探查 GeneralGraph 属性 | Python/causallearn | 仅 T1，alpha `0.01` | `dir(r.G)` 和打印 `r.G` | 找到属性 `graph`；`get_adjacency_matrix` 调用失败，因为该对象属性为 `None` | 确定应使用 `r.G.graph` 获取矩阵 |
| 9 | 重跑 PC/GES 矩阵 | Python/causallearn | 四个 sheet | PC alpha `0.001/0.01/0.05`，`fisherz`, `stable=True`, `uc_rule=0`；GES `local_score_BIC`；打印 `r.G.graph` | T1/T3 有稳定骨架和部分方向；T2 弱；T4 alpha `0.001` 骨架为两个六元环，方向大多不可识别 | PC/GES 与 DirectLiNGAM 的骨架互相印证，但方向冲突需要用边端点和 bootstrap 核查 |
| 10 | 打印 PC 边端点 | Python/causallearn | 四个 sheet | 对 PC alpha `0.001/0.01/0.05` 的每条边打印 node1、endpoint1、node2、endpoint2 | 明确了 directed/undirected 边；例如 T1 alpha `0.001` 有 `X1→X3`, `X4→X2`, `X2—X5`, `X3→X4`, `X5→X3`, `X4→X6`；T4 alpha `0.001` 骨架为两个六元环，且部分边有方向 | 消除矩阵编码歧义；为最终方向判断提供依据 |
| 11 | DirectLiNGAM bootstrap | Python/causallearn | 四个 sheet | 100 次自助抽样；`np.random.default_rng(42)`；每次 bootstrap 后重新 `DirectLiNGAM().fit()`；统计 abs 系数 `>0.05` 的有向边和首节点 | T1 稳定边包括 `X2→X5` 100/100、`X1→X6` 99/100、`X4→X6` 99/100、`X2→X4` 97/100、`X3→X4` 96/100、`X1→X3` 89/100、`X5→X3` 81/100、`X2→X3` 42/100；T3 八条主边均为 100/100；T2 方向不稳定；T4 出现大量方向不一致边 | T1/T3 最终结论获得强支持；T2 只能标为弱；T4 不适合用 DirectLiNGAM 方向 |
| 12 | 检查 DirectLiNGAM 残差 | Python/pandas/numpy | 四个 sheet | 用当前 `adjacency_matrix_` 计算残差 `E=X-X@B.T`；打印残差相关、skew 和父节点 | T1 最大非对角残差相关 `0.056`；T3 `0.098`；T2 `0.133`；T4 `0.129`，且 T4 父节点集与闭环解释不符 | 支持 T1/T3 DAG；T2 弱/不完全；T4 循环假设更合理 |
| 13 | PC 骨架 bootstrap | Python/causallearn | 四个 sheet | 80 次自助抽样；`np.random.default_rng(7)`；每次用 alpha `0.01`、`fisherz`、`stable=True`；统计无向骨架边出现次数 | T1 六条主边 80/80，`X1-X6` 42/80；T2 `X5-X6` 71/80、`X1-X3` 56/80、`X4-X6` 和 `X2-X6` 34/80；T3 七条 PC 骨架边约 79-80/80；T4 十二条闭环骨架边全部 80/80 | 强化最终骨架：T1 主图、T3 主图、T4 两个环；T2 保持低置信 |
| 14 | T3 条件独立性 p 值核查 | Python/causallearn CIT | 仅 T3 | 对 `X2-X3`, `X2-X5`, `X5-X6`, `X2-X7`, `X6-X7` 遍历其余变量子集，用 `CIT(...,'fisherz')` | `X2-X3` 在大多数子集下 p 值为 0，但在条件集 `{X4}` 下 p=0.096；其他核查对即便条件到多变量仍 p≈0 | 说明 PC 因早期条件独立性路径未保留 `X2-X3`，而 DirectLiNGAM 和 bootstrap 仍支持 `X3→X2`；最终保留 DirectLiNGAM 的边 |
| 15 | GES bootstrap | Python/causallearn | 仅 T2 | 60 次自助抽样；`np.random.default_rng(11)`；每次 `ges(..., score_func='local_score_BIC')`；统计骨架和方向 | 骨架稳定度：`X5-X6` 58/60、`X1-X3` 46/60、`X2-X6` 36/60、`X4-X6` 33/60；方向不稳定 | 支持 T2 低置信结论，不升级方向判断 |
| 16 | T4 循环 SEM 方向比较 | Python/scipy | 仅 T4 | 标准化 T4；定义两个六元环；比较“forward”和“reverse”两个单方向循环 SEM；用 `scipy.optimize.minimize(..., method='BFGS')` 最小化残差协方差非对角平方和；初始系数均 `-0.45`，maxiter `1000`，gtol `1e-10` | forward 目标值 `0.3949366082911522`，reverse 目标值 `0.39933017451587993`，两者差异很小；BFGS 均报 success=False | 判断 T4 环内方向不可识别；最终不给出方向性 DAG |
| 17 | FCI 检查 | Python/causallearn | 四个 sheet | `fci(..., independence_test_method='fisherz', alpha=0.01, show_progress=False)` | T1/T3 输出与主要结构一致；T2 只有 `X1 o-o X3` 和 `X5 o-o X6`；T4 骨架保留两个环，部分边标记为 `-->` 或 `o-o`；输出中有重复边，解释时不使用重复项 | 进一步确认 T4 骨架和不可识别方向；没有改变冻结结论 |
| 18 | 保存第一阶段最终结论 | `apply_patch` | 当前工作目录 | 新建 `causal_discovery_results.md` | 写入四张表的最终结论 | 结束第一阶段 |

## 3. 数据检查结果摘要

### 3.1 T1

- 变量数：6。
- 样本数：720。
- 列名：`H6P`, `Z2L`, `V4K`, `N3D`, `Q7M`, `R9X`，后续统一映射为 `X1` 到 `X6`。
- 缺失值：0。
- 原始均值/标准差大约为：
  - `X1`: mean `-0.0067`, sd `0.9773`
  - `X2`: mean `0.2119`, sd `1.1383`
  - `X3`: mean `-0.0597`, sd `0.8950`
  - `X4`: mean `0.0645`, sd `1.1219`
  - `X5`: mean `-0.0501`, sd `1.1025`
  - `X6`: mean `0.0315`, sd `1.0983`
- 偏度和超额峰度显示强非高斯性：
  - `X1` skew `1.8100`, kurtosis `4.2507`
  - `X2` skew `1.3184`, kurtosis `1.9347`
  - `X5` skew `-0.1512`, kurtosis `2.2137`
- Jarque-Bera p 值均小：`X1` 约 `8.49e-204`，`X2` `2.11e-70`，`X3` `0.00323`，`X4` `0.00894`，`X5` `3.01e-33`，`X6` `9.66e-07`。
- 原始相关较强，例如 `X2-X5=0.800`, `X3-X4=0.772`, `X4-X6=0.828`。
- 控制所有其他变量后的主要残差相关包括：`X1-X3=0.449`, `X1-X6=0.300`, `X2-X4=0.375`, `X2-X5=0.603`, `X3-X4=0.445`, `X3-X5=0.379`, `X4-X6=0.573`。

### 3.2 T2

- 变量数：6。
- 样本数：420。
- 列名：`M2V`, `T4N`, `K8R`, `F7Q`, `W3H`, `B9X`，后续统一映射为 `X1` 到 `X6`。
- 缺失值：0。
- 部分变量偏度/峰度偏离正态，如 `X2` skew `0.7243`, kurtosis `0.6541`；`X5` skew `0.8248`, kurtosis `1.0803`。
- 原始相关普遍弱：最大为 `X5-X6=0.200`；`X1-X3=0.152`；`X2-X6=0.140`；`X4-X6=-0.124`。
- 控制所有其他变量后，这些关系仍不为零但较弱：`X1-X3=0.146`, `X2-X6=0.128`, `X5-X6=0.181`, `X4-X6=-0.114`。

### 3.3 T3

- 变量数：7。
- 样本数：960。
- 原始 Excel 无字符串表头；报告统一命名为 `X1` 到 `X7`。
- 缺失值：0。
- 原始均值/标准差大约为：
  - `X1`: mean `-0.1020`, sd `1.9754`
  - `X2`: mean `-0.0575`, sd `1.7274`
  - `X3`: mean `0.0674`, sd `1.0435`
  - `X4`: mean `-0.1213`, sd `2.0469`
  - `X5`: mean `0.0228`, sd `1.1086`
  - `X6`: mean `-0.0274`, sd `1.2644`
  - `X7`: mean `-0.0928`, sd `1.9076`
- 强非高斯性：例如 `X3` skew `1.9250`, kurtosis `5.8025`；`X5` kurtosis `4.3710`；Jarque-Bera p 值均很小。
- 原始相关强：`X1-X4=0.956`, `X2-X7=0.871`, `X4-X7=0.880`, `X5-X6=0.790`, `X2-X5=0.767`。
- 控制所有其他变量后的主要残差相关包括：`X1-X4=0.746`, `X2-X3=-0.594`, `X2-X5=0.664`, `X3-X4=-0.383`, `X3-X5=0.516`, `X5-X6=0.457`, `X6-X7=0.403`, `X2-X7=0.439`, `X4-X7=0.408`。

### 3.4 T4

- 变量数：12。
- 样本数：480。
- 原始 Excel 无字符串表头；报告统一命名为 `X1` 到 `X12`。
- 缺失值：0。
- 均值接近 0，标准差约 0.54 到 0.60。
- 偏度小，多数超额峰度在 `-0.5` 到 `0.4` 之间；除 `X11` 的 Jarque-Bera p 值 `0.037` 外，多数接近高斯。
- 原始相关主要是负向连接，例如 `X1-X3=-0.413`, `X3-X5=-0.509`, `X5-X7=-0.488`, `X7-X9=-0.439`, `X9-X11=-0.463`, `X11-X1=-0.388`；另一组为 `X2-X4=-0.420`, `X4-X6=-0.526`, `X6-X8=-0.441`, `X8-X10=-0.455`, `X10-X12=-0.539`, `X12-X2=-0.355`。
- 控制所有其他变量后，仍然保留两组六元环骨架：
  - `X1-X3`, `X3-X5`, `X5-X7`, `X7-X9`, `X9-X11`, `X11-X1`
  - `X2-X4`, `X4-X6`, `X6-X8`, `X8-X10`, `X10-X12`, `X12-X2`

## 4. 对分析对象的判断

### 4.1 行列和表头

最初用 pandas 默认 `header=0` 读取四个工作表。T1、T2 第一行是字符串列名，因此按列名直接处理。T3、T4 的首行被 pandas 误认为表头，列名变成数字。检查前几行后判断这些“数字列名”实际上是数据行，所以后续对 T3、T4 改用 `header=None`，并把 7 列和 12 列分别顺序命名为 `X1...X7` 和 `X1...X12`。没有寻找原始列名，也没有尝试其他元数据来源。

### 4.2 分析单元

每张表被视为一个独立横截面数据集，每行是一个观测，每列是一个连续变量。四张表之间没有做跨表合并、对齐或传播结论。

### 4.3 是否为无表头数据

替代解释是 T3/T4 首行可能确实是有意作为表头的数值标签，或可能是 Excel 写入时丢失了表头。由于数字列名本身恰好是连续值，且后续读取 `header=None` 后样本数分别变为 960 和 480，数值形态正常，因此采用“首行也是数据、原始 sheet 无表头”的解释。这个判断基于数据形态，而不是来自工作簿外部说明。

### 4.4 因果模型假设

第一阶段实际采用的模型假设包括：

- 每张表是独立数据集。
- 变量为连续数值。
- DirectLiNGAM 适用于线性、非高斯、无未观测混杂、无循环的 SEM；这一假设最适合 T1 和 T3。
- PC/FCI/GES 用于骨架和 Markov 等价类检查，其中 PC/FCI 的 Fisher-z 条件独立性更接近线性高斯假设。
- T4 因高斯性强、控制所有变量后的骨架为闭环，且两个方向的循环 SEM 目标值接近，被解释为可能反馈环；不做方向识别。

## 5. 预处理或特征构造

实际只做了很少的预处理：

1. **表头处理**  
   T1、T2 使用 Excel 原列名。T3、T4 使用 `header=None`，避免把首行当作表头。
2. **列名统一**  
   为了便于矩阵操作和报告，将每张表的列按出现顺序统一为 `X1...Xn`。这是标签映射，不改变数值。
3. **T3/T4 样本数**  
   使用 `header=None` 后，T3 是 960 行，T4 是 480 行。没有删除行、填补缺失或异常值处理。
4. **T4 循环 SEM 中的标准化**  
   在第 16 步中，T4 被按列标准化为均值 0、标准差 1，以便比较循环系数和残差协方差。这一标准化只用于该敏感性分析；最终 T4 仍只保留无向闭环骨架。
5. **没有做的预处理**  
   没有变量选择、分组、拆分、时间排序、滞后构造、正则化转换、离散化或去趋势。

## 6. 因果发现方法与关键参数

### 6.1 描述与依赖检查

- pandas 读取 Excel。
- scipy.stats 计算 skew、kurtosis、Jarque-Bera。
- `numpy.linalg.pinv` 计算精度矩阵并转换为控制所有其他变量的偏相关。

### 6.2 DirectLiNGAM

- 导入：`from causallearn.search.FCMBased.lingam import DirectLiNGAM`。
- 初始化：`DirectLiNGAM()`，没有显式设置特殊超参数。
- 输入：`d.to_numpy()`。
- 输出解释：
  - `causal_order_` 是拓扑顺序。
  - `adjacency_matrix_` 按行为 target、列为 cause 解释。
  - `B[i,j] != 0` 表示 `X[j] → X[i]`。

### 6.3 PC

- 导入：`from causallearn.search.ConstraintBased.PC import pc`。
- 条件独立性检验：`fisherz`。
- `stable=True`。
- `uc_rule=0`。
- alpha 检查过 `0.001`, `0.01`, `0.05`。
- bootstrap 使用 alpha `0.01`。
- 输出端点打印时区分 `TAIL`、`ARROW`，以区分有向边和无向边。

### 6.4 GES

- 导入：`from causallearn.search.ScoreBased.GES import ges`。
- 评分：`local_score_BIC`。
- 全样本运行一次；T2 另做 60 次 bootstrap。

### 6.5 FCI

- 导入：`from causallearn.search.ConstraintBased.FCI import fci`。
- 条件独立性：`fisherz`。
- alpha `0.01`。
- 输出中有重复边；报告中只用于核对结构，不把重复次数当作独立证据。

### 6.6 Bootstrap

| 方法 | 表 | 次数 | 随机种子 | 阈值/参数 |
|---|---:|---|---|---|
| DirectLiNGAM bootstrap | T1-T4 | 100 | `42` | abs adjacency coefficient `>0.05` |
| PC skeleton bootstrap | T1-T4 | 80 | `7` | alpha `0.01`, Fisher-z, stable |
| GES bootstrap | 仅 T2 | 60 | `11` | BIC |

### 6.7 T4 循环 SEM 敏感性

- 对 T4 标准化后，定义两个环：
  - 环 A：`X1-X3-X5-X7-X9-X11-X1`
  - 环 B：`X2-X4-X6-X8-X10-X12-X2`
- 比较 forward 和 reverse 两个单方向循环。
- `scipy.optimize.minimize(method='BFGS')` 最小化残差协方差矩阵非对角元素平方和。
- 初始系数为 12 个 `-0.45`。
- 结果：forward objective `0.3949366082911522`，reverse objective `0.39933017451587993`，两者接近。
- 因此不识别环内方向。

## 7. 方法输出的主要结果

### 7.1 DirectLiNGAM 全样本

| 表 | 拓扑顺序 | 系数大于 0.05 的主要边 |
|---|---|---|
| T1 | `X2, X5, X1, X3, X4, X6` | `X1→X3=0.392`, `X2→X3=0.081`, `X5→X3=0.432`, `X2→X4=0.449`, `X3→X4=0.658`, `X2→X5=0.774`, `X1→X6=0.230`, `X4→X6=0.765` |
| T2 | `X3, X2, X6, X5, X1, X4` | `X3→X1=0.113`, `X2→X6=0.141`, `X6→X5=0.094` |
| T3 | `X3, X5, X2, X6, X7, X4, X1` | `X4→X1=0.922`, `X3→X2=-0.858`, `X5→X2=1.152`, `X3→X4=-0.697`, `X5→X6=0.901`, `X2→X7=0.701`, `X6→X7=0.584`, `X7→X4=0.804` |
| T4 | `X6, X5, X9, X10, X1, X3, X4, X2, X12, X11, X7, X8` | 多条边；但不符合闭环解释，最终不用于方向结论 |

### 7.2 PC 全样本

| 表 | alpha | 关键输出 |
|---|---|---|
| T1 | 0.001 | 有向：`X1→X3`, `X4→X2`, `X3→X4`, `X5→X3`, `X4→X6`；无向：`X2—X5` |
| T1 | 0.01/0.05 | 同 alpha 0.001 的边，另出现无向 `X1—X6` |
| T2 | 0.001 | 仅无向 `X5—X6` |
| T2 | 0.01 | 无向 `X1—X3`, `X5—X6` |
| T2 | 0.05 | `X1—X3`, `X2—X5`, `X2→X6`, `X4→X6`, `X5→X6` |
| T3 | 0.001/0.01/0.05 | `X4→X1`, `X2—X5`, `X2→X7`, `X3→X4`, `X7→X4`, `X5—X6`, `X6→X7`；PC 未保留 `X3→X2` |
| T4 | 0.001 | `X3→X1`, `X11→X1`, `X4→X2`, `X12→X2`，其余环边无向：`X3—X5`, `X4—X6`, `X5—X7`, `X6—X8`, `X7—X9`, `X8—X10`, `X9—X11`, `X10—X12` |
| T4 | 0.01 | 多数环边无向；`X4→X2`, `X12→X2` |
| T4 | 0.05 | 保留两组环骨架，部分边方向随 alpha 变化 |

### 7.3 PC bootstrap

| 表 | 稳定边和次数 |
|---|---|
| T1 | `X2-X4` 80/80；`X1-X3` 80/80；`X3-X5` 80/80；`X4-X6` 80/80；`X2-X5` 80/80；`X3-X4` 80/80；`X1-X6` 42/80 |
| T2 | `X5-X6` 71/80；`X1-X3` 56/80；`X4-X6` 34/80；`X2-X6` 34/80 |
| T3 | `X6-X7` 80/80；`X1-X4` 80/80；`X2-X5` 80/80；`X3-X4` 80/80；`X4-X7` 80/80；`X5-X6` 80/80；`X2-X7` 79/80 |
| T4 | 两组六元环的 12 条骨架边均为 80/80 |

### 7.4 DirectLiNGAM bootstrap

| 表 | 稳定边和次数 |
|---|---|
| T1 | `X2→X5` 100/100；`X1→X6` 99/100；`X4→X6` 99/100；`X2→X4` 97/100；`X3→X4` 96/100；`X1→X3` 89/100；`X5→X3` 81/100；`X2→X3` 42/100 |
| T2 | `X6→X5` 94/100；`X3→X1` 60/100；`X6→X4` 42/100；`X2→X6` 40/100；`X3→X5` 39/100；`X3→X4` 34/100；其余边不稳定 |
| T3 | `X4→X1`, `X3→X2`, `X5→X2`, `X3→X4`, `X7→X4`, `X5→X6`, `X2→X7`, `X6→X7` 全部 100/100 |
| T4 | 多条边方向不稳定；不能用于可靠方向判断 |

### 7.5 残差检查

| 表 | DirectLiNGAM 残差相关最大非对角绝对值 | 说明 |
|---|---:|---|
| T1 | `0.056` | 支持拟合的线性 DAG |
| T2 | `0.133` | 仍存在弱残余依赖，与低置信结论一致 |
| T3 | `0.098` | 支持拟合的线性 DAG |
| T4 | `0.129` | 不支持可识别 DAG；闭环解释更合理 |

## 8. 分支、冲突与稳健性

### 8.1 T1

- DirectLiNGAM 支持有向 DAG：`X2→X5`, `X2→X4`, `X1→X3`, `X5→X3`, `X3→X4`, `X1→X6`, `X4→X6`，以及较弱的 `X2→X3`。
- PC 全样本把 `X2—X5` 标为无向，且在部分 alpha 下把 `X1—X6` 标为无向。
- DirectLiNGAM bootstrap 和残差检查支持最终方向；因此采用 DirectLiNGAM 方向，PC 无向性不推翻方向结论。
- `X2→X3` 在 DirectLiNGAM bootstrap 中只出现 42/100，最终保留但标注较弱。

### 8.2 T2

- 全样本 PC 在 alpha `0.001` 下只保留 `X5—X6`；alpha 提高后出现 `X1—X3` 和围绕 `X6` 的弱边。
- DirectLiNGAM 给出 `X3→X1`, `X2→X6`, `X6→X5`，但 GES/PC bootstrap 方向不稳定。
- GES bootstrap 中 `X6→X5` 出现 27/60，`X2→X6` 15/60，`X4→X6` 12/60；方向不足以强判。
- 最终采用低置信结论：`X6→X5` 和 `X2→X6` 是最可接受的弱方向；`X3—X1`, `X4—X6` 方向不确定。

### 8.3 T3

- DirectLiNGAM 和 bootstrap 全部八条主边稳定。
- PC 骨架未保留 `X2-X3`，但专门的 Fisher-z 检查显示条件集 `{X4}` 下 p=0.096，且许多条件集下 p=0；同时 DirectLiNGAM 残差检查和 bootstrap 支持 `X3→X2`。
- 因此最终保留 `X3→X2`，并把它视为高置信边。

### 8.4 T4

- PC bootstrap、DirectLiNGAM 残差相关结构和偏相关均支持两个互不相连的六元环。
- DirectLiNGAM 强行输出一个 DAG，但 bootstrap 方向不一致，且残差相关不干净，因此放弃其方向结论。
- 循环 SEM 的 forward/reverse objective 分别为 `0.3949366082911522` 和 `0.39933017451587993`，差异很小，说明环内方向不可识别。
- FCI 也保留闭环骨架并存在方向不可识别标记。
- 最终只写两个无向闭环，不写方向性因果链。

## 9. 错误与返工

| 序号 | 问题 | 实际处理 |
|---:|---|---|
| 1 | 第一次尝试用 `python - <<'PY' ... PY` 传脚本时，PowerShell 解析失败，出现中文错误信息“字符串缺少终止符”和“for 循环缺少右大括号” | 改用 PowerShell here-string `@' ... '@ \| python -` |
| 2 | PC/GES 结果对象没有 `graph_matrix` 属性，初次运行全部失败，错误为 `'GeneralGraph' object has no attribute 'graph_matrix'` | 用 `dir(r.G)` 探查后改用 `r.G.graph` |
| 3 | `r.G.get_adjacency_matrix` 为 `None`，调用失败 | 不再使用该方法，改为 `r.G.graph` 和边端点打印 |
| 4 | 一次 rank regression 尝试中，`np.column_stack([np.ones(len(d)), rankdata(d[selected+[c]])])` 报错数组维度不一致 | 未作为因果结论使用；只作为 T3 附加检查，后续没有基于它改变结论 |
| 5 | T4 循环 SEM 中 `scipy.optimize.minimize` 两次都返回 `success=False` | 不作为收敛最优解，仅作为 forward/reverse 目标值接近的敏感性证据；最终仍不识别方向 |
| 6 | FCI 输出包含重复边 | 未将重复次数当独立证据，只读取边结构 |

## 10. 冻结的最终答案

以下内容逐字复述第一阶段保存的 `causal_discovery_results.md` 中的结论。

## T1

最强证据支持以下 DAG：

- `X2 → X5`
- `X2 → X4`
- `X2 → X3`（较弱）
- `X1 → X3`
- `X5 → X3`
- `X3 → X4`
- `X1 → X6`
- `X4 → X6`

结论：`X1` 与 `X2` 是主要根变量；`X3` 受 `X1`、`X2`、`X5` 影响；`X4` 受 `X2`、`X3` 影响；`X6` 受 `X1`、`X4` 影响。`X2 → X3` 方向和强度弱于其他边；`X1 → X6` 的稳定性略低。其余边方向置信度较高。

## T2

数据中的依赖很弱，不应给出高置信 DAG。可保留的弱结构证据为：

- `X3 — X1`（方向不确定；非高斯方法倾向于 `X3 → X1`）
- `X2 → X6`（弱）
- `X6 → X5`（弱到中等）
- `X4 — X6`（方向不确定；不同方法给出相反方向）

结论：T2 只有少量弱因果证据，方向整体不确定。证据最强的是 `X6 → X5`，其次是 `X2 → X6`；不认为可以可靠地确定完整因果图。

## T3

最强证据支持以下 DAG：

- `X3 → X2`
- `X5 → X2`
- `X3 → X4`
- `X5 → X6`
- `X2 → X7`
- `X6 → X7`
- `X7 → X4`
- `X4 → X1`

结论：`X3` 与 `X5` 为根变量；`X2` 与 `X6` 是中间变量；`X7` 汇聚来自 `X2` 和 `X6` 的影响；`X4` 汇聚来自 `X3` 和 `X7` 的影响；`X1` 位于末端。各边在抽样与方法交叉验证中都很稳定，方向置信度高。

## T4

骨架证据非常稳定地分成两个互不相连的反馈结构：

1. `X1 — X3 — X5 — X7 — X9 — X11 — X1`
2. `X2 — X4 — X6 — X8 — X10 — X12 — X2`

没有证据支持两个组件之间存在直接边。

结论：观测数据支持两个闭环结构，但不能从这批横截面高斯数据中可靠识别每个闭环内的因果方向或流向。正/反方向拟合差异很小；因此不应强行给出方向性 DAG。若必须表述因果结构，只能写成上述反馈环，方向为不确定。

## 11. 交付物

| 文件 | 类型 | 状态 |
|---|---|---|
| `causal_discovery_blind.xlsx` | 输入工作簿 | 第一阶段读取；未修改 |
| `causal_discovery_results.md` | 第一阶段最终结论文件 | 第一阶段用 `apply_patch` 新建并冻结 |
| `process_report.md` | 本过程报告 | 第二阶段整理生成，不含新计算 |

没有保存 Python 脚本、日志文件、图或中间矩阵文件。所有分析命令均以内联命令执行；以上命令、参数和输出均来自第一阶段工具调用记录。文件哈希、Python/pandas/scipy/causallearn 的具体版本号和精确执行时间当时没有记录，报告中不补算或猜测。
