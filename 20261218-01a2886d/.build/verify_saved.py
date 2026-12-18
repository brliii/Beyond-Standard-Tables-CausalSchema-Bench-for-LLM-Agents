import hashlib
import itertools
import json
import math
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.decomposition import FastICA
from sklearn.metrics import r2_score
from scipy.optimize import linear_sum_assignment


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
XLSX = ROOT / "causal_discovery_blind.xlsx"
META = json.loads((HERE / "metadata.json").read_text(encoding="utf-8"))
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_DOC = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"m": MAIN}


def column_index(reference):
    letters = re.match(r"[A-Z]+", reference).group(0)
    out = 0
    for letter in letters:
        out = out * 26 + ord(letter) - 64
    return out - 1


def sheet_paths(archive):
    workbook = ET.fromstring(archive.read("xl/workbook.xml"))
    rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    targets = {
        rel.attrib["Id"]: rel.attrib["Target"]
        for rel in rels.findall(f"{{{PKG_REL}}}Relationship")
    }
    result = {}
    for sheet in workbook.find(f"{{{MAIN}}}sheets"):
        target = targets[sheet.attrib[f"{{{REL_DOC}}}id"]]
        target = target.lstrip("/")
        if not target.startswith("xl/"):
            target = "xl/" + target
        result[sheet.attrib["name"]] = target
    return result


def parse_sheet(archive, path, shared):
    root = ET.fromstring(archive.read(path))
    rows = []
    formulas = 0
    for row in root.findall(".//m:sheetData/m:row", NS):
        cells = []
        for cell in row.findall("m:c", NS):
            idx = column_index(cell.attrib["r"])
            while len(cells) <= idx:
                cells.append(None)
            cell_type = cell.attrib.get("t")
            if cell.find("m:f", NS) is not None:
                formulas += 1
            if cell_type == "inlineStr":
                cells[idx] = "".join(
                    node.text or "" for node in cell.findall(".//m:t", NS)
                )
            else:
                node = cell.find("m:v", NS)
                text = "" if node is None else node.text
                if cell_type == "s":
                    cells[idx] = shared[int(text)]
                elif cell_type in ("str", "b"):
                    cells[idx] = text
                else:
                    cells[idx] = float(text)
        rows.append(cells)
    return rows, formulas


def canonical_fingerprint(rows, has_header):
    lines = []
    if has_header:
        lines.append(",".join(str(value) for value in rows[0]))
    for row in rows[1 if has_header else 0 :]:
        lines.append(",".join(f"{float(value):.8f}" for value in row))
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


with zipfile.ZipFile(XLSX) as archive:
    shared = []
    if "xl/sharedStrings.xml" in archive.namelist():
        shared_root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        shared = [
            "".join(node.text or "" for node in item.findall(".//m:t", NS))
            for item in shared_root.findall("m:si", NS)
        ]
    paths = sheet_paths(archive)
    parsed = {}
    formula_count = 0
    for name in ("T1", "T2", "T3", "T4"):
        rows, count = parse_sheet(archive, paths[name], shared)
        parsed[name] = rows
        formula_count += count

expected_shapes = {"T1": (721, 6), "T2": (421, 6), "T3": (960, 7), "T4": (480, 12)}
for name, shape in expected_shapes.items():
    actual = (len(parsed[name]), len(parsed[name][0]))
    assert actual == shape, (name, actual, shape)
    assert all(len(row) == shape[1] for row in parsed[name]), name

assert formula_count == 0
assert all(isinstance(v, str) for v in parsed["T1"][0])
assert all(isinstance(v, str) for v in parsed["T2"][0])
assert all(isinstance(v, float) for row in parsed["T1"][1:] for v in row)
assert all(isinstance(v, float) for row in parsed["T2"][1:] for v in row)
assert all(isinstance(v, float) for row in parsed["T3"] for v in row)
assert all(isinstance(v, float) for row in parsed["T4"] for v in row)

fingerprints = {}
for item in META["datasets"]:
    name = item["id"]
    fp = canonical_fingerprint(parsed[name], item["hasHeader"])
    fingerprints[name] = fp
    assert fp == item["fingerprint"], (name, fp, item["fingerprint"])

print("READBACK_OK", json.dumps({k: list(expected_shapes[k]) for k in expected_shapes}))
print("FORMULA_CELLS", formula_count)
print("FINGERPRINTS_MATCH", fingerprints)


def numeric(name, has_header=True):
    rows = parsed[name][1 if has_header else 0 :]
    return np.asarray(rows, dtype=float)


# T1: nonlinear child models are genuinely predictable from their structural parents.
t1 = numeric("T1")
t1_header = parsed["T1"][0]
t1_col = {name: idx for idx, name in enumerate(t1_header)}
t1_name_for = META["datasets"][0]["nameFor"]
t1_parents = {
    "C": ["A", "B"],
    "D": ["A"],
    "E": ["C", "D"],
    "F": ["E", "B"],
}
t1_scores = {}
for child, parents in t1_parents.items():
    x = np.column_stack(
        [t1[:, t1_col[t1_name_for[item]]] for item in parents]
    )
    y = t1[:, t1_col[t1_name_for[child]]]
    split = 560
    model = RandomForestRegressor(
        n_estimators=180,
        min_samples_leaf=4,
        random_state=20261218,
        n_jobs=-1,
    )
    model.fit(x[:split], y[:split])
    t1_scores[child] = float(r2_score(y[split:], model.predict(x[split:])))
