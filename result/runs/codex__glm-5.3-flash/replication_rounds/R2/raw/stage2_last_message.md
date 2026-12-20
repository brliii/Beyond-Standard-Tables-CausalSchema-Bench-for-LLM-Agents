# 因果发现过程报告（`type_column_causal_blind.xlsx`，工作表 B1 / B2）

## 0. 报告范围与“补做”声明

本报告按真实发生顺序重建第一阶段（因果发现）的全部操作。依据是第一阶段对话记录中的 27 次实际工具调用及其输出，以及第一阶段保存的文件。为核验交付物，报告阶段只做了 4 项**只读**操作并在此如实披露：

1. `Get-ChildItem` 列目录确认文件存在及大小/时间戳；
2. `Get-FileHash` 计算 4 个文件的 SHA256；
3. `python --version` 查询 Python 版本（此前未记录）；
4. `Get-Date` 记录报告撰写时刻。

报告阶段**没有**运行任何统计、算法、数据处理、绘图、联网或检索。凡第一阶段未记录的信息，均标注“当时没有记录”或“不知道”，未做任何补算。

---

## 1. 输入与环境

| 项目 | 实际情况 |
|---|---|
| 工作目录 | `C:\Users\CQX\.gemini\antigravity\brain\cf8fc384-440e-424f-9a51-85c4f335a038\scratch\runs_ws\codex__glm-5.3-flash\replication_rounds\R2` |
| 输入文件 | `type_column_causal_blind.xlsx`，280,431 字节，修改时间 2026-12-18 21:54:22 |
| 文件哈希（SHA256，报告阶段计算） | `6079D097BB39F96E9DA5C3DFA91FC5D4DE8D5A97CC16AB611E7AEC5E71445910` |
| 工作表 | 仅两张：`B1`、`B2` |
| 联网/搜索 | **没有使用**。第一阶段没有访问任何网络来源、公开资料或外部工具；只用本地 PowerShell（`exec` 工具）和本地 Python。 |
| Shell | PowerShell（Windows） |
| Python | 3.10.20（报告阶段查询；第一阶段未记录版本） |
| 第三方库版本 | 当时没有记录（未运行版本查询）；第一阶段仅确认**是否安装**（见 Q11） |
| 可用库（第一阶段确认） | `causallearn` 可用、`lingam` **不可用**、`sklearn` 可用、`scipy` 可用、`numpy` 可用、`pandas` 可用 |
| 各步骤时间戳 | 当时没有记录。文件 mtime 显示：`B1.csv`/`B2.csv` 生成于 23:29:33，`causal_results.md` 生成于 23:33:34（2026-12-18，时区 Asia/Shanghai） |
| 代理/子代理 | 未使用（未调用 spawn_agent 等工具） |

---

## 2. 数据检查（按主题归纳，逐步操作见第 6 节总表）

### 2.1 结构、维度与表头
- `openpyxl.load_workbook(..., data_only=True)`：**B1 = 2401 行 × 6 列**（含表头行），**B2 = 2600 行 × 7 列**（无表头行）。
- B1 首行表头：`K8V, C2M, M3N, F4R, D9Q, A7K`；B2 首行即数据（首个数值 0.00475535，第 6 列为 `'p2h7'`）。
- 直接读取 xlsx 原始 XML（`zipfile`）二次确认：`sheet2.xml` 第 1 行就是数据，无 `<t="str">` 表头单元格；B2 的"无表头"是事实，不是读取错误。

### 2.2 类型与缺失
- `pandas.read_csv` 后：B1 `K8V` 为 object，其余 5 列 float64；B2 手工命名后 6 个数值列 + 1 个 object 列。
- **没有运行显式的 `isna().sum()`**；间接证据是 describe 中 B1 每列 count=2400、B2 每列 count=2599，均为满值，未发现缺失迹象。openpyxl 导出时 `None` 一律替换为空字符串（最终未见空值）。

### 2.3 分布
- B1：峰度 −0.04~0.23，偏度≈0，近似高斯；各列 std：C2M 0.717、M3N 0.951、F4R 1.182、D9Q 0.851、A7K 1.318。
- B2：峰度 2.38~3.41（**重尾**，V5 偏度 −0.274），疑似 Laplace/t 类噪声；describe 显示被截断，V3/V4 的整体 std 当时没有单独记录（后经分组 std 表间接可见，V4 组内 std≈1.34–1.59、V3≈1.14–1.24）。

