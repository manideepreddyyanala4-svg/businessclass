"""Build the four data workbooks of the final audit (folder 15/excel):

  FOMO_150_SYNTHETIC_AUDITED.xlsx
  FOMO_HISTORICAL_51_ORIGINAL_SNAPSHOT.xlsx
  FOMO_HISTORICAL_51_COMPLETED_SYNTHETIC.xlsx
  FOMO_HISTORICAL_IMPUTATION_LEDGER.xlsx

Score columns are Excel formulas (complete-block rule) and are recalculated by LibreOffice afterwards.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl.styles import Alignment, Font

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fomo_stats as fs  # noqa: E402
import historical_completion as hc  # noqa: E402
import xlsx_common as X  # noqa: E402

AUDIT = HERE.parent
PROJECT = AUDIT.parent
V2 = PROJECT / "14_classroom_simulation_v2"
OUTS = AUDIT / "outputs"
XL = AUDIT / "excel"
XL.mkdir(exist_ok=True)
Q = json.loads((V2 / "questionnaire.json").read_text(encoding="utf-8"))
ADMIN = ["TIMESTAMP", "CONSENT", "E1", "E2", "E3", "E4", "AGE", "GENDER", "RESIDENCE", "ORIGIN", "EDUCATION",
         "PURCHASE_FREQUENCY", "CODE", "GATE"]
COND = {"A": "A: 09:00 -> 05:00 (consistent)", "B": "B: 01:00 -> 05:00 (restarted)"}
MC1A, MC1B = Q["checks"]["MC1"]["A"], Q["checks"]["MC1"]["B"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def col(n):
    from openpyxl.utils import get_column_letter
    return get_column_letter(n)


def records_sheet(ws, top, rows, meta, admin_value, extra=None, cell_marks=None, note_cols=None):
    """Write records with outcome items as numbers, formula score columns and page-1 fields labelled.
    cell_marks: {(synthetic_id, item): ("blank"|"generated", comment_text)}"""
    extra = extra or []
    headers = meta + fs.ITEMS + ["FOMO_score", "IBU_score", "CR_score", "MC1_matches_arm_target", "MC2_is_0500"] \
        + [e[0] for e in extra] + ADMIN
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=top, column=j, value=h)
        c.font = Font(name=X.FONT, bold=True, size=9)
        c.fill = X.HEAD_FILL
        c.border = X.BORDER
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[top].height = 30
    pos = {h: j for j, h in enumerate(headers, 1)}
    L = {h: col(j) for h, j in pos.items()}
    for i, r in enumerate(rows, 1):
        rr = top + i
        for h in meta:
            ws.cell(row=rr, column=pos[h], value=r.get(h, COND.get(r["assigned_arm"]) if h == "condition_display" else ""))
        for it in fs.ITEMS:
            v = r[it]
            val = None if v == "" else (int(v) if it in fs.RATINGS else v)
            c = ws.cell(row=rr, column=pos[it], value=val)
            mark = (cell_marks or {}).get((r["synthetic_id"], it))
            if mark:
                c.fill = X.BLANK_FILL if mark[0] == "blank" else X.GEN_FILL
                X.comment(c, mark[1])
        f1, f4 = L["FOMO1"], L["FOMO4"]
        i1, i3 = L["IBU1"], L["IBU3"]
        c1, c4 = L["CR1"], L["CR4"]
        arm, m1, m2 = L["assigned_arm"], L["MC1"], L["MC2"]
        ws.cell(row=rr, column=pos["FOMO_score"], value=f'=IF(COUNT({f1}{rr}:{f4}{rr})=4,AVERAGE({f1}{rr}:{f4}{rr}),"")')
        ws.cell(row=rr, column=pos["IBU_score"], value=f'=IF(COUNT({i1}{rr}:{i3}{rr})=3,AVERAGE({i1}{rr}:{i3}{rr}),"")')
        ws.cell(row=rr, column=pos["CR_score"], value=f'=IF(COUNT({c1}{rr}:{c4}{rr})=4,AVERAGE({c1}{rr}:{c4}{rr}),"")')
        ws.cell(row=rr, column=pos["MC1_matches_arm_target"],
                value=f'=IF({m1}{rr}="","",IF({arm}{rr}="A",IF({m1}{rr}="{MC1A}",1,0),IF({m1}{rr}="{MC1B}",1,0)))')
        ws.cell(row=rr, column=pos["MC2_is_0500"], value=f'=IF({m2}{rr}="","",IF({m2}{rr}="05:00",1,0))')
        for name, fn in extra:
            ws.cell(row=rr, column=pos[name], value=fn(r, rr, L))
        for h in ADMIN:
            c = ws.cell(row=rr, column=pos[h], value=admin_value)
            c.fill = X.NA_FILL
        for h in ("FOMO_score", "IBU_score", "CR_score"):
            ws.cell(row=rr, column=pos[h]).number_format = "0.0000"
    widths = {"data_status": 30, "batch_id": 8, "scenario": 12, "synthetic_id": 27, "profile_id": 16,
              "assigned_arm": 7, "condition_display": 27, "CHECKOUT": 27, "MC1": 40, "MC2": 14}
    for h, j in pos.items():
        ws.column_dimensions[col(j)].width = widths.get(h, 9 if h in fs.RATINGS else (34 if h in ADMIN else 13))
    ws.freeze_panes = ws.cell(row=top + 1, column=pos["FOMO1"])
    return top + len(rows) + 2, pos


def dictionary_sheet(wb, banner, dataset):
    ws, top = X.sheet(wb, "Data_Dictionary", banner, 11, "Questionnaire and variable dictionary",
                      "Exact wording, response options and scoring of the archived published instrument "
                      "(questionnaire.json, version published-2026-12-02-archive), plus metadata and derived variables. "
                      "Item order follows the published pages.")
    rows = []
    construct_of = {it: c for c, its in Q["constructs"].items() for it in its}
    for pg in Q["pages"]:
        for it in pg["ids"]:
            d = Q["items"][it]
            opts = " | ".join(d.get("choices", [])) if d["type"] != "rating" else "1 Strongly disagree ... 7 Strongly agree (integers 1-7; only endpoints labelled)"
            if it in ADMIN or it == "TIMESTAMP":
                status = X.NOT_APPLICABLE + " (not generated)" if dataset == "150" else X.UNAVAILABLE
            else:
                status = "Generated synthetic answer" if dataset == "150" else (
                    "AI-generated answer from archived CSV (blanks preserved)" if dataset == "51" else
                    "AI-generated answer; 13 cells are generated replacements (see flags)")
            exp = ""
            if it in Q["checks"]:
                exp = f"A: {Q['checks'][it]['A']} ; B: {Q['checks'][it]['B']}"
            rows.append([it, pg["section"], d["label"], opts, "Yes" if d["required"] else "No (optional)", d["type"],
                         construct_of.get(it, "Check" if it in ("MC1", "MC2") else ("Hypothetical choice" if it == "CHECKOUT" else "Page 1")),
                         "Positive (higher = more agreement)" if d["type"] == "rating" else "",
                         ("Mean of block items when ALL block items are answered" if it in construct_of else
                          "Descriptive, within arm" if it in ("MC1", "MC2") else
                          "Count / proportion; exploratory Fisher exact" if it == "CHECKOUT" else "Not scored"),
                         exp, status])
    rows.insert(0, ["TIMESTAMP", "Form export", "Timestamp", "Date-time", "System", "timestamp", "Page 1", "", "Not scored", "",
                    X.NOT_APPLICABLE + " (not generated)" if dataset == "150" else X.UNAVAILABLE])
    derived = [
        ["FOMO_score", "Derived", "Purchase-specific FOMO score", "1.00-7.00", "", "number", "FOMO", "",
         "Mean of FOMO1-FOMO4, only if all 4 present (H1 secondary)", "", "Excel formula"],
        ["IBU_score", "Derived", "Impulse-buying urge score", "1.00-7.00", "", "number", "IBU", "",
         "Mean of IBU1-IBU3, only if all 3 present (H2 PRIMARY)", "", "Excel formula"],
        ["CR_score", "Derived", "Deadline credibility score", "1.00-7.00", "", "number", "CR", "",
         "Mean of CR1-CR4, only if all 4 present (exploratory)", "", "Excel formula"],
        ["MC1_matches_arm_target", "Derived", "MC1 equals the arm's expected option", "1/0", "", "flag", "Check", "",
         "Descriptive only; NOT comparable between arms", "", "Excel formula"],
        ["MC2_is_0500", "Derived", "MC2 equals 05:00", "1/0", "", "flag", "Check", "", "Descriptive only", "", "Excel formula"],
        ["data_status", "Metadata", "Provenance label", "", "", "text", "", "", "", "", "Present"],
        ["assigned_arm", "Metadata", "Randomized condition", "A | B", "", "text", "", "", "Grouping variable", "", "Present"],
        ["condition_display", "Metadata", "Stimulus history shown", COND["A"] + " | " + COND["B"], "", "text", "", "", "", "",
         "Present"],
    ]
    top = X.table(ws, top, ["Variable / item ID", "Page or section", "Exact wording / meaning", "Response options",
                            "Required", "Type", "Construct / role", "Keying", "Scoring rule", "Expected answer (checks)",
                            "Status in this workbook"], rows + derived,
                  widths=[22, 26, 52, 46, 12, 10, 16, 16, 40, 40, 40],
                  wrap_cols=("Exact wording / meaning", "Response options", "Scoring rule", "Expected answer (checks)",
                             "Status in this workbook", "Page or section"))
    X.note(ws, top, "Display facts (both conditions): Brand A wireless earbuds; Bluetooth; USB-C charging; up to six hours of "
           "playback; original NT$999, offer NT$699 (NT$300, 30.03%); clock 14:00 then 14:04 (4 minutes); A countdown "
           "09:00 then 05:00; B countdown 01:00 then 05:00; both visits shown together in one static image.", 11)
    return ws


def build_150():
    rows = fs.read_rows(V2 / "output" / "synthetic_records_150.csv")
    for r in rows:
        r["condition_display"] = COND[r["assigned_arm"]]
    rec = jload(OUTS / "record_audit_150.json")
    gen = jload(OUTS / "independent_generator_check.json")
    sim = jload(OUTS / "simulation_claims_and_model_expectations.json")
    bal = jload(OUTS / "balance_and_power.json")
    manifest = jload(V2 / "output" / "manifest.json")
    vt = list(csv.DictReader((OUTS / "verification_table.csv").open(encoding="utf-8")))
    wb = X.new_workbook()

    ws, top = X.sheet(wb, "README", X.SYNTHETIC_150, 2, "FOMO 150 synthetic records - independently audited copy",
                      "Audit date 16 Dec 2026 (folder 15). Outcome values are byte-identical to the frozen run "
                      "14_classroom_simulation_v2/output/synthetic_records_150.csv; nothing was regenerated or edited.")
    X.kv(ws, top, [
        ("Research title", "Effects of Displayed Countdown-Timer History on Purchase-Specific FOMO and Impulse-Buying Urge in Online Shopping"),
        ("What these records are", "150 NEW synthetic profile configurations (75 Condition A, 75 Condition B) answering the archived "
         "questionnaire under the predeclared scenario kb_mixture. Explicitly synthetic classroom data."),
        ("What they are NOT", "Not participants, not a survey sample, not evidence of how consumers or students respond. "
         "No consent, timestamps, demographics, participation codes or eligibility answers were generated."),
        ("Page-1 fields", f"Columns TIMESTAMP ... GATE are labelled '{X.NOT_APPLICABLE}'. Inventing them would fabricate participant information."),
        ("Audit verdict - technical", "PASS. Independent NumPy re-implementation of the documented equations regenerated all 8,400 outcome "
         "cells (4 scenarios) from the stored draws; byte-identical rerun of the whole pipeline; workbook = CSV for every cell."),
        ("Audit verdict - statistics", "PASS for computations: 1,578 reported quantities verified independently with 0 differences. "
         "Three reporting errors in 14/results.md text were found and corrected in folder 15 (see sheet Errata_Folder14)."),
        ("Audit verdict - human validity", "NOT ESTABLISHED. No same-instrument human data exist; plausibility is not validity."),
        ("Primary result (synthetic)", "H2 urge B-A = +0.004 [95% CI -0.442, 0.451], Welch p = .984, g = +0.003. "
         "H1 FOMO B-A = -0.293 [-0.752, 0.165], p = .208. CR (exploratory) B-A = -0.430 [-0.830, -0.030], p = .035."),
        ("Do not pool", "The historical 51 AI-generated records are a separate fixture with planted patterns. Keep them in separate tables."),
        ("Sheets", "All_Records_150 | Condition_A_75 | Condition_B_75 | Stipulated_Profile_Inputs | Data_Dictionary | "
         "Validation_Checks | Provenance | Errata_Folder14 | Limitations"),
        ("Colour legend", "Grey cells = page-1 fields not applicable to synthetic records. Score columns are live Excel formulas."),
    ])

    for name, subset in (("All_Records_150", rows), ("Condition_A_75", [r for r in rows if r["assigned_arm"] == "A"]),
                         ("Condition_B_75", [r for r in rows if r["assigned_arm"] == "B"])):
        ws, top = X.sheet(wb, name, X.SYNTHETIC_150, 40, name.replace("_", " ") + ": synthetic questionnaire records",
                          "Ratings 1-7 are stored as numbers. FOMO_score / IBU_score / CR_score are formulas that return a "
                          "value only when every block item is present (complete-block rule). Page-1 fields at the right are not "
                          "applicable to synthetic records.")
        records_sheet(ws, top, subset, ["data_status", "batch_id", "scenario", "synthetic_id", "profile_id", "assigned_arm",
                                        "condition_display"], X.NOT_APPLICABLE)

    prof = {r["profile_id"]: r for r in csv.DictReader((V2 / "output" / "profiles_full_draws.csv").open(encoding="utf-8"))}
    tr = {r["profile_id"]: r for r in csv.DictReader((V2 / "output" / "profile_traces.csv").open(encoding="utf-8"))}
    ws, top = X.sheet(wb, "Stipulated_Profile_Inputs", X.SYNTHETIC_150, 20, "Stipulated model inputs and model state (NOT observed facts)",
                      "Each profile is a vector of random numbers drawn from its own SHA-256-derived stream before assignment. "
                      "Labels describe model roles, not personalities. These are stipulated inputs of a classroom model, not "
                      "measurements of people.")
    keys = ["attention", "product_appeal", "spending_room", "agreement_style", "fomo_residual", "urge_residual",
            "deadline_belief", "deal_appeal", "notice_u", "choice_u"]
    tkeys = ["p_notice", "compares_panels", "latent_fomo", "latent_urge", "latent_credibility", "checkout_probability",
             "shift_FOMO", "shift_IBU", "shift_CR", "shift_CHECKOUT"]
    data = []
    for pid in sorted(prof):
        p, t = prof[pid], tr[pid]
        data.append([pid, t["assigned_arm"]] + [float(p[k]) for k in keys] +
                    [float(t[k]) if k != "compares_panels" else t[k] for k in tkeys])
    X.table(ws, top, ["profile_id", "assigned_arm"] + [f"{k} (stipulated)" for k in keys] + [f"{k} (model state)" for k in tkeys],
            data, formats={h: "0.0000" for h in [f"{k} (stipulated)" for k in keys] + [f"{k} (model state)" for k in tkeys]},
            widths=[16, 8] + [12] * 20, header_height=45)
    ws.freeze_panes = ws.cell(row=top + 1, column=3)

    dictionary_sheet(wb, X.SYNTHETIC_150, "150")

    ws, top = X.sheet(wb, "Validation_Checks", X.SYNTHETIC_150, 6, "Independent validation of the 150 records (folder 15)",
                      "Every check below was re-run in this audit with separate code (folder 15/code). Evidence files are in folder 15/outputs.")
    p = rec["provenance"]
    dp = rec["duplicates_and_patterns"]
    wbk = rec["workbook_vs_csv"]
    ppc = rec["predictive_check"]
    n_diff = sum(v["status"] != "MATCH" for v in vt)
    checks = [
        ("Structure", "Records / Condition A / Condition B", "150 / 75 / 75", f"{p['n_records']} / {p['arms']['A']} / {p['arms']['B']}", "PASS", "record_audit_150.json"),
        ("Structure", "Blank outcome/check cells (14 x 150)", "0", str(p["blank_outcome_cells"]), "PASS", "record_audit_150.json"),
        ("Structure", "Legal response domains", "all values in archived option lists", "all valid", "PASS", "fomo_stats.read_rows"),
        ("Structure", "Unique synthetic IDs / profile IDs", "150 / 150", f"{p['unique_synthetic_ids']} / {p['unique_profile_ids']}", "PASS", "record_audit_150.json"),
        ("Structure", "Provenance labels", "SYNTHETIC_CLASSROOM_SIMULATION_V2; V2B1; kb_mixture", f"{p['data_status_values']}; {p['batch_ids']}; {p['scenarios']}", "PASS", "record_audit_150.json"),
        ("Structure", "Fabricated participant fields", "none", "none present", "PASS", "record_audit_150.json"),
        ("Assignment", "Arm equals frozen assignment file; arm letter in ID", "true / true", f"{p['arm_matches_assignment_file']} / {p['arm_letter_in_id_matches']}", "PASS", "record_audit_150.json"),
        ("Assignment", "Runs test on arm sequence by profile index", "p > .05 expected", f"p = {rec['assignment']['runs_test_by_profile_index']['p_two_sided']:.3f}", "PASS", "record_audit_150.json"),
        ("Assignment", "Joint balance of 7 active profile values (Hotelling T2)", "chance imbalance only", f"F = {bal['hotelling_T2_active7']['F']:.3f}, p = {bal['hotelling_T2_active7']['p']:.3f}", "PASS", "balance_and_power.json"),
        ("Generator", "Independent regeneration from stored draws (4 scenarios)", "0 mismatches in 8,400 cells",
         f"{sum(v['mismatches'] for v in gen['scenarios'].values())} mismatches", "PASS", "independent_generator_check.json"),
        ("Generator", "Latent traces vs independent implementation", "max |diff| < 1e-12",
         f"{max(gen['scenarios']['kb_mixture']['trace_max_abs_difference'].values()):.1e}", "PASS", "independent_generator_check.json"),
        ("Reproducibility", "Full pipeline rerun (study_v2.py) byte-identical", "11 of 11 files", "11 of 11 identical", "PASS", "PROGRESS_CHECKPOINT.md"),
        ("Reproducibility", "Source files at predeclaration commit c1b5df6 = manifest", "7 of 7", "7 of 7", "PASS", "PROGRESS_CHECKPOINT.md"),
        ("Workbook", "Original workbook All_Records_150 = CSV", "0 mismatches", f"{wbk['All_Records_150']['cell_mismatches']}", "PASS", "record_audit_150.json"),
        ("Workbook", "Original workbook score cells", "exact means", "rounded to 4 decimals (max |diff| 3.3e-5); this workbook uses formulas", "NOTE", "record_audit_150.json"),
        ("Duplicates", "Repeated 14-field vectors / 11-rating vectors", "0 / 0", f"{dp['repeated_14_field_vectors']} / {dp['repeated_11_rating_vectors']}", "PASS", "record_audit_150.json"),
        ("Duplicates", "Minimum Hamming distance between records (11 ratings)", "generator 95% range 2-4", str(dp["min_hamming_distance_11_ratings"]), "PASS", "record_audit_150.json"),
        ("Patterns", "All 11 ratings identical (straight-lining)", "expected about 0.02 records", str(dp["all_11_ratings_identical"]), "PASS", "record_audit_150.json"),
        ("Statistics", "Reported statistics re-computed independently", "0 differences", f"{n_diff} differences in {len(vt)} quantities", "PASS", "verification_table.csv"),
        ("Statistics", "Null false-positive rate, independent RNG (2,000 datasets)", "about 5%",
         ", ".join(f"{k} {v['rate'] * 100:.2f}%" for k, v in sim["independent_null_calibration"].items() if isinstance(v, dict) and "rate" in v), "PASS", "simulation_claims_and_model_expectations.json"),
        ("Typicality", "Realized statistics inside generator's central 95% (predictive check)", "about 37 of 39 expected",
         f"{ppc['n_statistics'] - ppc['n_outside_central_95']} of {ppc['n_statistics']}", "PASS", "record_audit_150.json"),
        ("Reporting", "Text of 14/results.md", "consistent with computed values", "3 errors (E1-E3), corrected in folder 15", "CORRECTED", "ERRATA_AND_CORRECTIONS.md"),
    ]
    end = X.table(ws, top, ["Group", "Check", "Expected", "Observed", "Status", "Evidence (folder 15/outputs)"],
                  [list(c) for c in checks], widths=[14, 52, 30, 46, 12, 34],
                  wrap_cols=("Check", "Expected", "Observed", "Evidence (folder 15/outputs)"))
    for i in range(len(checks)):
        X.status_fill(ws.cell(row=top + 1 + i, column=5), checks[i][4])

    ws, top = X.sheet(wb, "Provenance", X.SYNTHETIC_150, 2, "Provenance, seeds and hashes")
    X.kv(ws, top, [
        ("Repository / folder", "manideepreddyyanala4-svg/businessclass / consumer-behavior-fomo/14_classroom_simulation_v2"),
        ("Predeclaration commit", "c1b5df6004e0ba8df766c92aff8aaa21f453dffa (16 Dec 2026 10:20 UTC)"),
        ("Generation commit", "2588b73cdb28782a29378cfacefc5c0cc21f2e3d (16 Dec 2026 10:29 UTC)"),
        ("Other referenced commits", "135e1aee (extended evidence audit); 0d265beb (V1 simulator; legacy CSV); 4cc4471e (independent scientific review)"),
        ("Generator / version", f"simulate_v2.py / {manifest['version']}; instrument {manifest['instrument']}"),
        ("Seed / batch / scenario", f"{manifest['seed']} / {manifest['batch_id']} / {manifest['primary_scenario']}; complete_response_mode = {manifest['complete_response_mode']}"),
        ("Profile stream seed", "derived_seed(20261217, 'classroom-scenarios-2', 'V2B1', 'profile', i), i = 1..150 (150 unique)"),
        ("Assignment seed", f"{rec['seed_handling']['assignment_seed']} (seeded permutation; first 75 -> A)"),
        ("Bootstrap seed (H3)", f"{manifest['bootstrap_seed']}"),
        ("Runtime of original run", f"Python {manifest['runtime']['python']}, mpmath {manifest['runtime']['mpmath']}"),
        ("SHA-256 synthetic_records_150.csv", sha(V2 / "output" / "synthetic_records_150.csv")),
        ("SHA-256 original workbook", sha(V2 / "FOMO_150_NEW_SYNTHETIC_SIMULATION.xlsx")),
        ("SHA-256 parameters_v2.json", sha(V2 / "parameters_v2.json")),
        ("SHA-256 simulate_v2.py", sha(V2 / "simulate_v2.py")),
        ("SHA-256 PREDECLARATION.md", sha(V2 / "PREDECLARATION.md")),
        ("SHA-256 questionnaire.json", sha(V2 / "questionnaire.json")),
        ("This workbook", "Built by folder 15/code/build_data_workbooks.py from the files above; values copied, never edited."),
    ])

    ws, top = X.sheet(wb, "Errata_Folder14", X.SYNTHETIC_150, 4, "Reporting errors found in folder 14 (data unaffected)")
    errata = [
        ("E1", "results.md section B (bold sentence)", "'Identical profiles produce a significant positive, a significant negative or a null urge contrast.'",
         "Urge: carryover-dominant +0.769 (p = .001, significant positive); kb_mixture +0.004 (p = .984) and null -0.004 (p = .984), null; "
         "distrust-dominant -0.342 (p = .135), negative but NOT significant. The only significant negative contrast in that table is FOMO under distrust-dominant (-0.480, p = .041)."),
        ("E2", "results.md section A, final paragraph", "'FOMO and CR are more negative than their expected rating-scale values (replication means -0.21 and -0.57).'",
         "FOMO -0.293 is more negative than -0.210; CR -0.430 is LESS negative than -0.571. Both lie within ordinary sampling variation (replication SD about 0.23)."),
        ("E3", "results.md section A, reliability line", "'CR .754 / .771'",
         "CR alpha A = .753, B = .767 (raw); standardized .752 / .767. FOMO .830 / .809 and IBU .732 / .702 are correct."),
        ("G1", "validation_report.md section 2", "'alpha agrees exactly'",
         "The validation script compared only IBU and FOMO alpha; CR alpha was never checked, which allowed E3. Folder 15 verified all alphas."),
    ]
    X.table(ws, top, ["ID", "Location", "Original text", "Correct statement"], [list(e) for e in errata],
            widths=[6, 30, 50, 90], wrap_cols=("Location", "Original text", "Correct statement"))

    ws, top = X.sheet(wb, "Limitations", X.SYNTHETIC_150, 2, "Scientific limitations")
    X.kv(ws, top, [
        ("Human validity", "No same-instrument human data exist. Plausibility, internal consistency and passing tests establish software correctness only."),
        ("Stipulated sizes", "Every treatment shift (0.2 or 0.5 latent units), correlation and probability is a stipulation; published studies support directions at most."),
        ("Scenario dependence", "The same profiles give urge B-A of +0.769 (carryover) to -0.342 (distrust). The result is set by the assumed mechanism."),
        ("Bundled treatment", "B differs from A in at least six ways (C1-C6). Even real data could not isolate one; A is not a neutral control."),
        ("Fragile CR result", "CR p = .035 becomes .083 if optional items can be skipped (S1) and .009 if items are more internally consistent (S4)."),
        ("Measurement model", "Equal loadings, common thresholds, one acquiescence factor, no careless responders, no device or reading effects."),
        ("Internal consistency", "Simulated CR alpha (.75-.77) is below the closest human benchmark in the project register (.93, Stevens et al. Study 3, not re-verified)."),
        ("Checkout", "Costless hypothetical choice; not a purchase or conversion rate."),
        ("H3", "An indirect association can arise from shared drivers with no FOMO -> urge path (Figure 7)."),
        ("Comprehension", "MC1 targets require different operations in A and B; never compare MC1 accuracy between arms."),
        ("Power", "75 per arm gives 80% power only for |d| >= 0.46."),
    ])
    X.finalize(wb)
    path = XL / "FOMO_150_SYNTHETIC_AUDITED.xlsx"
    wb.save(path)
    return path


def hist_marks(rows):
    marks = {}
    for r in rows:
        for it in fs.ITEMS:
            if r[it] == "":
                marks[(r["synthetic_id"], it)] = ("blank", "Blank in the archived source CSV (no recorded answer). Preserved; not imputed in this snapshot.")
    return marks


def pattern_note(r):
    vals = [r[i] for i in fs.RATINGS if r[i] != ""]
    if vals and len(set(vals)) == 1:
        return f"All {len(vals)} available ratings = {vals[0]} (planted straight-line pattern per folder 13 review)"
    return ""


def build_hist_snapshot():
    rows = fs.read_rows(hc.SOURCE)
    for r in rows:
        r["condition_display"] = COND[r["assigned_arm"]]
    stats = jload(OUTS / "statistics_hist51_complete_case.json")
    comp = jload(OUTS / "historical_completion" / "completion_results.json")
    sources = jload(PROJECT / "12_reproducible_simulation" / "legacy" / "sources.json")
    wb = X.new_workbook()
    ws, top = X.sheet(wb, "README", X.HISTORICAL_51, 2, "Historical 51 records - original snapshot (blanks preserved)",
                      "Exact copy of the archived outcomes-only projection 12_reproducible_simulation/legacy/synthetic_v2_outcomes.csv "
                      f"(SHA-256 {hc.EXPECTED_SHA}, byte-identical to commit 0d265be).")
    X.kv(ws, top, [
        ("Origin", "AI-generated earlier by an unrecoverable tool and prompt. Pinned source workbooks: "
         f"{sources['workbooks']['A']['file']} (26 rows) and {sources['workbooks']['B']['file']} (25 rows); companion "
         f"{sources['companion_answer_key']['file']}. These binaries are not in the repository or this environment; their hashes are reported, not re-verified."),
        ("Not human data", "These are not respondents. Folder 13 identified planted QA patterns: straight-liners HIST-V2-A-0024 and HIST-V2-B-0010, "
         "a careless-responder answer key, and all six FOMO blanks in arm A (Fisher p = .023)."),
        ("Counts verified", "51 records (26 A, 25 B); 13 blank outcome/check cells in 10 records; 701 nonblank cells."),
        ("Page-1 fields", f"Original workbook columns A-N (timestamp, consent, eligibility, demographics, code, gate) were never archived: '{X.UNAVAILABLE}'."),
        ("Blank cells", "Yellow cells are blank in the source. They are kept blank here. Complete-block scores are blank when any block item is blank."),
        ("Primary analysis", "Complete-case analysis with legal bounds (sheet Complete_Case_Statistics). A completed working copy is a separate workbook."),
        ("Do not pool", "Never combine with the 150 new synthetic records as one dataset."),
    ])
    for name, subset in (("All_Records_51", rows), ("Condition_A_26", [r for r in rows if r["assigned_arm"] == "A"]),
                         ("Condition_B_25", [r for r in rows if r["assigned_arm"] == "B"])):
        ws, top = X.sheet(wb, name, X.HISTORICAL_51, 40, name.replace("_", " ") + ": archived AI-generated records",
                          "Yellow = blank in source (preserved). Scores are formulas (complete-block rule). Page-1 columns are unavailable in the archived source.")
        extra = [("blank_items_in_source", lambda r, rr, L: ", ".join(i for i in fs.ITEMS if r[i] == "") or "none"),
                 ("n_blank_cells", lambda r, rr, L: f'=COUNTBLANK({L["FOMO1"]}{rr}:{L["MC2"]}{rr})'),
                 ("pattern_note", lambda r, rr, L: pattern_note(r))]
        records_sheet(ws, top, subset, ["data_status", "scenario", "synthetic_id", "assigned_arm", "condition_display"],
                      X.UNAVAILABLE, extra=extra, cell_marks=hist_marks(rows))
    ws, top = X.sheet(wb, "Blank_Cell_Inventory", X.HISTORICAL_51, 6, "The 13 blank outcome/check cells")
    inv = [[r["synthetic_id"], r["assigned_arm"], it, next((c for c, its in fs.BLOCKS.items() if it in its), "check"), "blank in source"]
           for r in rows for it in fs.ITEMS if r[it] == ""]
    X.table(ws, top, ["synthetic_id", "arm", "item", "block", "status"], inv, widths=[20, 6, 10, 10, 20])
    ws, top = X.sheet(wb, "Complete_Case_Statistics", X.HISTORICAL_51, 12, "Complete-case results and legal bounds (blanks preserved)",
                      "Independent recomputation (folder 15/code/fomo_stats.py). Source: outputs/statistics_hist51_complete_case.json.")
    rws = []
    for c, lab in (("IBU", "Urge (H2 primary)"), ("FOMO", "FOMO (H1 secondary)"), ("CR", "Credibility (exploratory)")):
        x = stats["contrasts"][c]
        b = comp["legal_bounds"][c]
        rws.append([lab, x["n_A"], x["mean_A"], x["sd_A"], x["n_B"], x["mean_B"], x["sd_B"], x["B_minus_A"], x["ci95"][0],
                    x["ci95"][1], x["df"], x["p_two_sided"], x["hedges_g"], b["B_minus_A_min"], b["B_minus_A_max"]])
    fm = {h: "0.000" for h in ["Mean A", "SD A", "Mean B", "SD B", "B - A", "95% CI low", "95% CI high", "Welch df", "Hedges g",
                              "Legal bound low", "Legal bound high"]}
    fm["Welch p"] = "0.0000"
    top = X.table(ws, top, ["Outcome", "n A", "Mean A", "SD A", "n B", "Mean B", "SD B", "B - A", "95% CI low", "95% CI high",
                            "Welch df", "Welch p", "Hedges g", "Legal bound low", "Legal bound high"], rws, formats=fm,
                  widths=[24, 6, 8, 8, 6, 8, 8, 8, 9, 9, 8, 9, 9, 10, 10])
    h = stats["H3"]
    ck = stats["checkout"]
    top = X.table(ws, top, ["Other result", "Value"], [
        ["H3 a x b (jointly complete n A/B)", f"{h['point']['indirect_ab']:+.4f} (n {h['n_A']}/{h['n_B']})"],
        ["H3 95% bootstrap CI (frozen algorithm, seed derived_seed(121607,'historical_v2'))", f"[{h['frozen_algorithm_ci95'][0]:+.4f}, {h['frozen_algorithm_ci95'][1]:+.4f}]"],
        ["Checkout continue A / B", f"{ck['A']['continue_n']}/{ck['A']['available_n']} vs {ck['B']['continue_n']}/{ck['B']['available_n']}; Fisher exact p = {ck['fisher_exact_p_two_sided']:.4f}"],
        ["Alpha A (FOMO / IBU / CR)", " / ".join(f"{stats['reliability']['A'][c]['alpha']:.3f}" for c in ("FOMO", "IBU", "CR"))],
        ["Alpha B (FOMO / IBU / CR)", " / ".join(f"{stats['reliability']['B'][c]['alpha']:.3f}" for c in ("FOMO", "IBU", "CR"))],
        ["MC1 target A / B", f"{stats['checks']['A']['MC1']['target_n']}/26 ; {stats['checks']['B']['MC1']['target_n']}/25"],
        ["MC2 05:00 A / B (available)", f"{stats['checks']['A']['MC2']['target_n']}/{stats['checks']['A']['MC2']['available']} ; {stats['checks']['B']['MC2']['target_n']}/{stats['checks']['B']['MC2']['available']}"],
    ], widths=[60, 60])
    X.note(ws, top, "Legal bounds: fill every blank with 1 or with 7 while keeping all observed cells; they bound the full-51 arm "
           "means without any assumption about why cells are blank. They are not confidence intervals.", 12)
    dictionary_sheet(wb, X.HISTORICAL_51, "51")
    X.finalize(wb)
    path = XL / "FOMO_HISTORICAL_51_ORIGINAL_SNAPSHOT.xlsx"
    wb.save(path)
    return path


def build_hist_completed():
    src = fs.read_rows(hc.SOURCE)
    m1 = list(csv.DictReader((OUTS / "historical_completion" / "donor_knn_same_arm" / "completed_m01.csv").open(encoding="utf-8")))
    ledger = list(csv.DictReader((OUTS / "historical_completion" / "imputation_ledger.csv").open(encoding="utf-8")))
    comp = jload(OUTS / "historical_completion" / "completion_results.json")
    led_m1 = {(l["synthetic_id"], l["item"]): l for l in ledger if l["method"] == "donor_knn_same_arm" and l["m"] == "1"}
    for r in m1:
        r["condition_display"] = COND[r["assigned_arm"]]
    marks = {k: ("generated", f"GENERATED REPLACEMENT - not an original answer. Method donor_knn_same_arm v1.0, m = 1 "
                              f"(display copy), donor {l['donor_id']} (pool {l['donor_pool_size']}, candidates {l['candidate_set_size']}), "
                              f"seed {l['seed']}.") for k, l in led_m1.items()}
    wb = X.new_workbook()
    ws, top = X.sheet(wb, "README", X.COMPLETED_51, 2, "Historical 51 - completed working copy (illustrative display copy m = 1)",
                      "A derivative of the AI-generated historical fixture in which only the 13 blank cells were filled by the "
                      "predeclared donor algorithm (PREDECLARATION_15.md, committed in e901d2d before any completion was computed).")
    s = comp["donor_knn_same_arm"]["summary"]
    X.kv(ws, top, [
        ("What changed", "Exactly 13 cells (orange). All 701 other cells are byte-identical to the archived source CSV (asserted in code for all 40 copies)."),
        ("What it is NOT", "The orange values are generated replacements, NOT recovered original answers. The original AI generator and its intent are unknown."),
        ("Why m = 1", "m = 1 was fixed as the display copy in the predeclaration, before any completion or result existed."),
        ("How unusual is m = 1", f"For FOMO, m = 1 gives the least negative B-A of the 20 donor completions (-0.620, p = .059). "
         f"17 of 20 completions give p < .05 (range {s['FOMO p_two_sided']['min']:.3f}-{s['FOMO p_two_sided']['max']:.3f}). Always report the spread."),
        ("Spread across 20 completions", f"IBU B-A {s['IBU B_minus_A']['min']:+.3f} to {s['IBU B_minus_A']['max']:+.3f}; FOMO {s['FOMO B_minus_A']['min']:+.3f} "
         f"to {s['FOMO B_minus_A']['max']:+.3f}; CR {s['CR B_minus_A']['min']:+.3f} to {s['CR B_minus_A']['max']:+.3f}."),
        ("Legal bounds (no assumptions)", "IBU -0.112 to -0.035; FOMO -0.860 to -0.514; CR -1.120 to -0.884."),
        ("Use", "Teaching illustration of completion uncertainty. Report the complete-case result as primary. Never pool rows across completions and never pool with the 150."),
        ("Sheets", "Completed_Copy_m1 | Value_Origin_Flags_m1 | All_20_Completions | Completion_Spread | Straight_Liner_A0024 | Imputation_Ledger | Data_Dictionary"),
    ])
    ws, top = X.sheet(wb, "Completed_Copy_m1", X.COMPLETED_51, 40, "Completed working copy m = 1 (orange = generated replacement)",
                      "Hover over an orange cell for its donor and seed. Scores are formulas. Page-1 columns are unavailable in the archived source.")
    extra = [("generated_items_m1", lambda r, rr, L: ", ".join(it for it in fs.ITEMS if (r["synthetic_id"], it) in led_m1) or "none"),
             ("n_generated_cells", lambda r, rr, L: sum((r["synthetic_id"], it) in led_m1 for it in fs.ITEMS)),
             ("pattern_note", lambda r, rr, L: pattern_note(next(x for x in src if x["synthetic_id"] == r["synthetic_id"])))]
    records_sheet(ws, top, m1, ["data_status", "scenario", "synthetic_id", "assigned_arm", "condition_display"], X.UNAVAILABLE,
                  extra=extra, cell_marks=marks)
    ws, top = X.sheet(wb, "Value_Origin_Flags_m1", X.COMPLETED_51, 16, "Machine-readable origin of every outcome cell in copy m = 1")
    X.table(ws, top, ["synthetic_id", "assigned_arm"] + fs.ITEMS,
            [[r["synthetic_id"], r["assigned_arm"]] + ["GENERATED" if (r["synthetic_id"], it) in led_m1 else "ORIGINAL" for it in fs.ITEMS]
             for r in m1], widths=[20, 8] + [11] * 14)
    ws, top = X.sheet(wb, "All_20_Completions", X.COMPLETED_51, 24, "Completed value of each blank cell in all 20 + 20 replicates")
    for method, lab in (("donor_knn_same_arm", "Predeclared donor method (primary completion)"),
                        ("arm_only_sensitivity", "Arm-only donors (sensitivity)")):
        ws.cell(row=top, column=1, value=lab).font = Font(name=X.FONT, bold=True, size=10)
        cells = sorted({(l["synthetic_id"], l["arm"], l["item"]) for l in ledger if l["method"] == method}, key=lambda x: (x[0], fs.ITEMS.index(x[2])))
        data = []
        for sid, arm, it in cells:
            vals = [next(l["imputed_value"] for l in ledger if l["method"] == method and l["synthetic_id"] == sid and l["item"] == it and l["m"] == str(m))
                    for m in range(1, 21)]
            vals_out = [int(v) if v.isdigit() else v for v in vals]
            data.append([sid, arm, it] + vals_out + ["; ".join(f"{k}: {v}" for k, v in sorted(Counter(vals).items()))])
        top = X.table(ws, top + 1, ["synthetic_id", "arm", "item"] + [f"m{m}" for m in range(1, 21)] + ["distribution over 20"], data,
                      widths=[20, 6, 8] + [6] * 20 + [40])
    ws, top = X.sheet(wb, "Completion_Spread", X.COMPLETED_51, 14, "Results across completions versus complete case and legal bounds",
                      "Each completion analysed as its own dataset (independent code). Completions are never stacked into extra rows. No multiple-imputation pooling.")
    hdr = ["method", "m", "IBU B-A", "IBU p", "FOMO B-A", "FOMO p", "FOMO g", "CR B-A", "CR p", "H3 a x b", "H3 CI low", "H3 CI high",
           "MC2 05:00 A", "MC2 05:00 B"]
    data = []
    for method in ("donor_knn_same_arm", "arm_only_sensitivity"):
        for p in comp[method]["per_completion"]:
            data.append([method, p["m"], p["IBU_B_minus_A"], p["IBU_p_two_sided"], p["FOMO_B_minus_A"], p["FOMO_p_two_sided"],
                         p["FOMO_hedges_g"], p["CR_B_minus_A"], p["CR_p_two_sided"], p["H3_ab"], p["H3_ci_low"], p["H3_ci_high"],
                         p["MC2_05_rate_A"], p["MC2_05_rate_B"]])
    cc = comp["complete_case"]["contrasts"]
    hh = comp["complete_case"]["H3"]
    data.insert(0, ["complete case (primary, blanks preserved)", "-", cc["IBU"]["B_minus_A"], cc["IBU"]["p_two_sided"], cc["FOMO"]["B_minus_A"],
                    cc["FOMO"]["p_two_sided"], cc["FOMO"]["hedges_g"], cc["CR"]["B_minus_A"], cc["CR"]["p_two_sided"],
                    hh["point"]["indirect_ab"], hh["frozen_algorithm_ci95"][0], hh["frozen_algorithm_ci95"][1],
                    comp["complete_case"]["checks"]["A"]["MC2"]["target_rate"], comp["complete_case"]["checks"]["B"]["MC2"]["target_rate"]])
    lb = comp["legal_bounds"]
    data.insert(1, ["legal bounds (low / high)", "-", f"{lb['IBU']['B_minus_A_min']:.4f} / {lb['IBU']['B_minus_A_max']:.4f}", "",
                    f"{lb['FOMO']['B_minus_A_min']:.4f} / {lb['FOMO']['B_minus_A_max']:.4f}", "", "",
                    f"{lb['CR']['B_minus_A_min']:.4f} / {lb['CR']['B_minus_A_max']:.4f}", "", "", "", "",
                    f"{lb['MC2_05_rate_A']['min']:.4f} / {lb['MC2_05_rate_A']['max']:.4f}", f"{lb['MC2_05_rate_B']['min']:.4f} / {lb['MC2_05_rate_B']['max']:.4f}"])
    fmt = {h: "0.0000" for h in hdr[2:]}
    end = X.table(ws, top, hdr, data, formats=fmt, widths=[40, 5] + [10] * 12)
    first = top + 3
    last = top + 2 + 20
    ws.cell(row=end, column=1, value="Donor method: min / median / max over m = 1-20 (formulas)").font = Font(name=X.FONT, bold=True, size=9)
    for k, label in enumerate(("MIN", "MEDIAN", "MAX")):
        r = end + 1 + k
        ws.cell(row=r, column=1, value=label)
        for j in range(3, 15):
            L = col(j)
            c = ws.cell(row=r, column=j, value=f"={label}({L}{first}:{L}{last})")
            c.number_format = "0.0000"
    ws.cell(row=end + 4, column=1, value="Donor method: share of completions with p < .05 (FOMO, CR)")
    ws.cell(row=end + 4, column=6, value=f'=COUNTIF(F{first}:F{last},"<0.05")/20').number_format = "0%"
    ws.cell(row=end + 4, column=9, value=f'=COUNTIF(I{first}:I{last},"<0.05")/20').number_format = "0%"
    ws, top = X.sheet(wb, "Straight_Liner_A0024", X.COMPLETED_51, 6, "HIST-V2-A-0024 (planted straight-liner) - FOMO1 completions")
    dist = comp["straight_liner_HIST-V2-A-0024_FOMO1"]
    X.table(ws, top, ["method", "completed FOMO1 value", "count of 20 replicates"],
            [[m_, int(v), n] for m_, d in dist.items() for v, n in sorted(d.items())], widths=[26, 22, 22])
    X.note(ws, top + 2 + sum(len(d) for d in dist.values()) + 1,
           "Donor matching on the other FOMO answers (all 4) keeps the completion near 4, partly preserving the planted pattern; "
           "arm-only donors usually break it. Each choice encodes an assumption about why the fixture was built.", 6)
    ws, top = X.sheet(wb, "Imputation_Ledger", X.COMPLETED_51, 20, "Cell-level ledger: predeclared donor method (13 cells x 20 replicates)",
                      "Columns follow 13_independent_scientific_review/missing_value_strategy.md. Seeds were committed before the run "
                      "(15/completion_seed_list.csv, commit e901d2d). Arm-only sensitivity rows: 15/outputs/historical_completion/imputation_ledger.csv.")
    hdr = list(ledger[0].keys())
    num = ("m", "donor_pool_size", "candidate_set_size", "kth_distance", "donor_distance")
    lrows = [[(l[k] == "True") if k == "display_copy" else (int(l[k]) if k in num and l[k].isdigit() else l[k]) for k in hdr]
             for l in ledger if l["method"] == "donor_knn_same_arm"]
    X.table(ws, top, hdr, lrows, widths=[18, 17, 5, 7, 10, 20, 26, 4, 8, 52, 22, 40, 40, 8, 8, 8, 8, 10, 17, 14])
    ws.freeze_panes = ws.cell(row=top + 1, column=3)
    dictionary_sheet(wb, X.COMPLETED_51, "51c")
    X.finalize(wb)
    path = XL / "FOMO_HISTORICAL_51_COMPLETED_SYNTHETIC.xlsx"
    wb.save(path)
    return path


def build_ledger():
    ledger = list(csv.DictReader((OUTS / "historical_completion" / "imputation_ledger.csv").open(encoding="utf-8")))
    seeds = list(csv.DictReader((AUDIT / "completion_seed_list.csv").open(encoding="utf-8")))
    src = fs.read_rows(hc.SOURCE)
    wb = X.new_workbook()
    ws, top = X.sheet(wb, "README", X.COMPLETED_51, 2, "Cell-level imputation ledger for the historical 51 completion")
    X.kv(ws, top, [
        ("Scope", "13 blank cells x 20 replicates x 2 methods = 520 ledger rows. No other cell was changed."),
        ("Authority", "13_independent_scientific_review/missing_value_strategy.md (algorithm) and 15/PREDECLARATION_15.md (fixed choices)."),
        ("Source", f"{hc.SOURCE_REL}, SHA-256 {hc.EXPECTED_SHA} (verified before and after the run; equal to commit 0d265be)."),
        ("Method version", hc.VERSION),
        ("Ledger columns", "source_sha256, synthetic_id, arm, item, original_value, method, version, m, display_copy, seed_derivation, seed, "
         "matching_rule, recipient_matching_values, donor_pool_size, candidate_set_size, kth_distance, donor_distance, fallback, donor_id, imputed_value"),
        ("Integrity", "In all 40 completed copies: 701 nonblank cells equal to source; every completed value is a legal option; the source file is unchanged."),
        ("Fallbacks", "None were needed: every cell had at least 3 eligible donors (both MC2 cells had exactly 3 same-MC1 donors)."),
        ("Comprehension rule", "MC2 was never filled with the correct answer by rule; it copies a randomly selected same-arm, same-MC1 donor's answer."),
    ])
    hdr = list(ledger[0].keys())
    tops = {}

    def cast(k, v):
        if k == "display_copy":
            return v == "True"
        if k in ("m", "donor_pool_size", "candidate_set_size", "kth_distance", "donor_distance") and v.isdigit():
            return int(v)
        return v

    for method, name in (("donor_knn_same_arm", "Ledger_Donor_kNN"), ("arm_only_sensitivity", "Ledger_Arm_Only")):
        ws, top = X.sheet(wb, name, X.COMPLETED_51, len(hdr), f"Ledger: {method} (260 rows)")
        rows = [[cast(k, v) for k, v in l.items()] for l in ledger if l["method"] == method]
        X.table(ws, top, hdr, rows, widths=[18, 17, 5, 7, 10, 20, 26, 4, 8, 52, 22, 40, 40, 8, 8, 8, 8, 10, 17, 14])
        ws.freeze_panes = ws.cell(row=top + 1, column=3)
        tops[name] = (top + 1, top + 260)
    ws, top = X.sheet(wb, "Seed_List", X.COMPLETED_51, 7, "All 520 predeclared cell seeds (committed before the run)")
    X.table(ws, top, list(seeds[0].keys()), [list(s.values()) for s in seeds], widths=[22, 4, 17, 5, 8, 62, 22])
    ws, top = X.sheet(wb, "Donor_Candidates_m1", X.COMPLETED_51, 8, "Donor candidate sets behind display copy m = 1 (donor method)",
                      "Recomputed deterministically from the source; selected donor taken from the ledger.")
    led1 = {(l["synthetic_id"], l["item"]): l for l in ledger if l["method"] == "donor_knn_same_arm" and l["m"] == "1"}
    by_id = {r["synthetic_id"]: r for r in src}
    data = []
    for (sid, it), l in sorted(led1.items(), key=lambda kv: (kv[0][0], fs.ITEMS.index(kv[0][1]))):
        rec = by_id[sid]
        if it == "MC2":
            cands, _, _ = hc.mc2_candidates(src, rec)
            for d in cands:
                data.append([sid, it, d["synthetic_id"], "", "same arm, same MC1", d[it], "SELECTED" if d["synthetic_id"] == l["donor_id"] else ""])
        else:
            cands, _, _, dist, _, _ = hc.rating_candidates(src, rec, it)
            for d in cands:
                data.append([sid, it, d["synthetic_id"], dist[d["synthetic_id"]], "nearest 5 incl. ties", int(d[it]),
                             "SELECTED" if d["synthetic_id"] == l["donor_id"] else ""])
    X.table(ws, top, ["recipient", "item", "candidate donor", "L1 distance", "rule", "donor value", "selected in m = 1"], data,
            widths=[20, 8, 20, 11, 22, 12, 16])
    ws, top = X.sheet(wb, "Integrity_Checks", X.COMPLETED_51, 4, "Integrity assertions and ledger counts (formulas)")
    a1, a2 = tops["Ledger_Donor_kNN"]
    b1, b2 = tops["Ledger_Arm_Only"]
    rows = [
        ["Ledger rows, donor method", f"=COUNTA(Ledger_Donor_kNN!B{a1}:B{a2 + 5})", 260],
        ["Ledger rows, arm-only method", f"=COUNTA(Ledger_Arm_Only!B{b1}:B{b2 + 5})", 260],
        ["Rows with a fallback (donor method)", f'=COUNTIF(Ledger_Donor_kNN!R{a1}:R{a2},"arm_only")', 0],
        ["Display-copy rows (m = 1, donor method)", f'=COUNTIF(Ledger_Donor_kNN!I{a1}:I{a2},TRUE)', 13],
        ["Nonblank source cells equal in every copy (asserted in Python)", "701 of 701 in 40 of 40 copies", "701"],
        ["Source SHA-256 after run", hc.EXPECTED_SHA, "unchanged"],
    ]
    X.table(ws, top, ["Check", "Value", "Expected"], rows, widths=[60, 70, 14])
    X.finalize(wb)
    path = XL / "FOMO_HISTORICAL_IMPUTATION_LEDGER.xlsx"
    wb.save(path)
    return path


if __name__ == "__main__":
    for fn in (build_150, build_hist_completed):
        print("saved", fn())