print("T1_HELD_OUT_PARENT_R2", json.dumps(t1_scores, sort_keys=True))


# T3: the hypothesized linear parent sets have high held-out explanatory power.
t3 = numeric("T3", has_header=False)
t3_parents = {
    "X3": ["X1", "X2"],
    "X4": ["X1"],
    "X5": ["X3", "X4"],
    "X6": ["X2", "X5"],
    "X7": ["X6"],
}
t3_pos = META["datasets"][2]["positionOf"]
t3_scores = {}
for child, parents in t3_parents.items():
    x = np.column_stack([t3[:, t3_pos[item] - 1] for item in parents])
    y = t3[:, t3_pos[child] - 1]
    split = 760
    x_train = np.column_stack([np.ones(split), x[:split]])
    x_test = np.column_stack([np.ones(len(x) - split), x[split:]])
    coef = np.linalg.lstsq(x_train, y[:split], rcond=None)[0]
    t3_scores[child] = float(r2_score(y[split:], x_test @ coef))
print("T3_HELD_OUT_PARENT_R2", json.dumps(t3_scores, sort_keys=True))

# An independent ICA-based LiNGAM order check. FastICA recovers independent
# non-Gaussian error components; the best simultaneous row/component ordering
# should make the mixing matrix as lower-triangular as possible.
t3_z = (t3 - t3.mean(axis=0)) / t3.std(axis=0, ddof=0)
ica = FastICA(
    n_components=7,
    whiten="unit-variance",
    random_state=20261218,
    max_iter=10000,
    tol=1e-10,
)
t3_sources = ica.fit_transform(t3_z)
t3_mixing = ica.mixing_
assert np.allclose(t3_z, t3_sources @ t3_mixing.T, atol=1e-5)
denominator = np.abs(t3_mixing).sum()
best = (float("inf"), None)
for order in itertools.permutations(range(7)):
    permuted = t3_mixing[list(order), :]
    costs = np.zeros((7, 7))
    for row_position in range(7):
        costs[row_position, :] = np.abs(permuted[:row_position, :]).sum(axis=0)
    _, component_assignment = linear_sum_assignment(costs)
    score = sum(costs[r, c] for r, c in enumerate(component_assignment))
    if score < best[0]:
        best = (score, order)
t3_ica_order = [position + 1 for position in best[1]]
t3_edges_positions = [
    (t3_pos[source], t3_pos[target])
    for source, target in META["datasets"][2]["edges"]
]
rank = {position: idx for idx, position in enumerate(t3_ica_order)}
violations = [
    [source, target]
    for source, target in t3_edges_positions
    if rank[source] >= rank[target]
]
print(
    "T3_ICA_LINGAM_ORDER_CHECK",
    json.dumps(
        {
            "recovered_order_left_to_right": t3_ica_order,
            "upper_triangular_mass_fraction": round(best[0] / denominator, 4),
            "recovered_order_edge_violations": violations,
        }
    ),
)


# T2: each named lane should have a strong own-lag signal and no comparable
# cross-lane lag signal.
t2 = numeric("T2")
t2_own = []
for c in range(t2.shape[1]):
    t2_own.append(float(np.corrcoef(t2[:-1, c], t2[1:, c])[0, 1]))
t2_cross = []
for c in range(t2.shape[1]):
    for d in range(t2.shape[1]):
        if c != d:
            t2_cross.append(float(np.corrcoef(t2[:-1, c], t2[1:, d])[0, 1]))
t2_cross_abs = np.abs(np.array(t2_cross))
print(
    "T2_LANE_SIGNAL",
    json.dumps(
        {
            "own_lag_corr": [round(v, 4) for v in t2_own],
            "max_abs_cross_lane_lag_corr": round(float(t2_cross_abs.max()), 4),
        }
    ),
)


# T4: a cell is predicted from the previous row's left/center/right ring
# neighbors. This is a signal check, not the proof of direction.
t4 = numeric("T4", has_header=False)
t4_x = []
t4_y = []
for t in range(1, t4.shape[0]):
    for c in range(t4.shape[1]):
        left = t4[t - 1, (c - 1) % t4.shape[1]]
        middle = t4[t - 1, c]
        right = t4[t - 1, (c + 1) % t4.shape[1]]
        t4_x.append([left, middle, right])
        t4_y.append(t4[t, c])
t4_x = np.asarray(t4_x)
t4_y = np.asarray(t4_y)
split = 390 * t4.shape[1]
t4_model = ExtraTreesRegressor(
    n_estimators=240,
    min_samples_leaf=3,
    random_state=20261218,
    n_jobs=-1,
)
t4_model.fit(t4_x[:split], t4_y[:split])
t4_r2 = float(r2_score(t4_y[split:], t4_model.predict(t4_x[split:])))
print("T4_HELD_OUT_PREVIOUS_ROW_R2", round(t4_r2, 4))
