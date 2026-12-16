"""Cell-level audit of the workbook against the run CSVs, plus a rebuild comparison.

Usage: python check_workbook.py output FOMO_150_NEW_SYNTHETIC_SIMULATION.xlsx
Prints JSON results; exit code 1 on any failure.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook

import simulate_v2 as S

REQUIRED = ["Overview", "Profiles_150", "All_Records_150", "Condition_A_75", "Condition_B_75",
            "Questionnaire_Dictionary", "Assumptions_Provenance", "Statistical_Analysis",
            "Historical_51_Separate", "Data_Validation", "Scientific_Limitations"]


def table(ws, first_header):
    rows = list(ws.iter_rows(values_only=True))
    start = next(i for i, r in enumerate(rows) if r and r[0] == first_header)
    header = rows[start]
    body = []
    for r in rows[start + 1:]:
        if r[0] is None:
            break
        body.append(dict(zip(header, r)))
    return body


def all_values(path):
    wb = load_workbook(path)
    return {ws.title: [list(r) for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets}


def main(run_dir, xlsx):
    out = []
    ok = lambda name, cond, obs="": out.append(dict(check=name, status="PASS" if cond else "FAIL", observed=str(obs)))
    wb = load_workbook(xlsx)
    ok("all required sheets present", all(s in wb.sheetnames for s in REQUIRED), wb.sheetnames)
    ok("synthetic disclosure banner on every sheet",
       all(str(wb[s]["A1"].value).startswith("SYNTHETIC CLASSROOM SIMULATION") for s in wb.sheetnames))
    csv_rows = S.read_rows(Path(run_dir) / "synthetic_records_150.csv")
    for sheet, subset in (("All_Records_150", csv_rows),
                          ("Condition_A_75", [r for r in csv_rows if r["assigned_arm"] == "A"]),
                          ("Condition_B_75", [r for r in csv_rows if r["assigned_arm"] == "B"])):
        body = table(wb[sheet], "data_status")
        ok(f"{sheet}: row count", len(body) == len(subset), len(body))
        same = all(str(b[k]) == r[k] for b, r in zip(body, subset) for k in S.V2_FIELDS)
        ok(f"{sheet}: every cell equals the CSV", same and len(body) == len(subset))
        blanks = sum(b[k] in (None, "") for b in body for k in S.ITEMS)
        ok(f"{sheet}: zero blank outcome cells", blanks == 0, blanks)
        scores = all(abs(b[f"{c}_score"] - round(S.score(r, c), 4)) < 1e-9 for b, r in zip(body, subset)
                     for c in ("FOMO", "IBU", "CR"))
        ok(f"{sheet}: score columns equal complete-block means", scores)
    prof = table(wb["Profiles_150"], "profile_id")
    ok("Profiles_150: 150 distinct profiles", len({p["profile_id"] for p in prof}) == 150, len(prof))
    with tempfile.TemporaryDirectory() as tmp:
        rebuilt = Path(tmp) / "rebuild.xlsx"
        subprocess.run([sys.executable, "build_workbook.py", run_dir, str(rebuilt)], check=True, capture_output=True)
        ok("rebuild from same run gives identical cell values in every sheet", all_values(xlsx) == all_values(rebuilt))
    print(json.dumps(out, indent=2))
    return 0 if all(o["status"] == "PASS" for o in out) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
