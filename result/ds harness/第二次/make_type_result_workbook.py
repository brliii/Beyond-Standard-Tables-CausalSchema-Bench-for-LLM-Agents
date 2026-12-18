# -*- coding: utf-8 -*-
"""Build the type-column causal discovery result workbook."""
import math
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

INPUT = Path(r"D:\陈薇老师课题组\CausalSchema Unit\outputs\20261218-01a2886d-type-causal\type_column_causal_blind.xlsx")
OUTPUT = Path(r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\type_column_causal_result.xlsx")

b1 = pd.read_excel(INPUT, sheet_name="B1", header=0)
b2 = pd.read_excel(INPUT, sheet_name="B2", header=None)

B1_NUMS = ["C2M", "M3N", "F4R", "D9Q", "A7K"]
B2_NUMS = [0, 1, 2, 3, 4, 6]
B2_NAMES = [f"V{i+1}" for i in range(6)]


def z_p(r, n, k=0):
    """Two-sided Fisher-z p value for a partial correlation."""
    r = float(np.clip(r, -0.999999, 0.999999))
    z = math.atanh(r) * math.sqrt(n - k - 3)
    return math.erfc(abs(z) / math.sqrt(2.0))


def p_text(p):
    if p == 0:
        return "<1e-300"
    if p < 1e-3:
        return f"{p:.2e}"
    if p < 0.01:
        return f"{p:.4f}"
    return f"{p:.3f}"


# Group statistics and top pair per type.
def group_rows(df, nums, type_col, names, maxp, boot, group_head):
    rows = []
    for t in sorted(df[type_col].astype(str).unique()):
        g = df[df[type_col].astype(str) == t]
        n = len(g)
        best = None
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                r = float(np.corrcoef(g[nums[i]].values, g[nums[j]].values)[0, 1])
                if best is None or abs(r) > abs(best[2]):
                    best = (i, j, r)
        i, j, r = best
        p = z_p(r, n)
        bdir, brev = boot[t]
        conf = group_head[t][0]
        note = group_head[t][1]
        rows.append([t, n, f"{names[i]} — {names[j]}", round(r, 3), p_text(p),
                     p_text(maxp[t]), bdir, conf, note])
    return rows


B1_MAXP = {"F8R1": 0.038, "H6P4": 0.642, "M5W6": 0.924, "N3D7": 0.572,
           "Q7M3": 0.192, "R9X2": 0.654, "V4K8": 0.274, "Z2L9": 0.224}
B1_BOOT = {"F8R1": ("49% M3N→D9Q; 8% 反向", ""),
           "H6P4": ("26% C2M→M3N", ""),
           "M5W6": ("11% F4R→A7K", ""),
           "N3D7": ("21% M3N→F4R", ""),
           "Q7M3": ("48% C2M→D9Q; 12% 反向", ""),
           "R9X2": ("30% C2M→D9Q", ""),
           "V4K8": ("41% C2M→F4R; 3% 反向", ""),
           "Z2L9": ("29% C2M→D9Q; 6% 反向", "")}
B1_HEAD = {
    "F8R1": ("中低", "组内总依赖边缘显著；BIC唯一保留；但类型异质性不显著，可能是共享弱边"),
    "H6P4": ("很低", "组内总依赖不显著；仅作候选"),
    "M5W6": ("很低", "组内总依赖不显著；仅作候选"),
    "N3D7": ("很低", "组内总依赖不显著；仅作候选"),
    "Q7M3": ("低", "组内总依赖不显著；n=103，相关估计不稳定"),
    "R9X2": ("很低", "组内总依赖不显著；仅作候选"),
    "V4K8": ("低", "组内总依赖不显著；仅作候选"),
    "Z2L9": ("低", "组内总依赖不显著；仅作候选"),
}

B2_MAXP = {"c4t9": 0.528, "d3r8": 0.850, "j5s3": 0.634, "l6v2": 0.436,
           "p2h7": 0.004, "w8n1": 0.070, "y9b4": 0.528}
B2_BOOT = {"c4t9": ("29% V1→V2", ""),
           "d3r8": ("13% V3→V6", ""),
           "j5s3": ("23% V2→V5", ""),
           "l6v2": ("29% V3→V5; 17% 反向", ""),
           "p2h7": ("63% V2→V4; 25% 反向", ""),
           "w8n1": ("36% V3→V4; 24% 反向", ""),
           "y9b4": ("23% V1→V6", "")}
B2_HEAD = {
    "c4t9": ("低", "组内总依赖不显著；仅作候选"),
    "d3r8": ("很低", "组内总依赖不显著；仅作候选"),
    "j5s3": ("很低", "组内总依赖不显著；仅作候选"),
    "l6v2": ("低", "组内总依赖不显著；另有 V1—V6 r≈0.13"),
    "p2h7": ("中低", "最突出的类型内信号；类型间 V2–V4 异质性 p≈0.01；方向低置信"),
    "w8n1": ("低", "组内总依赖边缘；方向低置信"),
    "y9b4": ("低", "组内总依赖不显著；仅作候选"),
}

# Pooled values
B1_POOL = [("M3N", "D9Q", 0.067, 2400, "BIC + PC", "中低",
            "B1 近高斯；方向不可识别"),
           ("C2M", "A7K", 0.048, 2400, "PC + AIC", "低",
            "BIC 未保留；弱相关"),
           ("C2M", "D9Q", -0.042, 2400, "AIC", "低",
            "BIC 未保留；弱相关")]
B2_POOL = [("V1", "V6", 0.047, 2600, "PC + AIC", "很低",
            "BIC 未保留；方向不可靠"),
           ("V3", "V4", -0.031, 2600, "AIC", "很低",
            "BIC/PC 未保留；非常弱")]

TITLE_FILL = PatternFill("solid", fgColor="D9EAF7")
HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
NOTE_FILL = PatternFill("solid", fgColor="F2F2F2")
HIGH_FILL = PatternFill("solid", fgColor="E2F0D9")
MID_FILL = PatternFill("solid", fgColor="FFF2CC")
LOW_FILL = PatternFill("solid", fgColor="FCE4D6")
GRAY_FILL = PatternFill("solid", fgColor="EDEDED")
WHITE_BOLD = Font(color="FFFFFF", bold=True)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_sheet(ws, title, summary, headers, rows, notes, conf_col=None, freeze="A5"):
    ncols = len(headers)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    ws["A1"] = title
    ws["A1"].font = Font(bold=True, size=14)
    ws["A1"].fill = TITLE_FILL
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    ws["A2"] = summary
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws["A2"].fill = NOTE_FILL
    ws.row_dimensions[2].height = 52
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=4, column=j, value=h)
        c.fill = HEADER_FILL
        c.font = WHITE_BOLD
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[4].height = 36
    for i, row in enumerate(rows, 5):
        for j, value in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=value)
            c.border = BORDER
            c.alignment = Alignment(vertical="top", wrap_text=(j == ncols))
            if conf_col and j == conf_col:
                v = str(value)
                if "中" in v:
                    c.fill = MID_FILL
                elif "低" in v:
                    c.fill = LOW_FILL
                elif "很高" in v:
                    c.fill = HIGH_FILL
                else:
                    c.fill = GRAY_FILL
    last = 4 + len(rows)
    ws.auto_filter.ref = f"A4:{get_column_letter(ncols)}{last}"
    r = last + 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncols)
    ws.cell(row=r, column=1, value="方法与判读说明").font = Font(bold=True)
    r += 1
    for note in notes:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncols)
        c = ws.cell(row=r, column=1, value=note)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        c.fill = NOTE_FILL
        ws.row_dimensions[r].height = max(18, 15 * (len(note) // 75 + 1))
        r += 1
    ws.freeze_panes = freeze
    widths = [16, 10, 22, 11, 11, 13, 30, 11, 12, 58]
    for j, width in enumerate(widths[:ncols], 1):
        ws.column_dimensions[get_column_letter(j)].width = width


def main():
    wb = Workbook()
    wb.remove(wb.active)

    rows1 = group_rows(b1, B1_NUMS, "K8V", B1_NUMS, B1_MAXP, B1_BOOT, B1_HEAD)
    pooled1 = []
    for k, (a, b, r, n, sel, conf, note) in enumerate(B1_POOL, 1):
        p = z_p(r, n)
        pooled1.append([k, a, b, "无向/方向不可识别", "不可识别", round(r, 3),
                        p_text(p), sel, conf, note])
    ws1 = wb.create_sheet("B1_结果")
    style_sheet(
        ws1,
        "B1 类型列因果发现结果（5 个数值变量 + 类型列，n=2400，8 类型）",
        "总体 BIC 支持 M3N—D9Q；AIC 另支持 C2M—A7K、C2M—D9Q。B1 近似高斯，方向不可识别；类型内仅 F8R1 有边缘组内依赖信号。类型列本身没有稳定的均值/方差/全局相关效应。",
        ["编号", "变量A", "变量B", "关系", "方向", "相关r", "双侧p", "选择依据", "置信度", "说明"],
        pooled1,
        [
            "B1 行数 2400，类型列 K8V 共 8 类；数值变量 C2M、M3N、F4R、D9Q、A7K。",
            "总体 BIC 仅保留 M3N—D9Q；AIC 保留 C2M—D9Q、C2M—A7K、M3N—D9Q。PC(α=0.05) 保留 C2M—A7K、M3N—D9Q。",
            "B1 各变量偏度约 −0.03~0.02、峰度约 −0.04~0.23，近似高斯；因此观测数据不能唯一识别这些边的方向，只能报告无向边/CPDAG。",
            "形式上可写为 C2M→A7K、C2M→D9Q、M3N→D9Q 的一个等价 DAG，但方向没有数据支持，不应视为已识别因果方向。",
            "类型列检验：均值效应 eta² 0.000~0.003（置换 p 均>0.3），方差效应 eta² 0.001~0.003（p 均>0.4），相关矩阵全局异质性 p≈0.95。没有证据表明类型列是数值变量的原因或结果。",
            "类型内分析见 B1_类型内候选表；除 F8R1 外，组内 max|r| 置换检验均不显著。",
            "方法：类型效应置换检验、相关矩阵异质性检验、BIC/AIC DAG 搜索、PC、100 次自助 BIC、DirectLiNGAM；p 值为双侧 Fisher-z 值。",
        ], conf_col=9)
    # Append type-specific table below notes; easier: create separate sheet.
    ws1b = wb.create_sheet("B1_类型内候选")
    style_sheet(
        ws1b,
        "B1 各类型内最强候选边（探索性）",
        "每个类型只列出组内 |r| 最大的变量对；这些是候选边，不等于该类型只有这一条边，也不等于类型列是因果变量。",
        ["类型", "n", "最强候选边", "r", "双侧p", "组内max|r|置换p", "Bootstrap BIC方向", "置信度", "说明"],
        rows1,
        [
            "组内 max|r| 置换 p 是对每个类型单独检验“该类型是否存在任何相关结构”，500 次置换。",
            "只有 F8R1（p≈0.038）达到 0.05；其余类型均未达到。Q7M3 的边 p≈0.023，但组内总体检验 p≈0.192，n=103，需谨慎。",
            "Bootstrap BIC 为 100 次自助重采样的结构频率；B1 近高斯，方向不可识别，频率只反映模型排序稳定性，不是因果方向概率。",
            "类型列整体与数值变量无稳定关系；若将其视为环境/机制标签，这些类型内边可作为后续假设，而非确认结论。",
        ], conf_col=8)

    rows2 = group_rows(b2, B2_NUMS, 5, B2_NAMES, B2_MAXP, B2_BOOT, B2_HEAD)
    pooled2 = []
    for k, (a, b, r, n, sel, conf, note) in enumerate(B2_POOL, 1):
        p = z_p(r, n)
        pooled2.append([k, a, b, "无向/方向未定", "极低", round(r, 3),
                        p_text(p), sel, conf, note])
    ws2 = wb.create_sheet("B2_结果")
    style_sheet(
        ws2,
        "B2 类型列因果发现结果（6 个数值变量 + 类型列，n=2600，7 类型）",
        "总体 BIC 没有保留任何边；V1—V6 仅有很弱信号。类型列基本独立，但存在类型内 V2–V4 关系的异质性：p2h7 组最突出。B2 为明显重尾分布。",
        ["编号", "变量A", "变量B", "关系", "方向", "相关r", "双侧p", "选择依据", "置信度", "说明"],
        pooled2,
        [
            "B2 共 2600 行；数值变量按列顺序记为 V1–V6（列 1–5 与列 7），类型列在列 6（Excel F 列）。",
            "总体 BIC 无任何边；PC(α=0.05) 只保留 V1—V6；AIC 保留 V1—V6、V3—V4。数值相关都很弱（|r|≤0.047）。",
            "B2 各变量峰度约 2.4–3.4，重尾明显；不能直接按高斯线性系统解释。DirectLiNGAM 总体顺序为 V1→V6→V4→V2→V5→V3，但边很弱，方向稳定性很低。",
            "类型列均值效应仅 V2 的 p≈0.041；方差效应 V1 的 p≈0.01；其余均不显著。相关矩阵全局异质性 p≈0.166。",
            "唯一较突出的类型内结构是 p2h7：V2—V4 r≈−0.193，p≈0.00012，组内 max|r| 置换 p≈0.004；V2–V4 的类型间异质性 p≈0.01。",
            "但 p2h7 的 V2–V4 方向不稳定：BIC/自助 BIC 偏向 V2→V4（63%），DirectLiNGAM 组内顺序偏向 V4→V2。应报告为低置信候选，不可当作已确定方向。",
            "鉴于 7×15=105 个类型×变量对存在多重比较，类型内小 p 值需谨慎；总体层面没有足以支持唯一有向图的结构。",
        ], conf_col=9)

    ws2b = wb.create_sheet("B2_类型内候选")
    style_sheet(
        ws2b,
        "B2 各类型内最强候选边（探索性）",
        "每个类型列出组内 |r| 最大的变量对；这些是候选边。若把类型列当作环境/机制标签，p2h7 的 V2—V4 是最值得优先验证的一条。",
        ["类型", "n", "最强候选边", "r", "双侧p", "组内max|r|置换p", "Bootstrap BIC方向", "置信度", "说明"],
        rows2,
        [
            "组内 max|r| 置换 p 每类单独做 500 次置换；仅 p2h7 达到 0.05（p≈0.004），w8n1 边缘（p≈0.070）。",
            "p2h7：V2—V4 r≈−0.193，n=387，p≈0.00012；类型异质性检验 p≈0.01。",
            "w8n1：V3—V4 r≈−0.164，n=274，p≈0.0066；组内总体 p≈0.070。",
            "B2 为重尾分布；Spearman 复核仍支持 p2h7 的 V2—V4 为负相关（ρ≈−0.22），不是单纯由极端值造成。",
            "方向：p2h7 自助 BIC 支持 V2→V4 63%、反向 25%；但 DirectLiNGAM 组内顺序支持 V4→V2，因此方向置信度低。",
        ], conf_col=8)

    # Type diagnosis sheet
    type_rows = []
    for name, df, nums, tcol, labels in [
        ("B1", b1, B1_NUMS, "K8V", B1_NUMS),
        ("B2", b2, B2_NUMS, 5, B2_NAMES),
    ]:
        for label, c in zip(labels, nums):
            if name == "B1":
                mean_eta, mean_p = {"C2M": (.003, .337), "M3N": (.001, .864), "F4R": (.002, .745),
                                    "D9Q": (.002, .689), "A7K": (.000, .995)}[label]
                var_eta, var_p = {"C2M": (.001, .928), "M3N": (.0021, .678), "F4R": (.0027, .444),
                                  "D9Q": (.0015, .834), "A7K": (.0018, .746)}[label]
            else:
                mean_eta, mean_p = {0: (.002, .577), 1: (.005, .041), 2: (.002, .486),
                                    3: (.001, .801), 4: (.002, .572), 6: (.002, .564)}[c]
                var_eta, var_p = {0: (.0021, .480), 1: (.0066, .010), 2: (.0011, .842),
                                  3: (.0025, .340), 4: (.0037, .186), 6: (.0025, .438)}[c]
            type_rows.append([name, label, mean_eta, p_text(mean_p), var_eta, p_text(var_p)])
    ws3 = wb.create_sheet("类型列检验")
    style_sheet(
        ws3,
        "类型列与数值变量的关系检验",
        "均值、方差与全局相关异质性均未显示类型列是数值变量的稳定原因；唯一明显的类型-关系交互是 B2 的 V2–V4。",
        ["表", "数值变量", "均值效应 eta²", "均值置换p", "方差效应 eta²", "方差置换p"],
        type_rows,
        [
            "均值效应：每组均值差异解释的方差比例 eta²，1000 次类型标签置换得到 p。",
            "方差效应：对中心化平方值做同样的 eta² 置换检验。",
            "全局相关异质性：B1 p≈0.952，B2 p≈0.166；没有足够证据支持类型列产生完全不同的相关矩阵。",
            "B2 的 V2–V4 类型间异质性 p≈0.01；B2 的 p2h7 组内 max|r| 置换 p≈0.004。",
            "类型可由数值变量预测吗？kNN(15) 五折正确率 B1≈0.165（基线 0.194），B2≈0.177（基线 0.209），低于多数类基线，未显示类型是数值变量的函数。",
            "B1 近似高斯；B2 峰度 2.4–3.4，重尾。B1 的因果方向不可识别；B2 方向识别也不稳定。",
        ])

    # Methods sheet
    ws4 = wb.create_sheet("方法说明")
    style_sheet(
        ws4,
        "方法、数据结构和限制",
        "本次分析完全基于用户指定的 type_column_causal_blind.xlsx；未读取其他业务文件。",
        ["项目", "内容"],
        [
            ["数据源", "type_column_causal_blind.xlsx，工作表 B1、B2"],
            ["B1", "2400 行；类型列 K8V（8 类）；数值变量 C2M、M3N、F4R、D9Q、A7K"],
            ["B2", "2600 行；无表头；数值变量 V1–V6（列 1–5、7）；类型列在列 6"],
            ["类型列角色", "先检验类型对数值变量的均值/方差/相关结构影响；总体无稳定影响，仅在 B2 V2–V4 出现交互信号"],
            ["总体结构", "BIC/AIC 精确 DAG 搜索、PC Fisher-z 条件独立、DirectLiNGAM"],
            ["类型内结构", "每个类型单独做 BIC/AIC、PC、LiNGAM；100 次自助 BIC；组内 max|r| 置换检验"],
            ["方向", "B1 近似高斯，方向不可识别；B2 重尾但样本内方向检验不稳定，所有类型内方向仅作候选"],
            ["p 值", "双侧 Fisher-z p=erfc(|z|/√2)；置换检验给出经验 p"],
            ["限制", "弱信号、多重比较、类型数多；BIC 可能漏边，AIC 可能多边；结论应视为候选因果结构"],
            ["未做", "未读取其他文件、未使用外部数据、未读取真值"],
        ],
        ["本报告没有读取其他业务文件；所有计算均使用该工作簿。",
         "B1 的因果方向不可识别；B2 与类型内边均为弱信号候选，不建议当作确认结论。"] )

    wb.save(OUTPUT)
    print("saved", OUTPUT)


if __name__ == "__main__":
    main()
