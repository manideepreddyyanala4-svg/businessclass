"""Verify the simulation-derived claims of folder 14 and compute large-n model expectations.

1. vector_model reproduces the four committed scenario files exactly from stored draws.
2. Replication summary (results.md section C) recomputed from replication_contrasts.csv.
3. Ten replicate datasets regenerated (project seed derivation for draws, independent equations) and
   compared with the stored replicate contrasts.
4. Null false-positive calibration repeated with an independent RNG (NumPy PCG64, seed 20261216).
5. H3 teaching demonstration repeated at 200,000 per arm with the independent RNG.
6. Large-n (200,000 per arm) expectations of the documented model under kb_mixture and null:
   item category probabilities, block means, alpha, correlations, checkout, MC1/MC2, response-pattern rates.
SYNTHETIC classroom simulation only.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PROJECT = HERE.parents[1]
V2 = PROJECT / "14_classroom_simulation_v2"
sys.path.insert(1, str(V2))
import vector_model as vm  # noqa: E402
import independent_generator_check as gen  # noqa: E402

OUTDIR = HERE.parent / "outputs"
SEED = 20261216
PRM = json.loads((V2 / "parameters_v2.json").read_text(encoding="utf-8"))
LARGE = 200_000


def welch_p(a, b):
    va, vb = a.var(ddof=1) / a.size, b.var(ddof=1) / b.size
    df = (va + vb) ** 2 / (va ** 2 / (a.size - 1) + vb ** 2 / (b.size - 1))
    t = (b.mean() - a.mean()) / math.sqrt(va + vb)
    return float(b.mean() - a.mean()), float(2 * stats.t.sf(abs(t), df))


def block_scores(out, block):
    return np.mean(np.column_stack([out[i] for i in block]), axis=1)


def alpha(mat):
    k = mat.shape[1]
    return float(k / (k - 1) * (1 - mat.var(axis=0, ddof=1).sum() / mat.sum(axis=1).var(ddof=1)))


def stored_draws():
    p = gen.load_profiles()
    d = {k: p[k] for k in vm.LATENTS}
    d.update(notice_u=p["notice_u"], check_u=p["check_u"], item_noise=p["item_noise"], choice_u=p["choice_u"])
    return p["profile_id"], d


def main():
    report = {}
    # 1 ------------------------------------------------------------------ exact reproduction
    pids, d = stored_draws()
    assign = {r["profile_id"]: r["assigned_arm"] for r in csv.DictReader(
        (V2 / "output" / "assignment.csv").open(encoding="utf-8", newline=""))}
    in_b = np.array([1.0 if assign[p] == "B" else 0.0 for p in pids])
    files = {"kb_mixture": "synthetic_records_150.csv", "null": "comparison_null_records.csv",
             "carryover_dominant": "comparison_carryover_dominant_records.csv",
             "distrust_dominant": "comparison_distrust_dominant_records.csv"}
    repro = {}
    for scen, f in files.items():
        out = vm.simulate(d, in_b, PRM["scenarios"][scen]["components"], PRM)
        rows = vm.to_rows(out, [assign[p] for p in pids], pids)
        stored = {r["profile_id"]: r for r in csv.DictReader((V2 / "output" / f).open(encoding="utf-8", newline=""))}
        mism = sum(rows[i][it] != stored[p][it] for i, p in enumerate(pids) for it in vm.RATINGS + ["CHECKOUT", "MC1", "MC2"])
        repro[scen] = mism
    report["vector_model_mismatches_vs_stored"] = repro

    # 2 ------------------------------------------------------------------ replication summary
    rep_rows = list(csv.DictReader((V2 / "output" / "replication_contrasts.csv").open(encoding="utf-8", newline="")))
    res_json = json.loads((V2 / "output" / "statistical_results.json").read_text(encoding="utf-8"))
    summ_check = {}
    for scen in ("kb_mixture", "null", "carryover_dominant", "distrust_dominant"):
        recs = [r for r in rep_rows if r["scenario"] == scen]
        summ_check[scen] = {}
        for c in ("IBU", "FOMO", "CR"):
            vals = np.sort(np.array([float(r[f"{c}_B_minus_A"]) for r in recs]))
            ps = np.array([float(r[f"{c}_p"]) for r in recs])
            mine = dict(n=len(recs), mean=float(vals.mean()), sd=float(vals.std(ddof=1)),
                        p05_project_convention=float(vals[int(0.05 * len(vals))]),
                        p95_project_convention=float(vals[int(0.95 * len(vals)) - 1]),
                        p05_type7=float(np.quantile(vals, 0.05)), p95_type7=float(np.quantile(vals, 0.95)),
                        share_p_below_05=float(np.mean(ps < 0.05)),
                        share_ci95_wilson=list(map(float, stats.binomtest(int(np.sum(ps < .05)), len(ps)).proportion_ci(
                            0.95, method="wilson"))))
            theirs = res_json["replication_summary"][scen][c]
            mine["max_abs_diff_vs_reported"] = max(abs(mine["mean"] - theirs["mean_B_minus_A"]),
                                                   abs(mine["sd"] - theirs["sd"]),
                                                   abs(mine["p05_project_convention"] - theirs["p05"]),
                                                   abs(mine["p95_project_convention"] - theirs["p95"]),
                                                   abs(mine["share_p_below_05"] - theirs["share_p_below_05"]))
            summ_check[scen][c] = mine
    report["replication_summary_check"] = summ_check

    # 3 ------------------------------------------------------------------ replicate spot checks
    import simulate_v2 as S  # project RNG derivation for the draws only
    spot = []
    for r in range(1, 11):
        rseed = S.derived_seed(20261217, "replication", r) % (2 ** 31)
        prof = [S.sample_profile(rseed, "REP", i) for i in range(1, 151)]
        asg = S.assign(rseed, "REP", [p["profile_id"] for p in prof], 75, 75)
        dd = {k: np.array([p[k] for p in prof]) for k in vm.LATENTS}
        dd["notice_u"] = np.array([p["notice_u"] for p in prof])
        dd["check_u"] = np.array([p["check_u"] for p in prof])
        dd["item_noise"] = {it: np.array([p["item_noise"][it] for p in prof]) for it in vm.RATINGS}
        dd["choice_u"] = np.array([p["choice_u"] for p in prof])
        ib = np.array([1.0 if asg[p["profile_id"]] == "B" else 0.0 for p in prof])
        for scen in ("kb_mixture", "null", "carryover_dominant", "distrust_dominant"):
            out = vm.simulate(dd, ib, PRM["scenarios"][scen]["components"], PRM)
            stored = next(x for x in rep_rows if int(x["replicate"]) == r and x["scenario"] == scen)
            for c, blk in (("IBU", vm.IBU), ("FOMO", vm.FOMO), ("CR", vm.CR)):
                sc = block_scores(out, blk)
                diff, p = welch_p(sc[ib == 0], sc[ib == 1])
                spot.append(dict(replicate=r, scenario=scen, construct=c,
                                 abs_diff_contrast=abs(diff - float(stored[f"{c}_B_minus_A"])),
                                 abs_diff_p=abs(p - float(stored[f"{c}_p"]))))
    report["replicate_spot_checks"] = dict(n=len(spot), max_abs_diff_contrast=max(s["abs_diff_contrast"] for s in spot),
                                           max_abs_diff_p=max(s["abs_diff_p"] for s in spot))

    # 4 ------------------------------------------------------------------ independent null calibration
    rng = np.random.Generator(np.random.PCG64(SEED))
    n_sims = 2000
    hits = {"IBU": 0, "FOMO": 0, "CR": 0}
    for _ in range(n_sims):
        dd = vm.fresh_draws(150, rng)
        ib = np.zeros(150)
        ib[rng.permutation(150)[:75]] = 1.0
        out = vm.simulate(dd, ib, [], PRM)
        for c, blk in (("IBU", vm.IBU), ("FOMO", vm.FOMO), ("CR", vm.CR)):
            sc = block_scores(out, blk)
            hits[c] += welch_p(sc[ib == 0], sc[ib == 1])[1] < 0.05
    report["independent_null_calibration"] = {
        c: dict(rate=h / n_sims, wilson95=list(map(float, stats.binomtest(h, n_sims).proportion_ci(0.95, method="wilson"))))
        for c, h in hits.items()}
    report["independent_null_calibration"]["n_datasets"] = n_sims
    report["independent_null_calibration"]["reported_project_rates"] = dict(IBU=0.0435, FOMO=0.047, CR=0.0595)

    # 5/6 ------------------------------------------------------------------ large n
    def large(scen_components, prm, seed_offset, label):
        rg = np.random.Generator(np.random.PCG64(SEED + seed_offset))
        dd = vm.fresh_draws(2 * LARGE, rg)
        ib = np.r_[np.zeros(LARGE), np.ones(LARGE)]
        out = vm.simulate(dd, ib, scen_components, prm)
        res = {"label": label}
        f, u = block_scores(out, vm.FOMO), block_scores(out, vm.IBU)
        a_ = f[ib == 1].mean() - f[ib == 0].mean()
        cross = sum(np.sum((f[ib == g] - f[ib == g].mean()) * (u[ib == g] - u[ib == g].mean())) for g in (0, 1))
        ss = sum(np.sum((f[ib == g] - f[ib == g].mean()) ** 2) for g in (0, 1))
        b_ = cross / ss
        tot = u[ib == 1].mean() - u[ib == 0].mean()
        res["h3"] = dict(a=float(a_), b=float(b_), indirect=float(a_ * b_), total=float(tot), direct=float(tot - a_ * b_))
        for arm, g in (("A", 0), ("B", 1)):
            sel = ib == g
            ar = {}
            for blk_name, blk in (("FOMO", vm.FOMO), ("IBU", vm.IBU), ("CR", vm.CR)):
                mat = np.column_stack([out[i][sel] for i in blk]).astype(float)
                sc = mat.mean(axis=1)
                ar[blk_name] = dict(mean=float(sc.mean()), sd=float(sc.std(ddof=1)), alpha=alpha(mat),
                                    all_items_identical_rate=float(np.mean(np.all(mat == mat[:, :1], axis=1))),
                                    floor_rate=float(np.mean(sc == 1)), ceiling_rate=float(np.mean(sc == 7)))
            ar["item_category_probabilities"] = {it: [float(np.mean(out[it][sel] == k)) for k in range(1, 8)]
                                                 for it in vm.RATINGS}
            all11 = np.column_stack([out[i][sel] for i in vm.RATINGS])
            ar["all_11_identical_rate"] = float(np.mean(np.all(all11 == all11[:, :1], axis=1)))
            ar["rating_sd_across_11_mean"] = float(all11.std(axis=1, ddof=1).mean())
            sF, sI, sC = block_scores(out, vm.FOMO)[sel], block_scores(out, vm.IBU)[sel], block_scores(out, vm.CR)[sel]
            ar["r_FOMO_IBU"] = float(np.corrcoef(sF, sI)[0, 1])
            ar["r_FOMO_CR"] = float(np.corrcoef(sF, sC)[0, 1])
            ar["r_IBU_CR"] = float(np.corrcoef(sI, sC)[0, 1])
            ar["checkout_continue_rate"] = float(out["CHECKOUT"][sel].mean())
            ar["MC1_probabilities_continued_restart_cannot"] = [float(np.mean(out["MC1"][sel] == k)) for k in range(3)]
            ar["MC2_probabilities_0100_0500_0900_cannot"] = [float(np.mean(out["MC2"][sel] == k)) for k in range(4)]
            ar["noticed_rate"] = float(out["_trace"]["noticed"][sel].mean())
            cs = out["CHECKOUT"][sel]
            ar["high_urge_and_leave_rate"] = float(np.mean((sI >= 5) & (cs == 0)))
            ar["high_urge_and_low_cr_rate"] = float(np.mean((sI >= 5) & (sC <= 3)))
            ar["low_urge_and_continue_rate"] = float(np.mean((sI <= 3) & (cs == 1)))
            ar["low_cr_and_continue_rate"] = float(np.mean((sC <= 3) & (cs == 1)))
            ar["high_fomo_and_low_urge_rate"] = float(np.mean((sF >= 5) & (sI <= 3)))
            res[arm] = ar
        for c in ("FOMO", "IBU", "CR"):
            res[f"{c}_B_minus_A"] = res["B"][c]["mean"] - res["A"][c]["mean"]
        return res

    sdo = json.loads(json.dumps(PRM))
    for key, value in PRM["config_variants"]["shared_drivers_off"].items():
        g_, s_ = key.split(".")
        sdo[g_][s_] = value
    report["large_n"] = {
        "kb_mixture": large(PRM["scenarios"]["kb_mixture"]["components"], PRM, 1, "kb_mixture"),
        "null": large([], PRM, 2, "null"),
        "fomo_only": large(PRM["scenarios"]["fomo_only"]["components"], PRM, 3, "fomo_only (H3 teaching)"),
        "null_shared_drivers_off": large([], sdo, 4, "null, shared drivers off (H3 teaching)"),
    }
    report["large_n_per_arm"] = LARGE
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / "simulation_claims_and_model_expectations.json").write_text(json.dumps(report, indent=2) + "\n",
                                                                          encoding="utf-8")
    print("vector model mismatches:", repro)
    print("replication max diffs:", {s: {c: round(v["max_abs_diff_vs_reported"], 15) for c, v in x.items()}
                                     for s, x in summ_check.items()})
    print("replicate spot checks:", report["replicate_spot_checks"])
    print("independent null calibration:", report["independent_null_calibration"])
    for k, v in report["large_n"].items():
        print(k, "H3", {kk: round(vv, 4) for kk, vv in v["h3"].items()},
              "B-A:", {c: round(v[f'{c}_B_minus_A'], 4) for c in ("FOMO", "IBU", "CR")})
    kb = report["large_n"]["kb_mixture"]
    for arm in "AB":
        print(arm, "alpha", {c: round(kb[arm][c]["alpha"], 3) for c in ("FOMO", "IBU", "CR")},
              "r FI/FC/IC", round(kb[arm]["r_FOMO_IBU"], 3), round(kb[arm]["r_FOMO_CR"], 3), round(kb[arm]["r_IBU_CR"], 3),
              "checkout", round(kb[arm]["checkout_continue_rate"], 3), "MC1", [round(x, 3) for x in kb[arm]["MC1_probabilities_continued_restart_cannot"]],
              "MC2", [round(x, 3) for x in kb[arm]["MC2_probabilities_0100_0500_0900_cannot"]],
              "all11same", round(kb[arm]["all_11_identical_rate"], 5))


if __name__ == "__main__":
    main()
