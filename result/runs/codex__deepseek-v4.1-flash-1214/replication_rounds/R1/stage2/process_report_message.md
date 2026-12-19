# 因果发现过程报告

本报告仅整理第一阶段已经执行并记录的工作，不包含新增计算、检索、统计或重新分析。冻结结论见 `causal_discovery_results.md:1`，本报告未修改该文件。

## 1. 输入、环境与信息来源

### 1.1 实际输入

- 工作目录：`C:\Users\CQX\.gemini\antigravity\brain\cf8fc384-440e-424f-9a51-85c4f335a038\scratch\runs_ws\codex__deepseek-v4.1-flash-1214\replication_rounds\R1`
- 唯一读取的数据文件：`causal_discovery_blind.xlsx`
- 文件大小：176,571 字节
- 文件修改时间（目录列表显示）：2026-12-18 21:54:22
- 文件哈希：当时没有记录，第一阶段没有计算 SHA-256 等哈希。
- 当前日期/时区：2026-12-18，Asia/Shanghai。
- 除工作簿外，第一阶段没有读取本地真值、生成脚本、说明、历史结果或其他模型回答。分析开始前列目录，工作目录中只有该工作簿。
- 没有使用联网搜索、网页访问或其他资料检索；所有因果判断仅来自工作簿内部数据。
- 没有保存独立分析脚本或日志文件；分析均通过工具会话中的 Python 内联脚本完成。

### 1.2 工作表

通过 `openpyxl.load_workbook(..., data_only=True)` 得到：

| 工作表 | 总行数 | 列数 | 表头情况 | 变量名 |
|---|---:|---:|---|---|
| `T1` | 721（含表头，720 个样本） | 6 | 第一行为粗体、深色填充表头 | `H6P, Z2L, V4K, N3D, Q7M, R9X` |
| `T2` | 421（含表头，420 个样本） | 6 | 第一行为粗体、深色填充表头 | `M2V, T4N, K8R, F7Q, W3H, B9X` |
| `T3` | 960（无表头） | 7 | 第一行即数值，无粗体或填充 | 按列位置记为 `V1`–`V7` |
| `T4` | 480（无表头） | 12 | 第一行即数值，无粗体或填充 | 按列位置记为 `V1`–`V12` |

### 1.3 元数据检查

用 `openpyxl` 以 `data_only=False` 检查了：

- 已定义名称：没有。
- 工作表状态：`T1`–`T4` 均为可见。
- 合并单元格：没有。
- 批注：没有。
- 公式：没有。
- 计算维度：分别为 `A1:F721`、`A1:F421`、`A1:G960`、`A1:L480`。
- `T1`、`T2` 第 1 行为粗体/填充表头，第 2 行起为 8 位小数格式的数值；`T3`、`T4` 第 1 行起即普通非粗体数值，数字格式为 `0.00000000`。

### 1.4 软件和库版本

当时通过导入模块并读取 `__version__` 得到：

- NumPy 2.2.6
- pandas 2.3.3
- SciPy 1.15.3
- scikit-learn 1.7.2
- statsmodels 0.14.6
- NetworkX 3.4.2
- causal-learn：有安装，但版本字段为空，具体版本号无法从记录确认。
- PyTorch 2.13.0+cpu
- Matplotlib 3.10.9
- seaborn 0.13.2

以下库当时不可用：

- `lingam` 未安装（不是独立包；LiNGAM 使用的是 `causallearn.search.FCMBased.lingam`）
- `dowhy`、`pgmpy`、`jax`、`factor_analyzer`、`hyppo`、`dcor` 未安装
- `pygam` 未安装，导致 `CAMUV` 导入失败

Python 精确版本当时没有打印记录；`causallearn` 的安装路径显示为 `D:\Anaconda\envs\CA-py310\lib\site-packages\causallearn`。

---

## 2. 按实际顺序执行的步骤与结果

下表按真实执行顺序整理。表中“关键输出”均为当时命令返回的结果，不是报告阶段补算。

