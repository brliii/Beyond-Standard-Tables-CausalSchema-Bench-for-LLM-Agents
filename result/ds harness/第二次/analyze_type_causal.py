# -*- coding: utf-8 -*-
"""Analyze type-specific causal structure for the new type-column workbook."""
import math
from collections import Counter

import numpy as np
import pandas as pd
from openpyxl import load_workbook

INPUT = r"D:\陈薇老师课题组\CausalSchema Unit\outputs\20261218-01a2886d-type-causal\type_column_causal_blind.xlsx"


def dcor(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    X = np.abs(x[:, None] - x[None, :])
    Y = np.abs(y[:, None] - y[None, :])
    X -= X.mean(0)[None, :]
    X -= X.mean(1)[:, None]
    X += X.mean()
    Y -= Y.mean(0)[None, :]
    Y -= Y.mean(1)[:, None]
    Y += Y.mean()
    return float((X * Y).mean() / np.sqrt((X * X).mean() * (Y * Y).mean()))


def direct_lingam(A):
    R = np.asarray(A, float).copy()
    active = list(range(R.shape[1]))
    order = []
    while active:
        scores = []
        for j in active:
            dep = 0.0
            for i in active:
                if i == j:
                    continue
                b = np.cov(R[:, i], R[:, j], ddof=0)[0, 1] / np.var(R[:, j], ddof=0)
                r = R[:, i] - b * R[:, j]
                dep += dcor(R[:, j], r) ** 2
            scores.append(dep)
        j = active[int(np.argmin(scores))]
        order.append(j)
        for i in active:
            if i == j:
                continue
            b = np.cov(R[:, i], R[:, j], ddof=0)[0, 1] / np.var(R[:, j], ddof=0)
            R[:, i] = R[:, i] - b * R[:, j]
        active.remove(j)
    return order


def best_dag(X, penalty):
    n, k = X.shape
    X = (X - X.mean(0)) / X.std(0)
    C = np.corrcoef(X, rowvar=False)
    best = [None] * k
    bestpar = [None] * k
    for v in range(k):
        others = [i for i in range(k) if i != v]
        m = k - 1
        M = 1 << m
        raw = np.full(M, -np.inf)
        raw[0] = 0.0
        for mask in range(1, M):
            S = [others[j] for j in range(m) if mask >> j & 1]
            r = C[S, v]
            R = C[np.ix_(S, S)]
            R2 = float(r @ np.linalg.solve(R, r))
            R2 = min(max(R2, 0.0), 1 - 1e-12)
            raw[mask] = -0.5 * n * math.log(1 - R2) - 0.5 * len(S) * penalty
        bb = raw.copy()
        pp = list(range(M))
        for j in range(m):
            bit = 1 << j
            for mask in range(M):
                if mask & bit and bb[mask ^ bit] > bb[mask]:
                    bb[mask] = bb[mask ^ bit]
                    pp[mask] = pp[mask ^ bit]
        best[v] = bb
        bestpar[v] = pp
    S_count = 1 << k
    dp = np.full(S_count, -np.inf)
    dp[0] = 0.0
    choice = [None] * S_count
    prev = np.zeros(S_count, int)
    for mask in range(S_count):
        if not np.isfinite(dp[mask]):
            continue
        for v in range(k):
            if mask >> v & 1:
                continue
            others = [i for i in range(k) if i != v]
            pm = 0
            for j, u in enumerate(others):
                if mask >> u & 1:
                    pm |= 1 << j
            sc = best[v][pm]
            nm = mask | (1 << v)
            if dp[mask] + sc > dp[nm]:
                dp[nm] = dp[mask] + sc
                prev[nm] = mask
                choice[nm] = (v, bestpar[v][pm])
    mask = S_count - 1
    edges = []
    order = []
    while mask:
        pr = prev[mask]
        v, pm = choice[mask]
        order.append(v)
        others = [i for i in range(k) if i != v]
        for j, u in enumerate(others):
            if pm >> j & 1:
                edges.append((u, v))
        mask = pr
    return edges, order[::-1]


def pcorr_p(A, cols, i, j, S):
    n = len(A)
    if S:
        Z = np.c_[np.ones(n), A[:, S]]
    else:
        Z = np.ones((n, 1))
    rx = A[:, i] - Z @ np.linalg.lstsq(Z, A[:, i], rcond=None)[0]
    ry = A[:, j] - Z @ np.linalg.lstsq(Z, A[:, j], rcond=None)[0]
    r = float(np.corrcoef(rx, ry)[0, 1])
    z = math.atanh(r) * math.sqrt(n - len(S) - 3)
    p = 2 * math.erfc(abs(z) / math.sqrt(2))
    return r, p


def pc_skeleton(A, alpha=0.05, maxdepth=2):
    n, k = A.shape
    adj = [set(range(k)) - {i} for i in range(k)]
    sep = {}
    for d in range(maxdepth + 1):
        removals = []
        for i in range(k):
            for j in list(adj[i]):
                if j <= i:
                    continue
                cands = adj[i] - {j}
                if len(cands) < d:
                    continue
                import itertools
                for S in itertools.combinations(cands, d):
                    r, p = pcorr_p(A, list(range(k)), i, j, list(S))
                    if p > alpha:
                        removals.append((i, j, S))
                        sep[(i, j)] = S
                        sep[(j, i)] = S
                        break
        for i, j, S in removals:
            adj[i].discard(j)
            adj[j].discard(i)
        if not removals:
            break
    edges = []
    for i in range(k):
        for j in adj[i]:
            if i < j:
                edges.append((i, j))
    return edges, adj, sep


def main():
    wb = load_workbook(INPUT, data_only=True)
    for ws in wb.worksheets:
        rows = list(ws.values)
        print("\n" + "=" * 80)
        print(ws.title, "rows", len(rows), "cols", len(rows[0]))
        if ws.title == "B1":
            header = list(rows[0])
            data = rows[1:]
            type_pos = 0
            num_pos = list(range(1, 6))
            names = header[1:]
            type_name = header[0]
        else:
            data = rows
            type_pos = 5
            num_pos = [0, 1, 2, 3, 4, 6]
            names = [f"V{i+1}" for i in range(6)]
            type_name = "Type"
        X = np.array([[r[j] for j in num_pos] for r in data], float)
        types = [str(r[type_pos]) for r in data]
        groups = sorted(set(types))
        print("type name:", type_name, "num vars:", names, "types:", groups)

        # Type effects: one-way variance explained, permutation p
        rng = np.random.default_rng(1)
        for j, nm in enumerate(names):
            y = X[:, j]
            grand = y.mean()
            ss_between = sum(len(y[np.array(types) == t]) * (y[np.array(types) == t].mean() - grand) ** 2 for t in groups)
            ss_total = ((y - grand) ** 2).sum()
            eta2 = ss_between / ss_total
            # permutation p (999)
            count = 0
            for _ in range(999):
                perm = rng.permutation(types)
                ssb = sum(len(y[np.array(perm) == t]) * (y[np.array(perm) == t].mean() - grand) ** 2 for t in groups)
                if ssb / ss_total >= eta2:
                    count += 1
            print(f"type effect {nm}: eta2={eta2:.3f} perm_p={(count+1)/1000:.3f}")

        for t in groups:
            idx = np.array(types) == t
            A = X[idx]
            group = A
            group = (group - group.mean(0)) / group.std(0)
            n = len(group)
            print("\n---", ws.title, "type", t, "n=", n, "---")
            # univariate summary
            corr = np.corrcoef(group, rowvar=False)
            print("corr\n", pd.DataFrame(corr, index=names, columns=names).round(2).to_string())
            # exact BIC and AIC
            for label, pen in [("BIC", math.log(n)), ("AIC", 2.0)]:
                edges, order = best_dag(group, pen)
                print(label, "edges:", ", ".join(f"{names[a]}->{names[b]}" for a, b in sorted(edges)))
                print("  order:", " -> ".join(names[i] for i in order))
            edge_sk, _, _ = pc_skeleton(group, alpha=0.05, maxdepth=2)
            print("PC alpha=.05 skeleton:", ", ".join(f"{names[a]}-{names[b]}" for a, b in sorted(edge_sk)))
            order = direct_lingam(group)
            print("LiNGAM order:", " -> ".join(names[i] for i in order))


if __name__ == "__main__":
    main()