### 2.4 线性依赖
- Pearson 相关矩阵：B1 最大 |r|=0.067（M3N–D9Q）；B2 最大 |r|=0.047（V1–V6）。
- Spearman：B1 最大 0.062（M3N–D9Q），B2 最大 0.048（V1–V6）。

### 2.5 非线性 / 单调 / 方差依赖
- `mutual_info_regression`（sklearn，`random_state=0`）：B1 最大 0.027（C2M↔M3N）；B2 最大 0.026（V2↔V3）。量级均属弱信号。
- 平方值（x²）相关矩阵：全部 |r|<0.04；绝对值相关：全部≈0。排除"共同尺度/乘性"结构。
- B2 重尾不伴随任何可检测的方差耦合。

### 2.6 类型列专项
- K8V：8 类（H6P4 465、F8R1 414、N3D7 355、Z2L9 349、V4K8 349；M5W6/Q7M3/R9X2 合计 468，单个计数当时未展开显示）。
- CAT：7 类（d3r8 543、y9b4 464、p2h7 387、j5s3 386、c4t9 351；l6v2/w8n1 合计 468）。
- 组均值全部≈0（|mean|≤0.12）；ANOVA（`scipy.stats.f_oneway`）：B1 全部 p>0.32，B2 仅 V2 p=0.0476（其余 p>0.48）。
- Levene 方差检验：B1 p 0.606–0.897；B2 p 0.069（V2，边缘）–0.806。
- `mutual_info_classif`（sklearn，`random_state=0`）：CAT↔数值 MI 全部 ≤0.0054。
- 分组内两两最大 |r|（B1）：Q7M3 C2M–D9Q −0.223（n=103）、R9X2 −0.132、Z2L9 −0.121、V4K8 **+0.041**——符号不一致；M3N–D9Q 组内全部为正（0.028–0.136）。
- 分组内两两最大 |r|（B2）：p2h7 V2–V4 −0.193、w8n1 V3–V4 −0.164、l6v2 V3–V5 −0.152——无一致结构。

### 2.7 行序 / 时序
- 对 lag=1,2,3 做全变量互相关的滞后互相关：最大 |r| 分别为 B1 0.039/0.040/0.054、B2 0.048/0.042/0.057。与行号的相关 |r|≤0.049。行序不构成时间轴。

### 2.8 工作簿元数据
- `zipfile` 列出包内 9 个成员：workbook.xml、styles.xml、theme1.xml、sharedStrings.xml、sheet1.xml、sheet2.xml 及关系/内容类型文件。
- `workbook.xml` 仅有两个 sheet 定义，**无宏、无隐藏名称、无额外工作表**；`sharedStrings.xml` 为空 `<sst>`；B1 有冻结窗格与列宽（col1=5.13），B2 第 6 列宽 4.38。无隐藏元数据线索。

---

## 3. 对分析对象的判断

**最初理解**：B1 的分析单元是行（n=2400 条独立观测），变量为 1 个分类（K8V）+ 5 个数值；B2 是 n=2599 条独立观测，7 列无表头，第 6 列为分类（自行命名为 CAT），其余 6 列数值。文件名 `type_column_causal_blind` 提示"type 列"可能是因果结构的核心。

**考虑过并检验过的替代解释**：
1. **辛普森悖论 / 条件结构**：混合数据相关被类型均值抵消，组内有真实因果。→ 检验：分组相关（Q17、Q22）。结果：组间符号不一致（C2M–D9Q 在 Q7M3/R9X2/Z2L9 为负、V4K8 为正），无一致机制。→ **放弃**。
2. **类型作为因果父节点/机制调节器**：→ ANOVA、Levene、MI 全部为零或边缘（B2 V2 p=0.0476 不经校正不成立）。→ **放弃**。
3. **B2 重尾来自乘性共同因子**：→ 平方值/绝对值相关全为零。→ **放弃**（重尾仅是噪声分布形状）。
4. **行序为时间轴**：→ 滞后互相关无信号。→ **放弃**。
5. **B2 可能有隐藏表头**：→ 原始 XML 证实首行是数据。→ 采纳"无表头"事实。