| 序号 | 目的 | 工具/程序/命令 | 输入范围与关键参数 | 关键输出 | 解释与决定 |
|---:|---|---|---|---|---|
| 1 | 定位输入文件 | PowerShell `Get-ChildItem -Force` | 当前工作目录 | 仅有 `causal_discovery_blind.xlsx`，176,571 字节，修改时间 2026-12-18 21:54:22 | 确认没有其他输入文件需要读取 |
| 2 | 查看工作簿结构 | `openpyxl.load_workbook(..., read_only=True)` | 工作簿 | 得到 `['T1','T2','T3','T4']`；因只读模式维度元数据为空，计算最大行列时触发 `TypeError` | 改用普通只读数据模式重新加载 |
| 3 | 读取工作表与样本 | `openpyxl.load_workbook(..., read_only=False, data_only=True)` | 全部 4 表 | `T1`: 720×6 含表头；`T2`: 420×6 含表头；`T3`: 960×7 无表头；`T4`: 480×12 无表头 | 将所有变量先按连续数值变量处理；`T3/T4` 按列位置命名 |
| 4 | 检查工作簿元数据 | `openpyxl.load_workbook(..., data_only=False)` | 全部 4 表 | 无定义名称、合并单元格、批注、公式；`T1/T2` 第 1 行是样式化表头，`T3/T4` 第 1 行是数值 | 确定 `T3/T4` 没有隐藏表头 |
| 5 | 检查可用软件 | Python `import` 与 `__version__` | 当前环境 | 记录到 NumPy/pandas/SciPy/sklearn/statsmodels/NetworkX/causal-learn/PyTorch/Matplotlib/seaborn；`lingam`、`dowhy`、`pgmpy` 等缺失 | 决定使用 causal-learn、sklearn、statsmodels 和自定义实现 |
| 6 | 初步描述统计与相关矩阵 | `pandas.read_excel`、`DataFrame.describe/corr`、Shapiro-Wilk、特征值、线性回归 R² | 4 张表；此时 `T3/T4` 未指定 `header=None`，误把首行当表头，读成 959×7 和 479×12 | 得到各变量均值、标准差、偏度、峰度、Pearson/Spearman 相关、相关矩阵特征值及每变量对其他的线性 R² | 初步识别 `T1/T3` 强相关、`T2` 弱相关、`T4` 奇偶环结构；同时发现 `T3/T4` 行数异常，后续修正 |
| 7 | 检查时间顺序结构与非参数依赖 | pandas `read_excel(..., header=None)`、`np.corrcoef`、`sklearn.feature_selection.mutual_info_regression` | 修正后的 4 表；滞后 1–5；MI 参数 `n_neighbors=5, random_state=0` | `T1/T3` 行间自相关接近 0；`T2` lag-1 自相关 0.638–0.848；`T4` lag-1 约 0.55–0.62，lag-2 接近 0，lag-3/4 为负；T2 MI 最高仅约 0.069，T1/T3 有多对高 MI | 判断 `T2/T4` 的行序具有时间含义；`T1/T3` 可按独立样本处理 |
| 8 | 绘制并检查时间序列图 | Matplotlib 保存 `diag_T2_time.png`、`diag_T4_time.png`，再用 `view_image` 查看 | `T2` 全序列和前 100 行；`T4` 全序列、前 100 行及部分变量 | `T2` 为逐变量平滑但交叉关系很弱的噪声时间序列；`T4` 为明显振荡序列 | 支持对 `T2/T4` 使用滞后时间序列方法；图像文件后来删除 |
| 9 | 检查全自相关与频谱 | SciPy `signal.periodogram`、NumPy 自相关 | 每变量分量；`T2` 和 `T4` 的 ACF 到 80 阶 | `T2` 平均 ACF 逐阶衰减；`T4` 平均 ACF 为 0.587、−0.03、−0.48、−0.52，谱峰约在 0.14 cycles/sample（周期约 7 个采样点） | 判断 `T4` 是振荡动态过程；`T2` 是短记忆 AR 类过程，未做强平稳性单位根检验 |
| 10 | 检查条件依赖结构 | 相关矩阵求逆、偏相关、t 检验 | 4 表 | `T1` 有 7 条主要偏相关边；`T2` 偏相关最大为 `W3H-B9X` 0.181，其余多在 0.1 附近；`T4` 出现奇数组和偶数组两个 6 环结构 | 形成 `T1` 骨架和 `T4` 静态环假设；但注意到时间序列的 i.i.d. p 值不能直接使用 |
| 11 | 在 `T1/T3` 上运行基线因果发现 | causal-learn `pc`（FisherZ，alpha=0.05/0.01）、`ges`（BIC，maxP=4）、`grasp`（BIC，depth=3）、`DirectLiNGAM`、`ICALiNGAM`、`BottomUpParceLiNGAM` | `T1` 720×6，`T3` 960×7 | `T3` 三种 LiNGAM 与 PC/GES 收敛到 8 条同一骨架边和同一方向；`T1` 方法间方向冲突：PC 与 LiNGAM、GES 不一致 | `T3` 初步判为高置信度；`T1` 需要进一步检验非线性和方向 |
| 12 | 检查 `T1/T3` 的非线性条件独立与潜在混杂 | causal-learn `pc(indep_test='kci')`、`fci(...,'fisherz',alpha=0.05)` | `T1`、`T3`；KCI 使用默认及 Gaussian kernel | `T1` KCI-PC 仍保留 7 条边；FCI 在 `T1` 给出有向环 `H6P→V4K→N3D→R9X→H6P` 和 `V4K↔Q7M` 潜在混杂边；`T3` FCI 保留相同骨架 | 认为 FCI 在 `T1` 的结果是冲突/不稳定输出，未直接采用；`T1` 继续做图形人工核查 |
| 13 | 人工查看 `T1/T3` 变量关系 | seaborn `pairplot` 保存 `diag_T1_pair.png`、`diag_T3_pair.png`，再用 `view_image` | 全部成对散点及核密度 | `T1` 明显存在非线性、异方差/偏态关系；`T3` 呈线性带状关系且尾部和偏度明显非高斯 | 放弃把 `T1` 简单解释为线性 Gaussian/LiNGAM 模型；`T3` 适合线性非高斯 SEM |
| 14 | 在 `T1` 上做双变量非线性 ANM | causal-learn `ANM(kernelX='Gaussian', kernelY='Gaussian')`，GP 回归 + KCI | `T1` 的 7 条候选边 | 多数边方向与后来的最终图一致，但 `V4K-N3D` 双变量 ANM 倾向 `N3D→V4K`（p=0.0379 vs 0.0015），与后续完整条件模型冲突 | 记录为方向分歧；不凭双变量 ANM 单独定 `V4K-N3D` |
| 15 | 自定义 `T1` 非线性加性拟合与残差检验 | `SplineTransformer(n_knots=6, degree=3)` + `RidgeCV` + `KFold(5, shuffle=True, random_state=0)` + HSIC 置换 | `T1` 7 条边及候选 DAG | 第一次双变量样条出现异常：例如 `N3D→V4K` CV R²=0.155，尽管 Pearson r=0.772；发现样条基与截距/标准化存在秩亏和数值不稳定 | 废弃该轮异常 CV 数值，改用后续更稳定的实现 |
| 16 | 修复非线性样条流程 | 分别测试预拟合/逐折样条、标准化、OLS 及 rank-normal 输入 | `T1` | 预拟合原始尺度样条受极端尾部影响严重；改用逐变量单调秩正态变换 `Φ⁻¹((rank-0.5)/n)` 作为输入、逐折 `SplineTransformer` + `LinearRegression` 后结果稳定 | 最终 `T1` 的非线性 CV 与 DAG 枚举均采用 rank-normal 输入、原始变量作为输出 |
| 17 | 比较 `T1` 候选 DAG 并做全枚举 | 固定 7 条骨架边，枚举 2⁷ 种方向、过滤有向环，得到 98 个 DAG；按节点 CV log-MSE 计分 | `T1`；5 折 `KFold(shuffle=True, random_state=0)`，`n_knots=6` | 最终 DAG（`Q7M→Z2L, Q7M→V4K, H6P→V4K, Z2L→N3D, V4K→N3D, H6P→R9X, N3D→R9X`）排名第 1，得分 −3318.45；第二名 −3163.60；前/后半样本中同一 DAG 均排名第 1 | 将 `V4K→N3D` 确定为最终方向，推翻双变量 ANM 的 `N3D→V4K` 候选 |
| 18 | 检验 `T1` 最终 DAG 残差与父节点独立性 | 逐折 rank-spline OLS 残差 + HSIC 置换检验 | `T1` 最终 DAG 的 4 个非根节点方程 | 父节点 HSIC p 值约 0.078–0.792；最弱为 `V4K←H6P` p≈0.078；各父节点均有条件贡献 | 接受最终 DAG，同时记录 `H6P→V4K` 的相对不确定性 |
| 19 | 检查 `T2` 的 VAR 结构 | statsmodels `VAR.select_order(maxlags=15)`、VAR(1) OLS、pairwise/multivariate Granger F 检验 | `T2` 420×6 | AIC/BIC/HQIC/FPE 均选择 lag=1；完整 VAR(1) 相对对角 VAR(1) 联合 F=0.739，p=0.847；残差相关弱 | 暂不支持任何强跨变量边，继续做保自相关检验 |
| 20 | 检查 `T2` 交叉相关、HSIC 与零分布 | NumPy 循环移位；Pearson 交叉相关；自定义 RBF-HSIC；移位 1–150 阶，部分 299/379 次移位 | `T2` 原始序列及 VAR(1) 残差 | 在 ±10 阶内交叉相关均未超过保自相关零分布 95% 分位；HSIC 原始最强为 `W3H-B9X` p≈0.003；VAR 残差 HSIC `K8R-F7Q` p≈0.016、`W3H-B9X` p≈0.037；偏相关移位检验仅 `W3H-B9X` p≈0.044 | 把 `W3H-B9X` 记为唯一持续弱线索；其余视为不稳定 |
| 21 | 对 `T2` 原始数据与残差运行静态因果方法 | PC FisherZ、GES BIC、GRaSP、Direct/ICA LiNGAM、VARLiNGAM、ANM | `T2` 原始序列与 VAR(1) 残差 | 原始数据上方法给出互相冲突的边（`T4N/F7Q/W3H→B9X`、`M2V-K8R`）；残差上 Direct/ICA LiNGAM 无边、GES 为空、PC 仅 `F7Q-B9X`；VARLiNGAM lag-0 仅 `B9X→W3H` 约 +0.06；残差 ANM 弱偏向 `B9X→W3H` | 冲突及多重检验后不足以确认方向；`T2` 最终判为近空图 |
| 22 | 检查 `T2` 块状时间稳定性 | 切分 5 个连续块做样条 CV；6 个 70 行窗口相关；前后 210 行比较 | `T2` | 多个弱相关在窗口间变号；连续块 CV R² 多为负；`W3H-B9X` 在多数窗口为正，但块 CV 仅约 −0.003 vs 零分布 95% −0.045 | 保留 `W3H-B9X` 为低置信度候选，不将其写入确定性边 |
| 23 | 检查 `T3` 线性 SEM 细节 | 按最终 8 条边逐节点 OLS；残差相关和 Shapiro 检验；条件偏相关 | `T3` 960×7 | 得到非零系数与 R²；残差高度非高斯；最大残差绝对相关 0.098；`V2⊥V6|V5` 偏相关 r=0.005，p=0.87 | 支持完整线性非高斯 DAG，无稳健额外边 |
| 24 | `T3` 自助稳定性 | 100 次行自助；`DirectLiNGAM` 阈值 | `T3`；重抽 100 次 | 8 条核心边全部 100% 复现；少量弱额外边出现频率约 27%–35% | 核心 8 条边保留；弱额外边因 BIC/条件检验不支持而剔除 |
| 25 | 检查 `T4` VAR(1) 稀疏结构 | statsmodels VAR、OLS 系数/Wald p 值、LassoCV 逐目标回归、VAR(2) | `T4` 480×12 | lag=1 被所有准则选择；每个 `V_i` 仅显著依赖自身、前邻 `V_{i−1}`、后邻 `V_{i+1}`；系数范围见下；非邻居无 FDR 显著项；BIC 偏好邻接模型约 548 | 确定稀疏 12 环 lag-1 动态网络 |
| 26 | 检查 `T4` 同期边和非线性 | VAR 残差相关 FDR、VARLiNGAM、非邻居嵌套 F 检验、样条 CV | `T4` | 残差最大相关 0.099，FDR q≥0.595；VARLiNGAM lag-0 全为 0；非邻居嵌套检验经 FDR 后无显著项；样条未显示一致的非线性改进 | 无同期直接边；最终只报告滞后动态边 |
| 27 | `T4` 半样本稳定性 | 前后半样本分别估计邻接 VAR 系数 | `T4` | 24 个邻接滞后系数符号和大小在两个半样本中一致 | 确认动态结构稳健 |
| 28 | 将最终结论单独保存 | `apply_patch` 写入 Markdown | 冻结后的分析结论 | 生成 `causal_discovery_results.md` | 结果文件只含最终结论，不含过程报告 |

