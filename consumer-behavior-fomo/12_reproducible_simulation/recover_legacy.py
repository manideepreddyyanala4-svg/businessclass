"""Recreate the outcomes-only projection from the two byte-pinned synthetic workbooks."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from simulate import FIELDS, HISTORICAL, ITEMS, ROOT, SCHEMA, validate_rows, write_csv
from study import digest

NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
ARCHIVE = json.loads((ROOT / "legacy" / "sources.json").read_text(encoding="utf-8"))


def project(workbook, arm):
    expected = ARCHIVE["workbooks"][arm]
    if digest(workbook) != expected["sha256"]:
        raise ValueError(f"Workbook failed the pinned original SHA-256 check for arm {arm}")
    with ZipFile(workbook) as archive:
        strings = [
            "".join(node.text or "" for node in item.findall(".//s:t", NS))
            for item in ET.fromstring(archive.read("xl/sharedStrings.xml"))
        ] if "xl/sharedStrings.xml" in archive.namelist() else []
        xml = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))

    def cell_text(cell):
        value = cell.findtext("s:v", "", NS)
        if cell.get("t") == "s":
            return strings[int(value)]
        if cell.get("t") == "inlineStr":
            return "".join(node.text or "" for node in cell.findall(".//s:t", NS))
        return value

    def selected_cells(xml_row, columns):
        return {col: cell_text(cell) for cell in xml_row.findall("s:c", NS)
                if (col := cell.get("r").rstrip("0123456789")) in columns}

    columns = dict(zip("O P Q R S T U V W X Y Z AA AB".split(), ITEMS, strict=True))
    header, *body = xml.findall(".//s:row", NS)
    if selected_cells(header, columns) != {col: SCHEMA["items"][item]["label"]
                                            for col, item in columns.items()}:
        raise ValueError(f"Historical header mismatch for arm {arm}")
    if len(body) != expected["rows"]:
        raise ValueError(f"Historical row count mismatch for arm {arm}")
    result = []
    for index, xml_row in enumerate(body, start=1):
        values = selected_cells(xml_row, columns)
        meta = dict(zip(FIELDS[:4], (HISTORICAL, "historical_v2", f"HIST-V2-{arm}-{index:04}", arm)))
        result.append(dict(meta, **{item: values.get(col, "") for col, item in columns.items()}))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_file", type=Path)
    args = parser.parse_args()
    if args.output_file.exists():
        raise FileExistsError("Choose a new output file")
    rows = [row for arm, ref in ARCHIVE["workbooks"].items()
            for row in project(args.input_dir / ref["file"], arm)]
    validate_rows(rows)
    write_csv(args.output_file, rows)


if __name__ == "__main__":
    main()