**最终采纳**：两表均为横截面 i.i.d. 样本；分类列是候选节点但先按独立标签处理；因果发现集中在数值列，分类列单独做依赖检验（ANOVA/MI），不进入 PC 图。

---

## 4. 预处理与特征构造

实际发生的转换（全部，无遗漏）：
1. `openpyxl` → CSV 导出（Q8）：B1.csv 含表头共 2401 行；B2.csv 无表头共 2600 行；`None`→空字符串。
2. B2 列名：pandas 读取时手工命名 `V1..V5, CAT, V6`（工作簿本身无列名）。
3. **类型列未编码**（未 one-hot、未整数编码）：ANOVA/Levene 按原始类别分组；MI 用 sklearn 内部处理。
4. **PC 输入仅数值列**：B1 取 5 个数值列（C2M, M3N, F4R, D9Q, A7K），B2 取 6 个数值列（V1–V6）；K8V/CAT 不进入 PC 图，只用 ANOVA/MI 单独检验。
5. **未做**任何标准化/中心化（相关类方法不需要）、未筛选行、未剔除异常值、未拆分训练/测试、未做重采样。

---

## 5. 因果发现方法

**主方法**：`causallearn.search.ConstraintBased.PC.pc`
- 调用：`pc(df.values, alpha=0.01, indep_test='fisherz')`
- 输入：B1 → (2400×5) 数值矩阵，节点顺序 `[C2M, M3N, F4R, D9Q, A7K]`；B2 → (2599×6)，顺序 `[V1..V6]`。
- 参数：显著性 α=0.01；Fisher-z 条件独立性检验；PC 为确定性算法，无随机种子/初始化。
- 输出邻接矩阵：
  - B1：`(M3N,D9Q)` 与 `(D9Q,M3N)` 均为 −1 → **唯一无向边 M3N—D9Q**；
  - B2：6×6 全零 → **空图**。
- 假设：线性-高斯条件独立性（B1 近似满足；B2 重尾，Fisher-z 结果按线性近似解读，已在最终结论中注明局限）。

**未使用的方法及原因**：
- LiNGAM（Icahd/直接李纳姆）：库不可用（Q11 确认 `lingam=False`），**未安装也未替代实现**。
- 方向判定算法（加性噪声模型、GES 评分方向等）：**未调用**。理由在第一阶段已明确：弱信号（r=0.067）+ 近高斯观测数据，任何方向检验在该量级都不可靠。
- Bootstrap / 置换检验 / 交叉验证：**没有做**。
- PC 之外的图模型（GES、NOTEARS 等）：**没有做**。

---

## 6. 查询与结果总表