---

## 3. 对每张表分析对象的判断

### 3.1 `T1`

- 初始按 720 个独立观测、6 个连续变量的数据理解；行顺序没有明显自相关（lag-1 绝对相关最大约 0.06），因此没有把行序当作时间。
- 最初考虑过线性 Gaussian SEM、线性非高斯 LiNGAM 以及非线性加性噪声模型。
- Pairplot 显示明显非线性、非对称和重尾关系，例如 `Q7M` 与 `Z2L`、`N3D` 与 `R9X` 的曲线关系；线性 LiNGAM 的不同版本方向不一致，FCI 甚至给出环，因此放弃单一线性解释。
- 采用“独立噪声的非线性加性 DAG”解释：PC/KCI/GES/FCI 稳定给出相同的 7 条骨架边，条件独立和残差检验与非线性 DAG 相容。

### 3.2 `T2`

- 最初考虑两种解释：一是按 i.i.d. 静态样本分析；二是按有序时间序列分析。
- 六个变量的 lag-1 自相关为 0.638–0.848，且逐阶衰减，因此采用时间序列解释；没有对序列做差分，也没有执行正式的单位根检验。
- 初始静态 PC/GES/LiNGAM 在弱相关上给出互不一致的边。加入循环移位零分布后，多数相关不能排出自相关造成的抽样波动，因此把静态算法输出降为探索性结果。
- 最终认为最可信结构是“近似独立的多变量 AR(1)/非高斯时间序列”，而不是一个可稳定辨识的 DAG。

