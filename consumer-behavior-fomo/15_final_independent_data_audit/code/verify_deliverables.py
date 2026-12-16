"""Re-open the two saved Excel datasets and verify every outcome cell, domain, count, formula result and
provenance label against the source files. Writes outputs/deliverable_verification.json."""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fomo_stats as fs  # noqa: E402
import historical_completion as hc  # noqa: E402
import xlsx_common as X  # noqa: E402

AUDIT = HERE.parent
PROJECT = AUDIT.parent
V2 = PROJECT / "14_classroom_simulation_v2"
XL = AUDIT / "excel"
ADMIN = ["TIMESTAMP", "CONSENT", "E1", "E2", "E3", "E4", "AGE", "GENDER", "RESIDENCE", "ORIGIN", "EDUCATION",
         "PURCHASE_FREQUENCY", "CODE", "GATE"]
MC1T = {"A": fs.CHOICES["MC1"][0], "B": fs.CHOICES["MC1"][1]}


def read_sheet(ws):
    rows = list(ws.iter_rows())
    h = next(i for i, r in enumerate(rows) if r[0].value == "data_status")
    hdr = [c.value for c in rows[h]]
    return hdr, [dict(zip(hdr, r)) for r in rows[h + 1:] if r[0].value is not None]


def norm(v):
    return "" if v is None else (str(int(v)) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v))


def check_records(cells_v, cells_f, source, admin_value, status_value, generated=None):
    """cells_v: data_only rows; cells_f: formula rows. Returns dict of counts and failures."""
    generated = generated or {}
    src = {r["synthetic_id"]: r for r in source}
    fails = []
    n_orig_equal = n_gen_ok = 0
    for rv, rf in zip(cells_v, cells_f):
        sid = rv["synthetic_id"].value
        s = src[sid]
        if norm(rv["assigned_arm"].value) != s["assigned_arm"]:
            fails.append((sid, "arm"))
        if rv["data_status"].value != status_value:
            fails.append((sid, "data_status"))
        for it in fs.ITEMS:
            v = norm(rv[it].value)
            dom = fs.RATING_DOMAIN if it in fs.RATINGS else fs.CHOICES[it]
            if v not in dom:
                fails.append((sid, it, "illegal or blank", v))
            if (sid, it) in generated:
                ok = v == generated[(sid, it)] and rv[it].fill.fgColor.rgb.endswith("FCE4D6") and rv[it].comment is not None \
                    and "GENERATED REPLACEMENT" in rv[it].comment.text
                n_gen_ok += ok
                if not ok:
                    fails.append((sid, it, "generated cell mismatch/unflagged"))
            else:
                if v == s[it]:
                    n_orig_equal += 1
                else:
                    fails.append((sid, it, "differs from source", v, s[it]))
        filled = {it: norm(rv[it].value) for it in fs.ITEMS}
        for c, blk in fs.BLOCKS.items():
            exp = sum(int(filled[i]) for i in blk) / len(blk)
            got = rv[f"{c}_score"].value
            if not isinstance(got, (int, float)) or abs(got - exp) > 1e-9:
                fails.append((sid, f"{c}_score", got, exp))
            if not str(rf[f"{c}_score"].value).startswith("=IF(COUNT("):
                fails.append((sid, f"{c}_score not a formula"))
        exp1 = 1 if filled["MC1"] == MC1T[s["assigned_arm"]] else 0
        exp2 = 1 if filled["MC2"] == "05:00" else 0
        if rv["MC1_matches_arm_target"].value != exp1 or rv["MC2_is_0500"].value != exp2:
            fails.append((sid, "MC flags"))
        if any(rv[a].value != admin_value for a in ADMIN):
            fails.append((sid, "page-1 label"))
    return dict(records=len(cells_v), arms=dict(Counter(norm(r["assigned_arm"].value) for r in cells_v)),
                unique_ids=len({r["synthetic_id"].value for r in cells_v}), original_cells_equal=n_orig_equal,
                generated_cells_ok=n_gen_ok, failures=fails[:20], n_failures=len(fails))


