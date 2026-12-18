# -*- coding: utf-8 -*-
"""Bootstrap BIC edge stability within each type."""
import math
from collections import Counter

import numpy as np
import pandas as pd
from openpyxl import load_workbook

import importlib.util
spec = importlib.util.spec_from_file_location("atc", r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\analyze_type_causal.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

INPUT = r"D:\陈薇老师课题组\CausalSchema Unit\outputs\20261218-01a2886d-type-causal\type_column_causal_blind.xlsx"


def main():
    wb = load_workbook(INPUT, data_only=True)
    rng = np.random.default_rng(42)
    for ws in wb.worksheets:
        rows = list(ws.values)
        if ws.title == "B1":
            data = rows[1:]
            type_pos = 0
            num_pos = list(range(1, 6))
            names = list(rows[0])[1:]
        else:
            data = rows
            type_pos = 5
            num_pos = [0, 1, 2, 3, 4, 6]
            names = [f"V{i+1}" for i in range(6)]
        X = np.array([[r[j] for j in num_pos] for r in data], float)
        types = [str(r[type_pos]) for r in data]
        print("\n=====", ws.title, "=====")
        for t in sorted(set(types)):
            A = X[np.array(types) == t]
            n = len(A)
            dirs = Counter()
            for _ in range(100):
                g = A[rng.integers(0, n, n)]
                edges, _ = mod.best_dag(g, math.log(n))
                for a, b in edges:
                    dirs[(names[a], names[b])] += 1
            print("\n", t, "n", n)
            for (a, b), c in dirs.most_common(6):
                print(f"  {a}->{b}: {c}%")


if __name__ == "__main__":
    main()