### 3.3 `T3`

- 960 个样本、7 个无表头连续变量；行间自相关接近 0，按独立样本处理。
- Pairplot 显示近似线性带状关系；各变量偏度/峰度明显偏离高斯，因此采用线性非高斯 SEM/LiNGAM 解释。
- 三种 LiNGAM 实现、PC/GES 骨架、偏相关和残差检查相互一致，没有理由改成非线性或潜在混杂模型。

### 3.4 `T4`

- 最初静态偏相关表现为两个 6 环（奇数组 `V1,V3,V5,V7,V9,V11` 和偶数组 `V2,V4,V6,V8,V10,V12`）。
- 但行序 lag-1 自相关约 0.55–0.62，lag-2 近 0，lag-3/4 为负，频谱峰对应周期约 7 个采样点；这使“静态同期双环”解释可疑。
- 拟合 VAR(1) 后发现残差近似独立，而动态邻接结构是自然的 12 环；因此判断静态奇偶偏相关环是振荡时序过程形成的平稳协方差结构，不是同期直接因果边。
- 最终结论是“时间序列 lag-1 动态网络”，并明确以行序等于时间为前提。

---

## 4. 预处理、变换与数据使用

1. **取消表头误读**：`T3/T4` 最终统一使用 `header=None`。一次初始描述统计曾把 `T3/T4` 第一行当表头，得到 959 和 479 行；后续时间序列、PC/GES、LiNGAM 和 VAR 分析均改用完整的 960 和 480 行。
2. **删除/排除样本**：没有手工删除任何行。VAR 和交叉相关中自然少用首尾样本以形成滞后对齐：`T2` VAR 使用 419 个滞后观测；`T4` VAR 使用 479 个滞后观测。
3. **标准化**：
   - 自相关、交叉相关和 HSIC 中输入变量做了零均值/单位标准差处理，以统一尺度。
   - `T4` 最终 VAR 系数用原始尺度 OLS 估计；自身和邻接系数范围直接来自原尺度矩阵。
   - `T3` LiNGAM 和线性方程均为原始尺度 OLS 系数。