| 序号 | 目的 | 工具/命令（关键参数） | 输入范围 | 关键输出 | 解释与决定 |
|---|---|---|---|---|---|
| Q1 | 定位输入 | PowerShell `Get-ChildItem -Recurse \| Select-Object FullName,Length` | 工作区 | 唯一文件 `type_column_causal_blind.xlsx` | 进入该文件 |
| Q2 | 确认文件 | `Get-ChildItem ... ForEach-Object`（相对路径+大小） | 同上 | 280,431 字节 | 继续读取结构 |
| Q3 | 读取 sheet 列表 | `openpyxl.load_workbook(read_only=True)` + `wb.sheetnames` | xlsx | `['B1','B2']`；read_only 下 max_row/max_column 为 None | read_only 模式不可用 → 改 data_only |
| Q4 | 重试读取 | `data_only=True` + `wb.items()` | xlsx | **AttributeError**: 'Workbook' object has no attribute 'items' | 改用 `wb.sheetnames` 遍历 |
| Q5 | 维度+首行 | `data_only=True`，`iter_rows(min_row=1,max_row=3)` | B1/B2 | B1 2401×6、B2 2600×7；B1 表头 6 列；B2 首行为数据 | 确认 B2 无表头 → 决定导出 CSV |
| Q6 | 导出 CSV（heredoc 方式） | `python - <<'EOF' ...` | xlsx | **PowerShell 解析错误**（heredoc 不支持），无输出 | 放弃 heredoc，改用 `python -c` 单行 |
| Q7 | 导出 CSV（lambda 版） | `python -c "import openpyxl,csv; ..."` | xlsx | **TypeError**: 'Worksheet' has no len() | 改用 `list(ws.iter_rows(values_only=True))` |
| Q8 | 成功导出 | `python -c` 单行：`iter_rows→csv.writer`，None→'' | B1/B2 | 生成 `B1.csv`（2401 行）、`B2.csv`（2600 行）；控制台打印 B1 2401 6 / B2 2600 7 | CSV 成为后续分析输入 |
| Q9 | 形状/类型/描述 | `pandas.read_csv`；B2 用 `header=None, names=['V1'..'V5','CAT','V6']`；`describe()` | 两个 CSV | B1 (2400,6)，K8V object 其余 float；B2 (2599,7)；B2 describe 显示被截断（V3/V4 中间列隐藏）；count 全满 | 无缺失迹象；进入依赖筛查 |
| Q10 | 类别与组均值 | `nunique / value_counts().head() / groupby(c).mean()` | K8V、CAT | K8V 8 类、CAT 7 类；各类均值全≈0（\|mean\|≤0.12） | 类型列疑似纯噪声 → 需正式检验 |
| Q11 | 库可用性 | `importlib.util.find_spec`（第一次 AttributeError，第二次成功） | — | causallearn=可用、**lingam=不可用**、sklearn/scipy/numpy/pandas=可用 | 主算法选 PC；放弃 LiNGAM |
| Q12 | 线性依赖 + 类型均值效应 | `df.corr()`、与 `(b2.CAT=='c4t9')` 哑变量的相关、`scipy.stats.f_oneway`（按类型分组，逐列） | 全数值列 | B1 最大 \|r\|=0.067（M3N–D9Q）；B2 最大 \|r\|=0.047（V1–V6）；与 CAT 哑变量 \|r\|≤0.037；ANOVA：B2 V2 p=0.0476，其余 p>0.48；B1 全部 p>0.32 | 线性依赖极弱；B2 V2 边缘，待复核 |
| Q13 | 非线性依赖（连续） | `sklearn.feature_selection.mutual_info_regression(..., random_state=0)`，逐目标变量 | 数值列 | B1：C2M↔M3N 0.027、F4R↔D9Q 0.011，其余≈0；B2：V2↔V3 0.026、V2↔V4 0.017、V2↔V6 0.017、V4↔V5 0.011 | 无强非线性依赖；小 MI 可能是估计偏差 |
| Q14 | 分布形状 + 方差耦合 | `scipy.stats.kurtosis/skew`；`(df**2).corr()` | 数值列 | B1 峰度≈0（近高斯）；B2 峰度 2.38–3.41（重尾）；平方相关全 <0.04 | B2 重尾不伴随尺度耦合 |
| Q15 | 单调/绝对值依赖 | `corr(method='spearman')`；`df.abs().corr()` | 数值列 | Spearman 最大 0.062（B1 M3N–D9Q）、0.048（B2 V1–V6）；绝对值相关≈0 | 单调与尺度依赖均不存在 |
| Q16 | 时序性检查 | `numpy.corrcoef` 对 lag=1,2,3 全有序对 `corr(df[a][lag:], df[b][:-lag])` | 数值列 | 最大 \|r\|：B1 0.039/0.040/0.054；B2 0.048/0.042/0.057 | 行序非时间轴 → 放弃时序解释 |
| Q17 | 分组内结构（辛普森检验） | 第一次 `np.argmax(vals)`（**IndexError**：tuple index out of range）；第二次改用 `np.unravel_index` | 按 K8V/CAT 分组 | B1 组内最大：Q7M3 C2M–D9Q −0.223 等；B2 组内最大：p2h7 V2–V4 −0.193、w8n1 V3–V4 −0.164、l6v2 V3–V5 −0.152 | 组内相关无一致结构 → 待逐对复核（Q22） |
| Q18 | 类型/行号依赖 | `mutual_info_classif(numerics, cat, random_state=0)`；与 `np.arange(len(df))` 的相关 | 数值列+类型列+行号 | MI(CAT↔数值) 全部 ≤0.0054；与行号 \|r\|≤0.049 | 类型列与行序均非因果变量 |
| Q19 | 工作簿内部元数据 | `zipfile.ZipFile(...).namelist()`；`read('xl/workbook.xml')`、`sharedStrings.xml`、`sheet1.xml`、`sheet2.xml` 头部 | xlsx 包 | 9 个成员；仅两个 sheet；无宏/隐藏名称；sharedStrings 为空；sheet1 有表头+冻结窗格；sheet2 首行即数据 | B2 无表头为事实；无隐藏元数据 |
| Q20 | 方差异质性 | `groupby(c).std()`；`scipy.stats.levene`（按类型分组） | 全列 | B1 Levene p 0.606–0.897；B2 p 0.069（V2）–0.806；组内 std 全表 | 无异方差/分组方差信号 |
| Q21 | **主因果发现** | `causallearn.search.ConstraintBased.PC.pc(df.values, alpha=0.01, indep_test='fisherz')` | B1 数值矩阵 (2400×5)、B2 (2599×6) | B1：唯一无向边 **M3N—D9Q**（邻接矩阵见第 5 节）；B2：**6×6 全零（空图）** | B1 弱边进入结论；B2 判为全独立 |
| Q22 | B1 四个关注对的分组复核 | `groupby('K8V')` 内逐对 `corr` + 组规模 | C2M–D9Q、C2M–M3N、C2M–A7K、M3N–D9Q × 8 组 | 组规模：F8R1 414、H6P4 465、M5W6 212、N3D7 355、Q7M3 103、R9X2 153、V4K8 349、Z2L9 349；C2M–D9Q 符号不一（V4K8 +0.041）；M3N–D9Q 组内全正（0.028–0.136） | 不引入类型条件结构；M3N–D9Q 作为总体弱边保留 |
| Q23 | 精确 p 值（指定对） | `scipy.stats.pearsonr` | 上述 5 对 | B1：M3N–D9Q r=0.0672 **p=0.000983**；C2M–A7K p=0.0185；C2M–D9Q p=0.0382；C2M–M3N p=0.7488；B2：V1–V6 p=0.0175、V2–V4 p=0.166 | B1 仅 M3N–D9Q 过 Bonferroni（10 检验，阈 0.005）；B2 V1–V6 不过（15 检验，阈 0.0033） |
| Q24 | B1 全配对 p 值排序 | `itertools.combinations` + `pearsonr` | B1 全部 10 对 | 最小 0.001（M3N–D9Q）、次 0.0185、0.0382，其余 ≥0.34 | 确认 B1 边的唯一性 |
| Q25 | B2 全配对 p 值排序 | 同上 | B2 全部 15 对 | 最小 0.0175（V1–V6），全部不显著（校正后） | B2 空图成立 |
| Q26 | 冻结最终结论 | `python -c "open('causal_results.md','w',encoding='utf-8').write('''...''')"` | — | 写入 `causal_results.md`（2,692 字节，逐表结论） | 最终答案落盘，不再修改 |
| Q27 | 核对落盘 | `Get-Content causal_results.md` | — | 内容与预期一致 | 报告阶段不改动该文件 |

