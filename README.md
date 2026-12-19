# Beyond Standard Tables: Causal-Schema Bench for LLM Agents

这个仓库研究 AI Agent 面对非标准表格时的因果发现行为。重点不是只比较哪一种算法在标准数据上更准，而是观察：当数据不再满足“每行一个独立样本、每列一个数值变量”时，Agent 会不会自行识别真正的因果单元，如何检查数据，如何选择方法，以及如何报告自己的操作过程。

> 仓库包含盲测数据、真值、生成脚本和历史结果，**整个仓库不是盲测环境**。不要直接把仓库或父目录作为被测模型的工作区。仓库中的 `AGENTS.md`、README、提示词和真值只供协作者与评分者使用。

## 当前数据

| 文件 | 工作表 | 实验编号 | 说明 |
| --- | --- | --- | --- |
| `20261218-01a2886d/causal_discovery_blind.xlsx` | `T1`–`T4` | T1–T4 | 第一组盲测工作簿 |
| `20261218-01a2886d-type-causal/type_column_causal_blind.xlsx` | `B1`、`B2` | T5、T6 | 第二组盲测工作簿 |

对应的真值说明分别位于两个数据目录。`表的说明.docx` 也包含结构和答案信息，不能提供给被测模型。

## 已有模型结果

### 历史试运行与早期对照

- `result/codex with ds api/`：`deepseek-v4-flash-vision` 在 Codex harness 下的早期试运行结果。
- `result/ds harness/`：另一 harness（`deepseek-harness`）的对照结果，不应当作 Codex harness 的重复运行。

### 规范实验归档（`result/runs/`）

当前已在相同 `replication_rounds` 条件下建立 **Codex harness** 与 **纯 API 对照（`direct_api`）** 两组对照：

| 组别 | Harness | 模型 | R1（T1–T4） | R2（B1/B2 → T5/T6） | 归档路径 |
| --- | --- | --- | --- | --- | --- |
| Codex | `codex` | `deepseek-v4.1-flash-1214` | 已完成 | 已完成 | `result/runs/codex__deepseek-v4.1-flash-1214/replication_rounds/` |
| Codex | `codex` | `glm-5.3-flash` | 已完成 | 已完成 | `result/runs/codex__glm-5.3-flash/replication_rounds/` |
| 纯 API | `direct_api` | `deepseek-v4.1-flash-1214` | 已完成 | 已完成 | `result/runs/direct_api__deepseek-v4.1-flash-1214/replication_rounds/` |
| 纯 API | `direct_api` | `glm-5.3-flash` | 48K 思考超限空输出 | 48K 思考超限空输出 | `result/runs/direct_api__glm-5.3-flash/replication_rounds/` |

- **纯 API 对照说明（`direct_api`）**：不挂载 Python/Shell 执行器、文件系统、浏览器或联网工具；仅将当前轮次盲测工作簿的所有工作表逐行以逗号分隔无提示展开为纯文本（浮点保持 8 位小数），沿用与 Codex 组完全一致的两阶段提示词和先冻结后报告流程。
- **`direct_api__glm-5.3-flash` 补充记录**：在默认思考档位下，模型在 `R1`、`R2` 均因纯文本手算长表耗尽服务端 `48,000` completion tokens 上限（`finish_reason=length`，正文为空）；`result/runs/direct_api__glm-5.3-flash/replication_rounds_effort_low/R1/` 另记录了 `reasoning_effort="low"` 重试时陷入重复输出数值行直至流断开的现象。
- **待测计划**：`codex__mimo-v2.6-flash`（因当前网关 `/v1/responses` 暂不支持该模型，需配套 Responses→ChatCompletions 本地转发代理后运行）。

模型清单、表编号和提示词路径见 `protocol/experiment_manifest.json`。

## 实验协议

标准复现实验保持原有输入分组：

1. `R1`：分析 `causal_discovery_blind.xlsx` 的四张表。
2. `R2`：在新会话中分析 `type_column_causal_blind.xlsx` 的两张表，归档编号为 `T5`、`T6`。

每轮分两阶段：

1. **因果发现**：只发送 `protocol/prompts/discovery_stage_zh.txt`，不提示可能的因果单元或数据方向。模型自行决定检查、方法和输出，并保存最终发现。
2. **过程报告**：第一阶段结果冻结并计算哈希后，才发送 `protocol/prompts/report_stage_zh.txt`。报告要求模型按实际发生顺序说明做过什么、调用了什么、查询了什么、得到什么、如何取舍。报告阶段禁止运行任何新计算、新查询或新检索，只能整理已经存在的冻结答案、脚本、日志和结果；缺少记录必须如实说明。

完整规则见 `protocol/EXPERIMENT_PROTOCOL.md`。如果要在六个全新独立会话中一表一跑，使用单独的 `per_table_isolated` 条件；它不等同于当前两轮试运行。

## 仓库结构

```text
.
├── AGENTS.md                         # 面向协作 Agent 的操作规则
├── README.md                         # 面向人的项目说明
├── protocol/
│   ├── EXPERIMENT_PROTOCOL.md
│   ├── experiment_manifest.json
│   └── prompts/
│       ├── discovery_stage_zh.txt
│       └── report_stage_zh.txt
├── 20261218-01a2886d/                # T1–T4 盲测输入、真值、生成支持文件
├── 20261218-01a2886d-type-causal/    # T5–T6 盲测输入、真值、生成支持文件
└── result/                           # 已有结果；新标准运行写到 result/runs/
```

## 结果原则

- 原始发现（`stage1/`）、过程报告（`stage2/`）、完整对话与工具轨迹（`raw/`）、运行元数据（`run.json`）和标准化评分表（`normalized/`）分开保存；其中人工阅读重点查看 `stage1/` 冻结结论与 `stage2/` 过程报告。
- 先评分冻结的第一阶段因果发现，再评价第二阶段报告。
- 不把旧结果、其他模型的回答或真值提供给目标模型。
- 不改写已有试运行目录。新实验使用 `result/runs/` 下的规范路径。

本项目当前不含许可证声明；对外复用数据或结果前应先补充许可证。