4. **秩正态变换**：
   - 仅用于 `T1` 的样条输入。对每一列计算 `Φ⁻¹((rank(x)-0.5)/n)`，目的是避免极端尾部造成样条结外推失败。
   - 这是逐变量无监督单调变换，不改变排序和条件独立关系，但会改变样条基的形状；`T1` 因变量仍保留原始尺度。
5. **分折与重采样**：
   - `T1` 样条 CV：`KFold(n_splits=5, shuffle=True, random_state=0)`。
   - `T1` 半样本：前 360 行、后 360 行。
   - `T3` 自助：100 次，`numpy.random.default_rng(0)` 重采样行。
   - `T2` 循环移位：随机抽取 299 或 379 个移位，保留每列原始自相关。
   - `T2` 窗口检查：每 70 行一段，共 6 段；另以前后 210 行比较。
   - `T2` 块状 CV：5 个连续折，`KFold(n_splits=5, shuffle=False)`。
6. **数据分组/编码**：所有变量都是连续数值，没有类别编码、筛选分组或缺失填充。

---

## 5. 主要方法、参数和关键公式

### 5.1 条件独立与图学习方法

- **PC FisherZ**：causal-learn `pc`，`alpha=0.05` 和 `0.01`，`indep_test='fisherz'`，默认 `stable=True`，无背景知识。
- **PC KCI**：causal-learn `pc(indep_test='kci', alpha=0.05)`；分别测试默认核和显式 `kernelX='Gaussian', kernelY='Gaussian'`。每次约耗时 31–33 秒。
- **FCI FisherZ**：`fci(..., independence_test_method='fisherz', alpha=0.05, depth=-1, max_path_length=-1)`。
- **GES**：`ges(..., score_func='local_score_BIC', maxP=4)`。
- **GRaSP**：`grasp(..., score_func='local_score_BIC_from_cov', depth=3)`。

### 5.2 LiNGAM

- **DirectLiNGAM**：`lingam.DirectLiNGAM(random_state=0)`，默认 `measure='pwling'`。
- **ICALiNGAM**：`lingam.ICALiNGAM(random_state=0, max_iter=2000)`（T2 残差使用默认 `max_iter` 的 0/1/2 三个种子）。
- **BottomUpParceLiNGAM**：默认参数。
- `T3` 三种方法恢复同一边集和系数；`DirectLiNGAM` 邻接矩阵非零阈值筛选时使用 `|B|>0.05` 输出边列表，完整原始邻接矩阵也打印检查。
- `T3` 自助检验共运行 100 次 `DirectLiNGAM(random_state=b)`，以 `|B|>0.05` 统计边出现频率。

### 5.3 VAR 与 Granger