---

## 7. 分支、冲突与稳健性

**候选解释的检查与取舍**（详见第 3 节）：辛普森/条件结构、类型因果、乘性共同因子、时序结构、隐藏表头——均检验后放弃或按事实采纳。

**冲突与解决**：
- B2 V2 的 ANOVA p=0.0476（边缘）与 MI=0、Levene p=0.069 冲突 → 按多重检验规则判为噪声，保留空图。
- B2 V1–V6 p=0.0175 与 PC 空图冲突 → 校正后不显著（阈 0.0033）→ 保留空图。
- B1 C2M–D9Q 在多个组内为负但整体 r=−0.042（p=0.038）不过校正，且组间符号不一致（V4K8 为正）→ **删除**该候选边。
- B1 M3N–D9Q：总体 p=0.001 过校正，且 8 个类型组内符号全部为正（0.028–0.136）→ **保留**为唯一弱边。
- B1 C2M–A7K r=0.048（p=0.019）不过校正 → 不作为边。

**未执行的稳健性步骤**（如实声明）：没有做 bootstrap、置换检验、方向加性噪声检验、交叉验证、重复采样，也没有对 PC 的 α 做敏感性扫描（仅用了 α=0.01 这一组）。

---

## 8. 错误与返工

| # | 错误 | 处理 | 结果是否受影响 |
|---|---|---|---|
| 1 | Q3 `read_only=True` 下 max_row/max_column 返回 None | 改用 `data_only=True` 普通模式 | 无 |
| 2 | Q4 `wb.items()` AttributeError | 改用 `wb.sheetnames` | 无 |
| 3 | Q6 PowerShell heredoc 解析错误（中文报错，"缺少文件规范"） | 放弃 heredoc，改用 `python -c` 单行 | 无 |
| 4 | Q7 `'Worksheet' has no len()` | 改用 `list(ws.iter_rows(values_only=True))` | 无 |
| 5 | Q11 `import importlib; importlib.util` AttributeError | 改为 `import importlib.util as u` | 无 |
| 6 | Q17 第一次分组相关 `np.argmax` 于元组列表 → IndexError | 重写为 `np.unravel_index` | 无（同一次查询重跑成功） |
| 7 | Q9 B2 describe 显示被截断（V3/V4 列隐藏） | 通过 Q20 的分组 std 表间接补足观察；未重跑 describe | 报告中如实标注"当时没有单独记录 V3/V4 整体 std" |

