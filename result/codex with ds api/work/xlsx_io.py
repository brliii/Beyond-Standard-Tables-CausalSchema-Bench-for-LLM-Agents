from __future__ import annotations

import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"m": MAIN}


def _col_number(ref: str) -> int:
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - ord("A") + 1
    return n


def _shared_strings(archive: zipfile.ZipFile) -> list[str]:
    try:
        root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    except KeyError:
        return []
    return ["".join(t.text or "" for t in si.findall(".//m:t", NS)) for si in root.findall("m:si", NS)]


def load_workbook(path: str | Path) -> dict[str, list[list[object]]]:
    """Read only the specified workbook, using its OOXML members."""
    path = Path(path)
    with zipfile.ZipFile(path) as zf:
        shared = _shared_strings(zf)
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        targets = {x.attrib["Id"]: x.attrib["Target"] for x in rels}
        result = {}
        for sheet in wb.find("m:sheets", NS):
            name = sheet.attrib["name"]
            target = targets[sheet.attrib[f"{{{REL}}}id"]].lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            rows: list[list[object]] = []
            with zf.open(target) as stream:
                # iterparse avoids retaining XML nodes for the whole sheet.
                for _, elem in ET.iterparse(stream, events=("end",)):
                    if elem.tag != f"{{{MAIN}}}row":
                        continue
                    row: list[object] = []
                    for cell in elem.findall("m:c", NS):
                        col = _col_number(cell.attrib["r"])
                        while len(row) < col:
                            row.append(None)
                        typ = cell.attrib.get("t")
                        if typ == "inlineStr":
                            value = "".join(t.text or "" for t in cell.findall(".//m:t", NS))
                        else:
                            v = cell.find("m:v", NS)
                            if v is None or v.text is None:
                                value = None
                            elif typ == "s":
                                value = shared[int(v.text)]
                            elif typ == "b":
                                value = v.text == "1"
                            elif typ in {"str", "e"}:
                                value = v.text
                            else:
                                raw = v.text
                                num = float(raw)
                                value = int(num) if num.is_integer() else num
                        row[col - 1] = value
                    rows.append(row)
                    elem.clear()
            result[name] = rows
        return result