- statsmodels `VAR(X).select_order(maxlags=15)`；`T2`、`T4` 的 AIC/BIC/HQIC/FPE 均选 `lag=1`。
- 使用 OLS 估计 VAR(1)：`Y_t = c + A Y_{t−1} + ε_t`。
- 完整 VAR 与对角 VAR 比较：`T2` 构造所有 30 个跨变量滞后系数为零的嵌套 F 检验。
- `T4` 稀疏性比较：
  - 对每个目标只保留自身、前邻、后邻三个滞后项，与全 12 变量滞后项比较。
  - 非邻居逐项嵌套 F 检验，使用 `statsmodels.stats.multitest.multipletests(..., method='fdr_bh')`。
  - 同时运行逐目标 `LassoCV(cv=5, random_state=0, max_iter=10000)`，用于观察稀疏模式，最终系数和显著性仍取 OLS。
- `T2` pairwise Granger：`statsmodels.tsa.stattools.grangercausalitytests(maxlag=5)`，并另写全 VAR 嵌套 F 检验。

### 5.4 非线性加性模型与 DAG 评分

- `T1` 最终模型：对每个父节点用 6 个内部节点、3 次 B 样条的 `SplineTransformer(..., include_bias=False, extrapolation='linear')`，组合后使用 `LinearRegression`。输入先做秩正态变换；5 折交叉拟合计算节点 CV MSE/R²。
- DAG 评分：固定 7 条无条件骨架边，枚举全部 128 种方向，过滤有向环后得到 98 个 DAG；每个 DAG 的分数为

  `score = Σ_nodes n log(CV_MSE_node)`

  值越小越好。该评分只使用已有样条 CV 结果，没有在报告阶段重算。
- 残差独立性：对交叉拟合残差和每个父节点计算 RBF-HSIC 与置换 p 值；默认 99–499 次置换，核宽按单位标准化后的欧氏平方距离/带宽 1 计算。
- `T1` 父节点消融用于估计每条边的边际贡献：分别去掉一个父节点，比较 CV R²。
- 双变量 ANM 使用 causal-learn `ANM.fit_gp`（`C(1.0)*RBF(1.0)+WhiteKernel(0.1)` GP）与 `KCI_UInd`。

### 5.5 保守自相关零分布

`T2` 的交叉相关和 HSIC 检验没有采用 i.i.d. 置换零分布，而是对一列做循环移位 `np.roll(x, s)`：
- 保留各序列的边际分布和自相关；
- 破坏跨变量时间对齐；
- 对最大绝对交叉相关、同一时刻 Pearson 相关、同一时刻 HSIC 统计量分别与移位零分布比较；
- 分别对原始序列和 VAR(1) 残差执行。

---

## 6. 分支、冲突、敏感性检查与决策

### 6.1 `T1`：线性方法冲突与非线性的采用

- 线性 DirectLiNGAM 给出顺序 `Z2L, Q7M, H6P, V4K, N3D, R9X` 和 8 条边；ICA-LiNGAM 给出不同顺序和不同边；PC 与 GES 的边集也不同。
- 双变量 GP-ANM 支持 `Q7M→Z2L`、`H6P→V4K`、`H6P→R9X`、`Z2L→N3D`、`N3D→R9X`、`Q7M→V4K`，但对 `V4K-N3D` 偏向 `N3D→V4K`。
- 初始 RidgeCV 样条出现不自洽结果：例如 `V4K→N3D` CV R²=0.615，而反向 `N3D→V4K` 仅 0.155，但两者线性相关均为 0.772，说明该实现不可靠。随后通过手动比较不同样条/缩放/OLS 方案定位为样条基与截距/缩放造成的秩亏和 GCV 异常，并弃用该轮结果。
- 修复后比较两个主要候选：
  - 候选 A：`Q7M→Z2L→N3D→V4K`，且 `H6P,Q7M→V4K`，`H6P,N3D→R9X`；
  - 候选 B（最终）：`Q7M→Z2L`、`Q7M,H6P→V4K`、`Z2L,V4K→N3D`、`H6P,N3D→R9X`。
- 候选 B 的各方程残差-父节点 HSIC p 值总体更好；候选 B 的节点 CV 总 R² 约 2.895，候选 A 约 2.777。
- 98 个 DAG 的非线性评分中，候选 B 第 1，候选 A 不在前列；候选 B 在两个 360 行半样本中也均为第 1。
- 因此保留 `V4K→N3D`，不采用双变量 ANM 的相反方向。

### 6.2 `T2`：冲突与删除

