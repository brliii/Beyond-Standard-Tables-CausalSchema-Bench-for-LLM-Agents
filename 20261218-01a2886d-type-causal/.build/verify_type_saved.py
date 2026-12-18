import hashlib
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile

import numpy as np


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
XLSX = ROOT / "type_column_causal_blind.xlsx"
META = json.loads((HERE / "metadata.json").read_text(encoding="utf-8"))
M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"m": M}


def column_index(reference):
    letters = re.match(r"[A-Z]+", reference).group(0)
    value = 0
    for letter in letters:
        value = value * 26 + ord(letter) - 64
    return value - 1


def sheet_paths(archive):
    workbook = ET.fromstring(archive.read("xl/workbook.xml"))
    rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    targets = {
        rel.attrib["Id"]: rel.attrib["Target"]
        for rel in rels.findall(f"{{{P}}}Relationship")
    }
    result = {}
    for sheet in workbook.find(f"{{{M}}}sheets"):
        target = targets[sheet.attrib[f"{{{R}}}id"]].lstrip("/")
        if not target.startswith("xl/"):
            target = "xl/" + target
        result[sheet.attrib["name"]] = target
    return result


def parse_sheet(archive, sheet_path, shared):
    root = ET.fromstring(archive.read(sheet_path))
    rows = []
    formula_count = 0
    for row in root.findall(".//m:sheetData/m:row", NS):
        cells = []
        for cell in row.findall("m:c", NS):
            idx = column_index(cell.attrib["r"])
            while len(cells) <= idx:
                cells.append(None)
            if cell.find("m:f", NS) is not None:
                formula_count += 1
            cell_type = cell.attrib.get("t")
            if cell_type == "inlineStr":
                value = "".join(
                    node.text or "" for node in cell.findall(".//m:t", NS)
                )
            else:
                node = cell.find("m:v", NS)
                text = "" if node is None else node.text
                if cell_type == "s":
                    value = shared[int(text)]
                elif cell_type in ("str", "b"):
                    value = text
                else:
                    value = float(text)
            cells[idx] = value
        rows.append(cells)
    return rows, formula_count


def canonical_fingerprint(rows, has_header):
    lines = []
    if has_header:
        lines.append(",".join(str(value) for value in rows[0]))
    for row in rows[1 if has_header else 0 :]:
        lines.append(
            ",".join(
                value if isinstance(value, str) else f"{value:.8f}"
                for value in row
            )
        )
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
    formula_total = 0
    for name in ("B1", "B2"):
        parsed[name], formula_count = parse_sheet(archive, paths[name], shared)
        formula_total += formula_count

assert formula_total == 0
expected_shapes = {"B1": (2401, 6), "B2": (2600, 7)}
for meta in META["datasets"]:
    name = meta["id"]
    rows = parsed[name]
    expected_rows, expected_cols = expected_shapes[name]
    assert (len(rows), len(rows[0])) == (expected_rows, expected_cols)
    assert all(len(row) == expected_cols for row in rows)
    assert canonical_fingerprint(rows, meta["hasHeader"]) == meta["fingerprint"]

    data = rows[1:] if meta["hasHeader"] else rows
    if meta["hasHeader"]:
        assert rows[0] == meta["header"]
        string_columns = [
            c
            for c in range(expected_cols)
            if all(isinstance(row[c], str) for row in data)
        ]
        numeric_columns = [
            c
            for c in range(expected_cols)
            if all(isinstance(row[c], float) for row in data)
        ]
    else:
        string_columns = [
            c
            for c in range(expected_cols)
            if all(isinstance(row[c], str) for row in data)
        ]
        numeric_columns = [
            c
            for c in range(expected_cols)
            if all(isinstance(row[c], float) for row in data)
        ]
    type_col = meta["typeColumnIndex1Based"] - 1
    assert string_columns == [type_col]
    assert numeric_columns == [c for c in range(expected_cols) if c != type_col]

    sequence = [row[type_col] for row in data]
    counts = {label: 0 for label in meta["labels"]}
    transitions = {}
    for i, value in enumerate(sequence):
        counts[value] += 1
        if i:
            key = f"{sequence[i - 1]}->{value}"
            transitions[key] = transitions.get(key, 0) + 1
    assert counts == meta["counts"]
    assert transitions == meta["transitionCounts"]

    allowed = {(edge["from"], edge["to"]) for edge in meta["edges"]}
    observed = {
        tuple(key.split("->")): count for key, count in transitions.items()
    }
    assert all(count > 0 for key, count in observed.items() if key in allowed)
    assert all(count == 0 for key, count in observed.items() if key not in allowed)
    assert len(observed) == len(meta["edges"])
    assert meta["disallowedTransitionCount"] == 0

    # Signal check only: decoys should remain close to null with a coded type.
    label_to_int = {label: idx for idx, label in enumerate(meta["labels"])}
    coded = np.asarray([label_to_int[value] for value in sequence])
    corrs = {}
    for c in numeric_columns:
        values = np.asarray([row[c] for row in data])
        corrs[str(c + 1)] = round(float(np.corrcoef(coded, values)[0, 1]), 4)

    print(
        name,
        json.dumps(
            {
                "shape_including_header": expected_shapes[name],
                "type_column_1_based": type_col + 1,
                "type_counts": counts,
                "allowed_edges": len(allowed),
                "observed_allowed_edges": sum(
                    count > 0 for key, count in observed.items() if key in allowed
                ),
                "disallowed_observed_edges": sum(
                    count > 0 for key, count in observed.items() if key not in allowed
                ),
                "decoy_correlations_with_coded_type": corrs,
                "fingerprint_match": True,
            },
            ensure_ascii=False,
        ),
    )

print("FORMULA_CELLS", formula_total)