另：Q12 中"与 CAT 的相关"只用了 `c4t9` 一个哑变量作为代理（完整类别依赖由 Q10/Q18/Q20 补足）；这是实现上的简化，已在此说明。

---

## 9. 最终答案（冻结复述，与 `causal_results.md` 一致）

### B1（节点：K8V, C2M, M3N, F4R, D9Q, A7K）
- **因果变量/节点**：数值列 C2M、M3N、F4R、D9Q、A7K；K8V 为独立标签节点（ANOVA p>0.3、Levene p>0.6、MI≈0），不与任何数值节点连通。
- **直接关系**：仅 **M3N — D9Q**（无向）。证据：r=0.067，p=0.001，10 组两两检验经 Bonferroni 校正后唯一存活；PC（α=0.01，fisherz）输出同一无向边；8 个类型组内符号全为正。其余配对（含 C2M–A7K r=0.048、C2M–D9Q r=−0.042）校正后均不显著。
- **方向**：**不可识别**。数据近似线性高斯且效应极弱；未调用任何方向判定算法；不能排除潜在共同原因。
- **不确定性**：高。

### B2（节点：V1–V6, CAT）
- **因果变量/节点**：数值列 V1–V6；CAT 为独立标签节点（ANOVA 最小 p=0.048 仅 V2 边缘、MI≤0.0037、Levene p=0.069 边缘）。
- **直接关系**：**空图**。最大配对 V1–V6 r=0.047（p=0.0175）在 15 检验校正后不显著；PC 输出全零邻接矩阵；MI、平方方差、绝对值、滞后相关均无信号。
- **方向**：不适用（无任何边）。
- **不确定性**：中高。若存在真实边，其强度 |r|≲0.05 低于本样本量的可分辨阈值。

**两表关系**：独立分析；B1 的弱 M3N–D9Q 边不迁移到 B2。

---

## 10. 交付物

| 文件 | 大小 | 修改时间 | 性质 | SHA256 |
|---|---|---|---|---|
| `type_column_causal_blind.xlsx` | 280,431 | 21:54:22 | 原始输入（未改动） | `6079D097BB39F96E9DA5C3DFA91FC5D4DE8D5A97CC16AB611E7AEC5E71445910` |
| `B1.csv` | 151,244 | 23:29:33 | 第一阶段中间导出（openpyxl 全量 dump，含表头 2401 行） | `8A4510D18FCB51D6E145673BE727576F305BA66E9F903055470433B95F0A600D` |
| `B2.csv` | 193,275 | 23:29:33 | 第一阶段中间导出（无表头 2600 行） | `B343D34AB41367517A83EB9FBE5444C74B7CD752A47EFBCD473D28252EF37B0E` |
| `causal_results.md` | 2,692 | 23:33:34 | **第一阶段冻结的最终结论**（逐表） | `02CC8A766DAB4BCCE546B3E5BF23D254C5269ECE37F933BCD9735E13FF2CB69E` |

- **没有**保存任何脚本文件、日志文件或图形；所有分析均以 `python -c` 单行命令执行，命令与输出仅存在于本对话记录中。
- 报告阶段创建的新文件：**无**（本报告为聊天交付物；报告阶段的 4 项只读操作已在上文第 0 节披露）。
- 文件哈希与 Python 版本为报告阶段补充核验所得；其余环境信息（第三方库具体版本、逐条时间戳、临时内存中的完整数值明细）当时没有记录，无法从现有记录确认。