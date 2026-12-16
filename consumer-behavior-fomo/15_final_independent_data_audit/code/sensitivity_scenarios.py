"""Predeclared sensitivity scenarios S1-S4 (PREDECLARATION_15.md section 2) on the SAME 150 profiles,
assignment and kb_mixture scenario as the frozen run. The frozen records are never modified.
Every output is SYNTHETIC and labelled as a sensitivity scenario, not as more human-like data.
"""
from __future__ import annotations

import copy
import csv
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fomo_stats as fs  # noqa: E402
import vector_model as vm  # noqa: E402

PROJECT = HERE.parents[1]
V2 = PROJECT / "14_classroom_simulation_v2"
sys.path.insert(1, str(V2))
OUTDIR = HERE.parent / "outputs" / "sensitivity"
PRM = json.loads((V2 / "parameters_v2.json").read_text(encoding="utf-8"))
COMPONENTS = PRM["scenarios"]["kb_mixture"]["components"]


def stored():
    rows = list(csv.DictReader((V2 / "output" / "profiles_full_draws.csv").open(encoding="utf-8", newline="")))
    d = {k: np.array([float(r[k]) for r in rows]) for k in vm.LATENTS}
    d["notice_u"] = np.array([float(r["notice_u"]) for r in rows])
    d["choice_u"] = np.array([float(r["choice_u"]) for r in rows])
    d["late_u"] = np.array([float(r["late_u"]) for r in rows])
    d["check_u"] = np.array([json.loads(r["check_u"]) for r in rows])
    d["item_noise"] = {it: np.array([json.loads(r["item_noise"])[it] for r in rows]) for it in vm.RATINGS}
    d["missing_u"] = {it: np.array([json.loads(r["missing_u"])[it] for r in rows]) for it in fs.ITEMS}
    return [r["profile_id"] for r in rows], d


def to_rows(out, pids, arms, scen, mask=None):
    rows = vm.to_rows(out, arms, [f"{scen}-{p}" for p in pids], mask)
    for r, p in zip(rows, pids):
        r["profile_id"] = p
        r["sensitivity_scenario"] = scen
    return rows


def s1_crosscheck(pids, rows_s1):
    """Compare S1 masking with the project's own omission layer (complete_response_mode=False)."""
    import simulate_v2 as S
    mism = 0
    by = {r["profile_id"]: r for r in rows_s1}
    assign = {r["profile_id"]: r["assigned_arm"] for r in csv.DictReader(
        (V2 / "output" / "assignment.csv").open(encoding="utf-8", newline=""))}
    for i, pid in enumerate(pids, start=1):
        prof = S.sample_profile(20261217, "V2B1", i)
        assert prof["profile_id"] == pid
        obs, _, _ = S.outcomes(prof, assign[pid], PRM["scenarios"]["kb_mixture"], PRM, complete_response_mode=False)
        mism += sum(obs[it] != by[pid][it] for it in fs.ITEMS)
    return mism


def summary_row(label, res):
    row = dict(scenario=label)
    for c in ("IBU", "FOMO", "CR"):
        x = res["contrasts"][c]
        row.update({f"{c}_n_A": x["n_A"], f"{c}_n_B": x["n_B"], f"{c}_mean_A": x["mean_A"], f"{c}_mean_B": x["mean_B"],
                    f"{c}_B_minus_A": x["B_minus_A"], f"{c}_ci_low": x["ci95"][0], f"{c}_ci_high": x["ci95"][1],
                    f"{c}_p": x["p_two_sided"], f"{c}_g": x["hedges_g"],
                    f"{c}_alpha_A": res["reliability"]["A"][c]["alpha"], f"{c}_alpha_B": res["reliability"]["B"][c]["alpha"]})
    h = res["H3"]
    row.update(H3_n_A=h["n_A"], H3_n_B=h["n_B"], H3_ab=h["point"]["indirect_ab"],
               H3_ci_low=h["independent_percentile_ci95"][0], H3_ci_high=h["independent_percentile_ci95"][1])
    ck = res["checkout"]
    row.update(checkout_A=f"{ck['A']['continue_n']}/{ck['A']['available_n']}",
               checkout_B=f"{ck['B']['continue_n']}/{ck['B']['available_n']}",
               checkout_fisher_p=ck["fisher_exact_p_two_sided"])
    for arm in ("A", "B"):
        row[f"MC1_target_{arm}"] = (f"{res['checks'][arm]['MC1']['target_n']}/{res['checks'][arm]['MC1']['available']}")
        row[f"MC2_0500_{arm}"] = (f"{res['checks'][arm]['MC2']['target_n']}/{res['checks'][arm]['MC2']['available']}")
    row["blank_cells"] = sum(res["missing_by_item"]["ALL"].values())
    return row