def main():
    out = {}
    # ---------------- 150 synthetic
    src150 = fs.read_rows(V2 / "output" / "synthetic_records_150.csv")
    path = XL / "FOMO_150_SYNTHETIC_AUDITED.xlsx"
    wv, wf = openpyxl.load_workbook(path, data_only=True), openpyxl.load_workbook(path)
    res = {"sheets": wv.sheetnames}
    for name, arm in (("All_Records_150", None), ("Condition_A_75", "A"), ("Condition_B_75", "B")):
        _, rv = read_sheet(wv[name])
        _, rf = read_sheet(wf[name])
        sub = [r for r in src150 if arm is None or r["assigned_arm"] == arm]
        res[name] = check_records(rv, rf, sub, X.NOT_APPLICABLE, "SYNTHETIC_CLASSROOM_SIMULATION_V2")
        res[name]["batch_scenario"] = sorted({(r["batch_id"].value, r["scenario"].value) for r in rv})
    out["FOMO_150_SYNTHETIC_AUDITED.xlsx"] = res
    # ---------------- 51 completed
    src51 = fs.read_rows(hc.SOURCE)
    ledger = list(csv.DictReader((AUDIT / "outputs" / "historical_completion" / "imputation_ledger.csv").open(encoding="utf-8")))
    gen = {(l["synthetic_id"], l["item"]): l["imputed_value"] for l in ledger if l["method"] == "donor_knn_same_arm" and l["m"] == "1"}
    path = XL / "FOMO_HISTORICAL_51_COMPLETED_SYNTHETIC.xlsx"
    wv, wf = openpyxl.load_workbook(path, data_only=True), openpyxl.load_workbook(path)
    res = {"sheets": wv.sheetnames}
    _, rv = read_sheet(wv["Completed_Copy_m1"])
    _, rf = read_sheet(wf["Completed_Copy_m1"])
    res["Completed_Copy_m1"] = check_records(rv, rf, src51, X.UNAVAILABLE, "SYNTHETIC_HISTORICAL_V2", gen)
    flags = list(wv["Value_Origin_Flags_m1"].iter_rows(values_only=True))
    h = next(i for i, r in enumerate(flags) if r[0] == "synthetic_id")
    fl = {(r[0], it): r[2 + j] for r in flags[h + 1:] if r[0] for j, it in enumerate(fs.ITEMS)}
    res["origin_flags_GENERATED"] = sum(v == "GENERATED" for v in fl.values())
    res["origin_flags_match_mask"] = all((v == "GENERATED") == (k in gen) for k, v in fl.items())
    led = list(wv["Imputation_Ledger"].iter_rows(values_only=True))
    hh = next(i for i, r in enumerate(led) if r[0] == "source_sha256")
    led_rows = [r for r in led[hh + 1:] if r[0]]
    res["ledger_rows"] = len(led_rows)
    res["ledger_m1_matches_copy"] = all(norm(r[19]) == gen[(r[1], r[3])] for r in led_rows if r[7] == 1)
    comp = json.loads((AUDIT / "outputs" / "historical_completion" / "completion_results.json").read_text(encoding="utf-8"))
    spread = list(wv["Completion_Spread"].iter_rows(values_only=True))
    agg = {r[0]: r for r in spread if r[0] in ("MIN", "MEDIAN", "MAX")}
    s = comp["donor_knn_same_arm"]["summary"]
    res["spread_formulas_match_python"] = all(
        abs(agg[lab][col] - s[key][py]) < 1e-12 for lab, py in (("MIN", "min"), ("MEDIAN", "median"), ("MAX", "max"))
        for col, key in ((2, "IBU B_minus_A"), (4, "FOMO B_minus_A"), (7, "CR B_minus_A")))
    out["FOMO_HISTORICAL_51_COMPLETED_SYNTHETIC.xlsx"] = res
    # ---------------- preservation
    repo = PROJECT.parent
    diff = subprocess.run(["git", "status", "--porcelain", "--", "consumer-behavior-fomo/14_classroom_simulation_v2",
                           "consumer-behavior-fomo/12_reproducible_simulation", "consumer-behavior-fomo/13_independent_scientific_review"],
                          cwd=repo, capture_output=True, text=True).stdout.strip()
    out["preservation"] = dict(
        legacy_csv_sha256_ok=hashlib.sha256(hc.SOURCE.read_bytes()).hexdigest() == hc.EXPECTED_SHA,
        folders_12_13_14_unmodified=diff == "", git_status=diff)
    out["file_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(XL.glob("*.xlsx"))}
    (AUDIT / "outputs" / "deliverable_verification.json").write_text(json.dumps(out, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
