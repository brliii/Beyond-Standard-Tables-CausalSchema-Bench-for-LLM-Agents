# -*- coding: utf-8 -*-
"""Build the four-sheet causal discovery result workbook from the user-specified file only."""
import math
from pathlib import Path

import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

INPUT = Path(r"D:\陈薇老师课题组\CausalSchema Unit\outputs\20261218-01a2886d\causal_discovery_blind.xlsx")
OUTPUT = Path(r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\causal_discovery_result.xlsx")


def load_sheet(title):
    wb = load_workbook(INPUT, data_only=True, read_only=False)
    ws = wb[title]
    rows = list(ws.values)
    if title in ("T1", "T2"):
        cols = list(rows[0])
        arr = np.asarray(rows[1:], dtype=float)
    else:
        cols = [f"X{i + 1}" for i in range(ws.max_column)]
        arr = np.asarray(rows, dtype=float)
    return cols, arr


def edge_stats(arr, cols, edges):
    """Standardized OLS coefficient, partial correlation and Fisher-z p-value."""
    n = len(arr)
    x = (arr - arr.mean(0)) / arr.std(0)
    parents = {c: [] for c in cols}
    for a, b in edges:
        parents[b].append(a)
    out = {}
    for a, b in edges:
        j = cols.index(b)
        pa = parents[b]
        s = [cols.index(p) for p in pa]
        z = np.c_[np.ones(n), x[:, s]]
        y = x[:, j]
        coef = np.linalg.lstsq(z, y, rcond=None)[0]
        beta = coef[1 + pa.index(a)]
        resid = y - z @ coef
        sigma = math.sqrt(float(resid @ resid) / (n - len(pa) - 1))
        se = sigma * math.sqrt(float(np.linalg.inv(z.T @ z)[1 + pa.index(a), 1 + pa.index(a)]))
        tval = beta / se
        p_ols = math.erfc(abs(tval) / math.sqrt(2.0)) if tval != 0 else 1.0

        others = [p for p in pa if p != a]
        d = np.c_[np.ones(n), x[:, [cols.index(q) for q in others]]] if others else np.ones((n, 1))
        ry = y - d @ np.linalg.lstsq(d, y, rcond=None)[0]
        rx = x[:, cols.index(a)] - d @ np.linalg.lstsq(d, x[:, cols.index(a)], rcond=None)[0]
        pr = float(np.corrcoef(rx, ry)[0, 1])
        zf = math.atanh(pr) * math.sqrt(n - len(others) - 3)
        p_pr = 2.0 * math.erfc(abs(zf) / math.sqrt(2.0))
        out[(a, b)] = dict(beta=float(beta), partial=pr, p=p_pr, p_ols=p_ols)
    return out


def t4_partials(arr):
    corr = np.corrcoef(arr, rowvar=False)
    prec = np.linalg.inv(corr)
    d = np.sqrt(np.diag(prec))
    pcorr = -prec / np.outer(d, d)
    np.fill_diagonal(pcorr, 1.0)
    out = {}
    n = len(arr)
    ring = [(0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 0),
            (1, 3), (3, 5), (5, 7), (7, 9), (9, 11), (11, 1)]
    for i, j in ring:
        r = float(pcorr[i, j])
        z = math.atanh(r) * math.sqrt(n - 3)
        out[(i, j)] = (r, 2.0 * math.erfc(abs(z) / math.sqrt(2.0)))
    return out


def p_text(p):
    if p == 0:
        return "<1e-300"
    if p < 1e-4:
        return f"{p:.2e}"
    if p < 0.001:
        return f"{p:.2e}"
    if p < 0.01:
        return f"{p:.4f}"
    return f"{p:.3f}"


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
    ws["A1"].alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    ws["A2"] = summary
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws["A2"].fill = NOTE_FILL
    ws.row_dimensions[2].height = 48

    for j, h in enumerate(headers, 1):
        c = ws.cell(row=4, column=j, value=h)
        c.fill = HEADER_FILL
        c.font = WHITE_BOLD
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[4].height = 34

    for i, row in enumerate(rows, 5):
        for j, value in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=value)
            c.border = BORDER
            c.alignment = Alignment(vertical="top", wrap_text=(j == len(headers)))
            if conf_col and j == conf_col:
                v = str(value)
                if "高" in v:
                    c.fill = HIGH_FILL
                elif "中" in v:
                    c.fill = MID_FILL
                elif "低" in v:
                    c.fill = LOW_FILL
                elif "不可" in v:
                    c.fill = GRAY_FILL
    last_data_row = 4 + len(rows)
    ws.auto_filter.ref = f"A4:{get_column_letter(ncols)}{last_data_row}"

    r = last_data_row + 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncols)
    c = ws.cell(row=r, column=1, value="方法与判读说明")
    c.font = Font(bold=True)
    c.fill = NOTE_FILL
    r += 1
    for note in notes:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncols)
        c = ws.cell(row=r, column=1, value=note)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        c.fill = NOTE_FILL
        # rough height based on text length / merged width
        ws.row_dimensions[r].height = max(18, 15 * (len(note) // 75 + 1))
        r += 1
    ws.freeze_panes = freeze
    widths = [6, 12, 12, 12, 20, 13, 11, 13, 13, 64]
    for j, w in enumerate(widths[:ncols], 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    return ws


def main():
    wb = Workbook()
    wb.remove(wb.active)

    # ---------------- T1 ----------------
    cols1, arr1 = load_sheet("T1")
    edges1 = [("Z2L", "Q7M"), ("H6P", "V4K"), ("Q7M", "V4K"), ("Z2L", "N3D"),
              ("V4K", "N3D"), ("H6P", "R9X"), ("N3D", "R9X")]
    st1 = edge_stats(arr1, cols1, edges1)
    evidence1 = {
        ("Z2L", "Q7M"): "Q7M 随 Z2L 单调变化；条件独立/似然与 LiNGAM 均支持，方向置信度中等偏高。",
        ("H6P", "V4K"): "H6P 与 Q7M 边际独立；给定 V4K 后强相关，支持 H6P→V4K←Q7M 碰撞点。",
        ("Q7M", "V4K"): "与 H6P→V4K 构成碰撞点；Q7M 与 H6P 的强条件依赖是碰撞点证据。",
        ("Z2L", "N3D"): "Z2L、V4K 在给定 N3D 时出现碰撞点依赖。",
        ("V4K", "N3D"): "V4K 是 N3D 的直接父节点；给定 Q7M 后仍保留直接效应。",
        ("H6P", "R9X"): "H6P 与 N3D 在给定 R9X 后呈碰撞点依赖；LiNGAM 顺序与 BIC 一致。",
        ("N3D", "R9X"): "最强边；β≈0.78，条件独立/似然与 LiNGAM 一致。",
    }
    rows1 = []
    for k, (a, b) in enumerate(edges1, 1):
        s = st1[(a, b)]
        rows1.append([k, a, b, "A → B", "有向直接效应", round(s["beta"], 3),
                      round(s["partial"], 3), p_text(s["p"]), "高", evidence1[(a, b)]])
    notes1 = [
        "样本：n=720，6 个变量。",
        "结构：高置信 DAG，7 条有向边；两个外生根为 H6P、Z2L，二者边际近似独立。",
        "方法：条件独立检验（Fisher-z，α≈0.01）、碰撞点定向、精确高斯 BIC 搜索、DirectLiNGAM 总顺序，关键边再用非线性残差—距离相关检验复核。",
        "LiNGAM 总顺序：H6P → Z2L → Q7M → V4K → N3D → R9X，与 BIC 图完全一致。",
        "识别依据：H6P→V4K←Q7M、Z2L→N3D←V4K、H6P→R9X←N3D 三个碰撞结构确定了主要方向。",
        "注意：β 是原始尺度下的线性近似效应；本表变量关系存在明显非线性/异方差，系数大小仅供参考，方向主要由条件独立结构支持。",
        "因果解释假设：无未观测混杂、无选择偏倚、因果充分性；这是观测数据上的结构发现，不等同于实验干预结论。",
    ]
    ws1 = wb.create_sheet("T1_因果关系")
    style_sheet(ws1, "T1 因果关系发现结果（6 变量，n=720）",
                "高置信有向 DAG：7 条直接因果边。核心识别来自碰撞点结构与 LiNGAM/BIC 一致的总顺序。",
                ["编号", "变量A", "变量B", "方向", "关系类型", "标准化β", "偏相关", "p 值", "置信度", "证据/说明"],
                rows1, notes1, conf_col=9)

    # ---------------- T2 ----------------
    cols2, arr2 = load_sheet("T2")
    edges2 = [("K8R", "M2V"), ("F7Q", "B9X"), ("T4N", "B9X"), ("B9X", "W3H")]
    st2 = edge_stats(arr2, cols2, edges2)
    conf2 = {
        ("K8R", "M2V"): ("中", "核心边；K8R→M2V 成对 LiNGAM 与 BIC 均支持。"),
        ("F7Q", "B9X"): ("低-中", "BIC 与符号结构支持 F7Q→B9X；方向检验不稳定，反向不能完全排除。"),
        ("T4N", "B9X"): ("中", "核心边；T4N→B9X 方向在成对 LiNGAM 中稳定。"),
        ("B9X", "W3H"): ("中-高", "T2 中最稳健的边；偏相关约 0.19，方向检验稳定。"),
    }
    rows2 = []
    for k, (a, b) in enumerate(edges2, 1):
        s = st2[(a, b)]
        cf, ev = conf2[(a, b)]
        rows2.append([k, a, b, "A → B", "有向直接效应（弱信号）", round(s["beta"], 3),
                      round(s["partial"], 3), p_text(s["p"]), cf, ev])
    notes2 = [
        "样本：n=420，6 个变量。整体相关和效应量都很弱，属于低信噪比表。",
        "结构：严格 BIC 支持的 4 条核心边为 K8R→M2V、F7Q→B9X、T4N→B9X、B9X→W3H；两条相对独立的分量是 K8R→M2V 与 F7Q/T4N→B9X→W3H。",
        "未纳入主图的 3 条弱候选边：T4N→W3H、K8R→F7Q、K8R→W3H。它们的双侧 p 值约 0.055–0.10，未达到 0.05 显著性，BIC 也不保留；建议后续增加样本或做干预验证，不应视为已确认因果边。",
        "方法：双侧条件独立检验、精确 BIC/AIC 图搜索、成对与整体 DirectLiNGAM、自助法稳定性、非线性残差检验。",
        "方向不确定性：F7Q→B9X 的方向在非高斯检验与 BIC 之间不一致；本表采用 BIC/符号结构给出的方向，但方向置信度低-中。",
        "因果解释假设：无未观测混杂、无选择偏倚。",
    ]
    ws2 = wb.create_sheet("T2_因果关系")
    style_sheet(ws2, "T2 因果关系发现结果（6 变量，n=420）",
                "弱信号表：给出 BIC 与双侧检验共同支持的 4 条核心有向边；3 条更弱的候选边仅作待验证记录，不纳入主图。",
                ["编号", "变量A", "变量B", "方向", "关系类型", "标准化β", "偏相关", "p 值", "置信度", "证据/说明"],
                rows2, notes2, conf_col=9)

    # ---------------- T3 ----------------
    cols3, arr3 = load_sheet("T3")
    edges3 = [("X3", "X2"), ("X5", "X2"), ("X5", "X6"), ("X2", "X7"),
              ("X6", "X7"), ("X3", "X4"), ("X7", "X4"), ("X4", "X1")]
    st3 = edge_stats(arr3, cols3, edges3)
    evidence3 = {
        ("X3", "X2"): "X3 与 X5 边际独立；给定 X2 后强烈相关，支持 X3→X2←X5。",
        ("X5", "X2"): "与 X3→X2 构成碰撞点；X5 是另一个外生根。",
        ("X5", "X6"): "β 大且稳定；LiNGAM 与 BIC 一致。",
        ("X2", "X7"): "X2 与 X6 在给定 X5 后独立；给定 X7 后碰撞点依赖，支持 X2→X7←X6。",
        ("X6", "X7"): "与 X2→X7 构成碰撞点；控制 X2 后仍有直接效应。",
        ("X3", "X4"): "X3 与 X7 通过 X2/X5 可分离；给定 X4 出现碰撞点依赖。",
        ("X7", "X4"): "X7→X4 为强边；与 X3→X4 构成碰撞点。",
        ("X4", "X1"): "X4 与 X1 近似确定性关系；X1 是 X4 的子节点。",
    }
    rows3 = []
    for k, (a, b) in enumerate(edges3, 1):
        s = st3[(a, b)]
        rows3.append([k, a, b, "A → B", "有向直接效应", round(s["beta"], 3),
                      round(s["partial"], 3), p_text(s["p"]), "高", evidence3[(a, b)]])
    notes3 = [
        "样本：n=960，7 个变量。原表没有表头，因此按列顺序记为 X1–X7（对应 A–G 列）。",
        "结构：高置信 DAG，8 条有向边；外生根为 X3 与 X5（两者近似独立）。",
        "三个碰撞点：X3→X2←X5、X2→X7←X6、X3→X4←X7，是方向识别的主要依据。",
        "方法：条件独立检验、精确高斯 BIC 搜索、DirectLiNGAM 总顺序与非线性残差复核。",
        "LiNGAM 总顺序：X3 → X5 → X2 → X6 → X7 → X4 → X1，与 BIC 图一致。",
        "X4→X1 非常强（偏相关约 0.96）；X1 可视作 X4 的高信噪比测量/子节点。",
        "注意：该表存在明显重尾和非线性，线性 β 仅作效应近似；方向证据来自条件独立和碰撞结构。",
        "因果解释假设：无未观测混杂、无选择偏倚、因果充分性。",
    ]
    ws3 = wb.create_sheet("T3_因果关系")
    style_sheet(ws3, "T3 因果关系发现结果（7 变量，n=960）",
                "高置信 DAG：8 条有向边。X3、X5 为独立根，三个碰撞点 + 与 LiNGAM/BIC 一致的总顺序。",
                ["编号", "变量A", "变量B", "方向", "关系类型", "标准化β", "偏相关", "p 值", "置信度", "证据/说明"],
                rows3, notes3, conf_col=9)

    # ---------------- T4 ----------------
    cols4, arr4 = load_sheet("T4")
    t4 = t4_partials(arr4)
    ring_edges = [(0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 0),
                  (1, 3), (3, 5), (5, 7), (7, 9), (9, 11), (11, 1)]
    rows4 = []
    for k, (i, j) in enumerate(ring_edges, 1):
        r, p = t4[(i, j)]
        rows4.append([k, f"X{i + 1}", f"X{j + 1}", "—", "反馈环边（未定向）",
                      None, round(r, 3), p_text(p), "方向不可识别",
                      "同一六节点环的相邻边；控制其余变量后仍强负相关；两环间无直接条件依赖。"])
    notes4 = [
        "样本：n=480，12 个变量。原表没有表头，按列顺序记为 X1–X12（对应 A–L 列）。",
        "结构：两套互不相连的六节点闭环：奇数环 X1—X3—X5—X7—X9—X11—X1；偶数环 X2—X4—X6—X8—X10—X12—X2。",
        "条件独立检验（α=0.001）精确恢复这 12 条环边；没有证据支持两个环之间的直接边。",
        "所有环边均为负向条件依赖（偏相关约 -0.29 至 -0.44）；两环主成分结构几乎成对，支持两个同构子网络。",
        "方向不可识别：该表近似高斯，且六节点环（非弦图）不能用稀疏 DAG 表示；环的正向与反向结构给出相同的观测协方差。严格 BIC 的 DAG 搜索只能得到稠密、不稳定的近似图，反而支持“反馈环”而非 DAG。",
        "若必须写成有向形式，可表示为：奇数环 X1→X3→X5→X7→X9→X11→X1（或整体反向）；偶数环 X2→X4→X6→X8→X10→X12→X2（或整体反向）。这两种写法观测等价，表中任意选定的方向不能当作已被数据识别的因果方向。",
        "结论：T4 应报告为“两个独立的负号反馈环”，而不是 12 条确定方向的有向边。若需要定向，需补充时间顺序、干预实验或额外的非高斯/结构假设。",
    ]
    ws4 = wb.create_sheet("T4_因果关系")
    # For T4, blank standardized beta values; use partial correlation column.
    style_sheet(ws4, "T4 因果关系发现结果（12 变量，n=480）",
                "发现两套互不相连的六节点反馈环；环边稳健，但观测数据不能识别环的整体方向。",
                ["编号", "变量A", "变量B", "方向", "关系类型", "标准化β", "偏相关", "p 值", "置信度", "证据/说明"],
                rows4, notes4, conf_col=9)

    wb.save(OUTPUT)
    print("saved", OUTPUT)


if __name__ == "__main__":
    main()