def main():
    pids, d = stored()
    assign = {r["profile_id"]: r["assigned_arm"] for r in csv.DictReader(
        (V2 / "output" / "assignment.csv").open(encoding="utf-8", newline=""))}
    arms = [assign[p] for p in pids]
    in_b = np.array([1.0 if a == "B" else 0.0 for a in arms])
    results, table = {}, []

    base = vm.simulate(d, in_b, COMPONENTS, PRM)
    primary_rows = to_rows(base, pids, arms, "PRIMARY")
    stored_rows = {r["profile_id"]: r for r in fs.read_rows(V2 / "output" / "synthetic_records_150.csv")}
    assert all(primary_rows[i][it] == stored_rows[p][it] for i, p in enumerate(pids) for it in fs.ITEMS)

    # S1 optional-item omission on (stored draws, frozen V1 omission parameters)
    mask = vm.missing_mask(d, base, in_b, PRM)
    s1 = to_rows(base, pids, arms, "S1", mask)
    s1_mism = s1_crosscheck(pids, s1)
    # S2 careless contamination 10%
    rng = random.Random(fs.derived_seed(20261216, "sensitivity", "S2_careless", "V2B1"))
    s2 = [dict(r) for r in primary_rows]
    careless_ids = []
    for r in s2:
        r["sensitivity_scenario"] = "S2"
        r["synthetic_id"] = r["synthetic_id"].replace("PRIMARY", "S2")
        if rng.random() < 0.10:
            careless_ids.append(r["profile_id"])
            for it in fs.ITEMS:
                r[it] = rng.choice(fs.RATING_DOMAIN if it in fs.RATINGS else fs.CHOICES[it])
        r["careless_by_construction"] = r["profile_id"] in careless_ids
    # S3 default-schema MC1 guessing
    s3_out = vm.simulate(d, in_b, COMPONENTS, PRM, mc1_guess_expected_override={"A": 0.75, "B": 0.75})
    s3 = to_rows(s3_out, pids, arms, "S3")
    assert all(s3[i][it] == primary_rows[i][it] for i in range(150) for it in fs.ITEMS if it != "MC1")
    # S4 item noise 0.8 -> 0.5
    prm4 = copy.deepcopy(PRM)
    prm4["ordinal"]["item_noise"] = 0.5
    s4 = to_rows(vm.simulate(d, in_b, COMPONENTS, prm4), pids, arms, "S4")

    labels = {"PRIMARY (frozen kb_mixture, complete responses)": primary_rows,
              "S1 optional-item omission on": s1, "S2 careless responders ~10%": s2,
              "S3 MC1 default-schema guessing": s3, "S4 item noise 0.5 (higher consistency)": s4}
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for label, rows in labels.items():
        res = fs.full_analysis(rows, 5000, 20261216)
        results[label] = res
        table.append(summary_row(label, res))
        tag = label.split()[0]
        with (OUTDIR / f"{tag}_records.csv").open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with (OUTDIR / "sensitivity_summary.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    meta = dict(s1_blank_cells=sum(r[it] == "" for r in s1 for it in fs.ITEMS),
                s1_records_with_blank=sum(any(r[it] == "" for it in fs.ITEMS) for r in s1),
                s1_mismatches_vs_project_omission_layer=s1_mism,
                s2_careless_n=len(careless_ids), s2_careless_by_arm={a: sum(assign[p] == a for p in careless_ids)
                                                                     for a in "AB"},
                s2_careless_ids=careless_ids)
    (OUTDIR / "sensitivity_results.json").write_text(json.dumps(dict(meta=meta, table=table, full=results), indent=2)
                                                      + "\n", encoding="utf-8")
    print(json.dumps(meta))
    for t in table:
        print(f"{t['scenario'][:46]:46s} IBU {t['IBU_B_minus_A']:+.3f} p={t['IBU_p']:.3f} | FOMO {t['FOMO_B_minus_A']:+.3f}"
              f" p={t['FOMO_p']:.3f} | CR {t['CR_B_minus_A']:+.3f} p={t['CR_p']:.3f} | aIBU {t['IBU_alpha_A']:.2f}/"
              f"{t['IBU_alpha_B']:.2f} aCR {t['CR_alpha_A']:.2f}/{t['CR_alpha_B']:.2f} | H3 {t['H3_ab']:+.3f} "
              f"[{t['H3_ci_low']:+.3f},{t['H3_ci_high']:+.3f}] | MC1 {t['MC1_target_A']} {t['MC1_target_B']} | blanks {t['blank_cells']}")


if __name__ == "__main__":
    main()