- 原始数据静态 PC（alpha=0.05）给出 5 条边，alpha=0.01 只剩 2 条；GES 给 4 条；GRaSP 为空；PC KCI 给出大量边；DirectLiNGAM 给 3 条；ICA-LiNGAM 给 5 条，且方向相反。结果不稳定。
- VAR 残差上 DirectLiNGAM 和 ICA-LiNGAM 均无边，GES 为空，PC FisherZ 仅保留 `F7Q-B9X`；说明跨变量信号明显弱于静态自相关造成的表面显著性。
- 循环移位零分布下：
  - `W3H-B9X` 原始 HSIC p≈0.003，偏相关 p≈0.044；
  - VAR 残差 Pearson `F7Q-B9X` p≈0.021、`W3H-B9X` p≈0.055；
  - VAR 残差 HSIC `K8R-F7Q` p≈0.016、`W3H-B9X` p≈0.037；
  - 多个候选在 15 个成对检验中仍可能为多重比较或弱信号。
- 长滞后（±150 阶）最大交叉相关中，`T4N-K8R`、`K8R-W3H`、`F7Q-W3H` 各出现 p≈0.008，但这是对 301 个滞后的最大值比较，且前后半样本不一致，未作为边保留。
- 方向分析：
  - DirectLiNGAM：`B9X→W3H` +0.09；
  - VARLiNGAM lag-0：`B9X→W3H` +0.06；
  - 残差 ANM：`B9X→W3H` 略优；
  - PC/GES/ICA：曾给出 `W3H→B9X` 或 `F7Q→B9X`。
- 因此最终没有输出任何确定性边，只把 `B9X→W3H` 列为低置信度候选。

### 6.3 `T3`：稳定性与额外边检查

- 三种 LiNGAM 给出相同 8 条边和非零系数。
- PC/GES 骨架完全等于这 8 条边。
- 100 次自助中 8 条核心边均为 100%；`V6→V1` 约 35%，`V5→V1` 约 27%。
- 但对额外 `V6→V1` 检查：完整 DirectLiNGAM 邻接矩阵该系数为 0；加入 `V6→V1` 的 BIC 变化为 +6.71（正值反对加入），回归系数仅 −0.027；条件偏相关不支持。
- 因此不保留额外弱边。

### 6.4 `T4`：静态环与动态环的取舍

- 静态偏相关给出奇数组和偶数组的 6 环，容易误解释为同期两个结构环。
- VAR(1) 残差几乎不相关，而滞后系数呈 12 个自然相邻变量环，并且所有 24 条邻接滞后边显著。
- 保留邻接三项的 VAR(1) 与全 VAR(1) 的 BIC 差约 548，支持稀疏动态模型。
- 因此排除“同期静态奇偶环”作为直接因果结构；在最终结论中明确其是时序平稳协方差结果。

---

## 7. 错误、异常与返工记录

1. **只读工作簿维度为 `None`**：`openpyxl` 只读模式读取时 `ws.max_row` 为 `None`，用 `min(ws.max_row,8)` 报 `TypeError`。改为普通模式加载后正常。
2. **`T3/T4` 表头误读**：首次 `pandas.read_excel` 把第一行数值当作表头，使 `T3` 变为 959 行、`T4` 变为 479 行。后续明确检查文件样式并修正为 `header=None`；因果发现使用完整的 960 和 480 行。
3. **变量索引错误**：T2 Granger 脚本用字符串索引 NumPy 二维数组导致 `IndexError`，改为列整数索引后重跑。
4. **空数组错误**：早期 T2 Granger 自定义函数因切片/数据构造错误触发 `ValueError: need at least one array to concatenate`，重写后得到结果。
5. **命名错误**：尝试 `lingam.ICA_LiNGAM` 时出现 `AttributeError`，改为 `lingam.ICALiNGAM`。
6. **缺少 `pygam`**：导入 `CAMUV` 时出现 `ModuleNotFoundError: No module named 'pygam'`，所以没有运行 RCD/CAMUV 类方法。
7. **KCI 导入路径错误**：尝试从 `causallearn.utils.KCI.KCI` 导入 `KCI` 报 `ImportError`，检查模块属性后使用 `KCI_UInd`/`KCI_CInd` 接口。
8. **`BottomUpParceLiNGAM` 在 T1 失败**：对 T1 返回 `TypeError: list indices must be integers or slices, not list`；同脚本对 T3 正常执行，因此 T3 结果可用，T1 未使用该方法。
9. **RidgeCV 样条异常**：`SplineTransformer` 与 `StandardScaler`/截距组合出现秩亏和 alpha 选择异常，产生与原始相关系数矛盾的 CV R²；改为 rank-normal 输入和逐折 OLS `LinearRegression` 后修复。
10. **残差协方差似然诊断符号问题**：`T2` 协方差脚本中 `logdet(S) - logdet(D)` 为 −16.36，脚本仍按此值计算得到 `chi2 p=1.0`；该 p 值没有有效解释。记录中可确认的是 BIC 对角协方差惩罚 90.57 大于绝对对数似然增益 16.36，因此对角模型仍受支持。
11. **PowerShell/编码问题**：保存结果文件时首次通过管道向 `apply_patch` 传递中文失败，并一度生成含 `?` 的中间文件；随后通过直接调用补丁程序并正确保留 UTF-8，重新写入中文结果文件。最终文件已读取核验，中文正常。
12. **绘图文件清理**：分析用 PNG 图创建后查看；保存结论后删除了这些临时图，最终目录只保留输入工作簿和结果文件。

