"""Independent re-implementation of the documented V2 outcome equations.

Purpose
-------
Verify that every outcome cell in the committed 150-record run (and its three matched
comparison scenarios) follows from the *documented* model (14_classroom_simulation_v2/
methodology.md section 5 and parameters_v2.json) applied to the *stored* random draws
(output/profiles_full_draws.csv) and the stored assignment (output/assignment.csv).

Independence
------------
This module does NOT import simulate_v2.py. It re-implements the equations with NumPy from the
written methodology. One detail is not stated in the prose and was taken from the code: the order
in which the six stored check uniforms feed the MC1/MC2 branches
(correct1, unsure1, guess1, correct2, unsure2, guess2). This is disclosed in the audit report.

Everything here is SYNTHETIC classroom simulation; nothing describes real people.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
V2 = PROJECT / "14_classroom_simulation_v2"
OUT = V2 / "output"

FOMO = ["FOMO1", "FOMO2", "FOMO3", "FOMO4"]
IBU = ["IBU1", "IBU2", "IBU3"]
CR = ["CR1", "CR2", "CR3", "CR4"]
RATINGS = FOMO + IBU + CR
ITEMS = FOMO + IBU + ["CHECKOUT"] + CR + ["MC1", "MC2"]
CONTINUE, LEAVE = "Continue to simulated checkout", "Leave the offer"
MC1_CONT = "Continued counting down in line with elapsed time"
MC1_RESTART = "Appeared to restart / show more time than expected"
MC1_UNSURE = "Cannot tell"


def logistic(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def load_profiles() -> dict:
    rows = list(csv.DictReader((OUT / "profiles_full_draws.csv").open(encoding="utf-8", newline="")))
    p = {k: np.array([float(r[k]) for r in rows]) for k in (
        "attention", "product_appeal", "spending_room", "agreement_style", "fomo_residual",
        "urge_residual", "deadline_belief", "notice_u", "choice_u")}
    p["profile_id"] = [r["profile_id"] for r in rows]
    p["check_u"] = np.array([json.loads(r["check_u"]) for r in rows])
    p["item_noise"] = {it: np.array([json.loads(r["item_noise"])[it] for r in rows]) for it in RATINGS}
    return p


def regenerate(p: dict, in_b: np.ndarray, components: list[dict], prm: dict) -> dict:
    """Apply the documented equations. Returns answers (lists of strings) and latent traces."""
    base, ordn, chk, co = prm["baseline"], prm["ordinal"], prm["checks"], prm["checkout"]
    p_notice = logistic(chk["notice_intercept"] + chk["notice_attention"] * p["attention"])
    noticed = (p["notice_u"] < p_notice).astype(float)
    gates = {"all": np.ones_like(p_notice), "noticed": noticed,
             "attention_decreasing_offset": 1.5 - p_notice,
             "attention_increasing_offset": 0.5 + p_notice}
    shift = {k: np.zeros_like(p_notice) for k in ("FOMO", "IBU", "CR", "CHECKOUT")}
    item_shift = {it: np.zeros_like(p_notice) for it in RATINGS}
    for comp in components:
        mult = in_b * gates[comp["gate"]]
        for k, v in comp.get("shifts", {}).items():
            shift[k] = shift[k] + mult * v
        for it, v in comp.get("item_shifts", {}).items():
            item_shift[it] = item_shift[it] + mult * v

    lat = {
        "FOMO": base["fomo"] + base["valuation_fomo"] * p["product_appeal"]
        + base["deadline_fomo"] * p["deadline_belief"] + base["fomo_noise"] * p["fomo_residual"] + shift["FOMO"],
        "IBU": base["urge"] + base["valuation_urge"] * p["product_appeal"]
        + base["shared_fomo_urge"] * p["fomo_residual"] + base["urge_noise"] * p["urge_residual"] + shift["IBU"],
        "CR": base["credibility"] + base["credibility_noise"] * p["deadline_belief"] + shift["CR"],
    }
    thr = np.array(ordn["thresholds"]) * ordn["threshold_scale"]
    ans: dict[str, list] = {}
    for block, items in (("FOMO", FOMO), ("IBU", IBU), ("CR", CR)):
        for it in items:
            signal = (lat[block] + ordn["offsets"][it] + ordn["style"] * p["agreement_style"]
                      + ordn["item_noise"] * p["item_noise"][it] + item_shift[it])
            cat = (signal[:, None] >= thr[None, :]).sum(axis=1) + 1  # count thresholds passed
            ans[it] = [str(int(c)) for c in cat]
    prob_checkout = logistic(co["intercept"] + co["urge"] * lat["IBU"] + co["credibility"] * lat["CR"]
                             + co["budget"] * p["spending_room"] + shift["CHECKOUT"])
    ans["CHECKOUT"] = [CONTINUE if u < q else LEAVE for u, q in zip(p["choice_u"], prob_checkout)]

    # Check items: V1 check model as documented (branch order of the six uniforms from code).
    recall = logistic(chk["recall_intercept"] + chk["recall_attention"] * p["attention"])
    mc1, mc2 = [], []
    for i in range(len(p_notice)):
        c1, s1, g1, c2, s2, g2 = p["check_u"][i]
        b = bool(in_b[i])
        expected, other = (MC1_RESTART, MC1_CONT) if b else (MC1_CONT, MC1_RESTART)
        if noticed[i] and c1 < chk["mc1_success_if_noticed"]:
            mc1.append(expected)
        elif s1 < chk["mc1_unsure"]:
            mc1.append(MC1_UNSURE)
        else:
            mc1.append(expected if g1 < chk["mc1_guess_expected"] else other)
        earlier, never = ("01:00", "09:00") if b else ("09:00", "01:00")
        if c2 < recall[i]:
            mc2.append("05:00")
        elif s2 < chk["mc2_unsure"]:
            mc2.append("Cannot remember")
        else:
            mc2.append(earlier if g2 < chk["guess_earlier"] else never)
    ans["MC1"], ans["MC2"] = mc1, mc2
    traces = dict(p_notice=p_notice, noticed=noticed, latent_fomo=lat["FOMO"], latent_urge=lat["IBU"],
                  latent_credibility=lat["CR"], checkout_probability=prob_checkout,
                  shift_FOMO=shift["FOMO"], shift_IBU=shift["IBU"], shift_CR=shift["CR"],
                  shift_CHECKOUT=shift["CHECKOUT"])
    return dict(answers=ans, traces=traces)


def main() -> int:
    prm = json.loads((V2 / "parameters_v2.json").read_text(encoding="utf-8"))
    p = load_profiles()
    assign = {r["profile_id"]: r["assigned_arm"]
              for r in csv.DictReader((OUT / "assignment.csv").open(encoding="utf-8", newline=""))}
    in_b = np.array([1.0 if assign[pid] == "B" else 0.0 for pid in p["profile_id"]])
    report = {"description": "Independent regeneration of committed outcome cells from stored draws",
              "scenarios": {}}
    files = {"kb_mixture": "synthetic_records_150.csv", "null": "comparison_null_records.csv",
             "carryover_dominant": "comparison_carryover_dominant_records.csv",
             "distrust_dominant": "comparison_distrust_dominant_records.csv"}
    all_ok = True
    for scen, fname in files.items():
        rows = list(csv.DictReader((OUT / fname).open(encoding="utf-8", newline="")))
        by_pid = {r["profile_id"]: r for r in rows}
        res = regenerate(p, in_b, prm["scenarios"][scen]["components"], prm)
        mismatches = []
        for i, pid in enumerate(p["profile_id"]):
            row = by_pid[pid]
            if row["assigned_arm"] != assign[pid]:
                mismatches.append((pid, "assigned_arm", row["assigned_arm"], assign[pid]))
            for it in ITEMS:
                if row[it] != res["answers"][it][i]:
                    mismatches.append((pid, it, row[it], res["answers"][it][i]))
        cells = len(rows) * len(ITEMS)
        entry = dict(file=fname, records=len(rows), cells_compared=cells, mismatches=len(mismatches),
                     first_mismatches=mismatches[:10])
        if scen == "kb_mixture":  # also compare latent traces with the stored trace file
            tr = {r["profile_id"]: r for r in csv.DictReader((OUT / "profile_traces.csv").open(
                encoding="utf-8", newline=""))}
            maxdiff = {}
            for key in ("p_notice", "latent_fomo", "latent_urge", "latent_credibility",
                        "checkout_probability", "shift_FOMO", "shift_IBU", "shift_CR", "shift_CHECKOUT"):
                stored = np.array([float(tr[pid][key]) for pid in p["profile_id"]])
                maxdiff[key] = float(np.max(np.abs(stored - res["traces"][key])))
            noticed_match = all((tr[pid]["compares_panels"] == "True") == bool(res["traces"]["noticed"][i])
                                for i, pid in enumerate(p["profile_id"]))
            entry["trace_max_abs_difference"] = maxdiff
            entry["compares_panels_identical"] = noticed_match
            entry["trace_ok"] = noticed_match and max(maxdiff.values()) < 1e-12
            all_ok &= entry["trace_ok"]
        all_ok &= not mismatches
        report["scenarios"][scen] = entry
    report["all_cells_reproduced"] = all_ok
    out = HERE.parent / "outputs" / "independent_generator_check.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "first_mismatches"}
                      for k, v in report["scenarios"].items()}, indent=1))
    print("ALL CELLS REPRODUCED:", all_ok)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