---

## 8. 冻结的最终发现（复述，不修改）

### T1

最终冻结 DAG：

- `Q7M → Z2L`
- `H6P → V4K`
- `Q7M → V4K`
- `Z2L → N3D`
- `V4K → N3D`
- `H6P → R9X`
- `N3D → R9X`

证据与不确定性：

- 所有边为正向非线性加性条件依赖。
- 节点非线性 CV R²：`Z2L←Q7M`≈0.769，`V4K←H6P+Q7M`≈0.641，`N3D←Z2L+V4K`≈0.749，`R9X←H6P+N3D`≈0.737。
- 该 DAG 在全样本及两个半样本中均排名第 1；PC/KCI/GES/FCI 支持相同 7 边骨架。
- 父节点残差独立性 HSIC 的置换 p 约 0.078–0.792；最弱是 `H6P→V4K`。整体置信度较高，但 `V4K→N3D` 是对双变量 ANM 冲突后的综合判断，存在中等局部方向不确定性。

### T2

最终冻结结论：

- **没有检测到可靠的多变量直接因果关系。**
- 六个变量近似为相互独立的非高斯 AR(1) 时间序列；对角 VAR(1) 足够，完整 VAR 跨变量滞后项联合检验 p≈0.847。
- 唯一弱线索：`W3H—B9X` 正相关；方向略偏向 `B9X→W3H`，但方向方法相互冲突、残差证据不通过多重检验，置信度低。
- 因此最稳妥结论是近空图；`B9X→W3H` 只能作为候选，不能作为确定的直接边。

### T3

最终冻结 DAG 与系数：

- `V3 → V2`，−0.858
- `V5 → V2`，+1.152
- `V3 → V4`，−0.697
- `V7 → V4`，+0.804
- `V4 → V1`，+0.923
- `V5 → V6`，+0.901
- `V2 → V7`，+0.701
- `V6 → V7`，+0.585

证据与不确定性：

- 根节点为 `V3`、`V5`。
- DirectLiNGAM、ICALiNGAM、BottomUpParceLiNGAM 方向一致；PC/GES 骨架一致；8 条边在 100 次自助中全部 100% 复现。
- 残差高度非高斯，残差最大绝对相关约 0.10；无稳健的额外边或隐藏混杂证据。
- 整体置信度很高。

### T4

最终冻结动态结构：

- 假设行序为时间，过程平稳且没有未观测时变混杂。
- 存在 12 节点环状 lag-1 动态网络：
  - `V_i(t−1) → V_{i+1}(t)` 为正效应，系数约 +0.37 至 +0.46；
  - `V_{i+1}(t−1) → V_i(t)` 为负效应，系数约 −0.26 至 −0.37；
  - 自身滞后项约 +0.52 至 +0.63。
- 全部 24 个相邻滞后系数高度显著（|t|≈7.7–23.3，p≤7.6×10⁻¹⁴）；两个半样本一致。
- 非邻居 lag-1 项经 FDR 后不显著；稀疏邻接 VAR(1) 比完整 VAR(1) 的 BIC 优约 548。
- lag-0 残差相关经 FDR 后均不显著（q≥0.595），VARLiNGAM lag-0 也为 0，因此**没有同期直接边**。
- 静态偏相关中的奇/偶 6 环是动态平稳协方差结构，不应解释为同期因果环。动态结构置信度高，但同期方向不可识别。

---

## 9. 交付物与文件状态

最终工作目录中实际保留：

- `causal_discovery_blind.xlsx`：原始输入工作簿，未修改。
- `causal_discovery_results.md`：第一阶段冻结的结果文件，5,815 字节，仅含逐表最终结论、直接关系、方向和不确定性；不含过程报告。

曾实际生成但后来删除的临时诊断图：

- `diag_T1_edges.png`
- `diag_T1_pair.png`
- `diag_T2_pair.png`
- `diag_T2_resid_pair.png`
- `diag_T2_time.png`
- `diag_T3_pair.png`
- `diag_T4_time.png`

没有保存到磁盘的内容：

- 没有独立的 `.py` 分析脚本文件；所有计算均为工具会话中的内联 Python。
- 没有独立的原始输出日志或 JSON 结果文件；原始数值结果保留在此前工具调用记录中，`causal_discovery_results.md` 是人工整理后的冻结结论。
- 本过程报告是报告阶段的整理说明，没有重新运行任何计算，也没有改动 `causal_discovery_results.md`。