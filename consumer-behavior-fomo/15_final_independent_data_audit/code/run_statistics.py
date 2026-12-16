"""Independent statistical verification of the 150 synthetic records and the historical 51 (complete case).

Outputs (folder 15/outputs):
  statistics_150_primary.json, statistics_150_comparisons.json, statistics_hist51_complete_case.json,
  verification_table.csv (reported value vs independent value for every checked quantity),
  balance_and_power.json.

Predeclared independent bootstrap seed: NUMPY_SEED = 20261216 (audit date), fixed in code before running.
"""
from __future__ import annotations

import copy
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fomo_stats as fs  # noqa: E402
import independent_generator_check as gen  # noqa: E402

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
V2 = PROJECT / "14_classroom_simulation_v2"
OUTDIR = HERE.parent / "outputs"
LEGACY = PROJECT / "12_reproducible_simulation" / "legacy" / "synthetic_v2_outcomes.csv"
NUMPY_SEED = 20261216
DRAWS = 5000


def dump(name: str, obj) -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / name).write_text(json.dumps(obj, indent=2, allow_nan=True) + "\n", encoding="utf-8")


def regenerate_shared_drivers_off() -> list[dict]:
    """Rebuild the kb_mixture 'shared drivers off' variant records (not saved by the original run)."""
    prm = json.loads((V2 / "parameters_v2.json").read_text(encoding="utf-8"))
    variant = copy.deepcopy(prm)
    for key, value in prm["config_variants"]["shared_drivers_off"].items():
        group, setting = key.split(".")
        variant[group][setting] = value
    p = gen.load_profiles()
    assign = {r["profile_id"]: r["assigned_arm"] for r in csv.DictReader(
        (V2 / "output" / "assignment.csv").open(encoding="utf-8", newline=""))}
    in_b = np.array([1.0 if assign[pid] == "B" else 0.0 for pid in p["profile_id"]])
    res = gen.regenerate(p, in_b, prm["scenarios"]["kb_mixture"]["components"], variant)
    rows = []
    for i, pid in enumerate(p["profile_id"]):
        row = dict(synthetic_id=f"SDO-{pid}", profile_id=pid, assigned_arm=assign[pid])
        row.update({it: res["answers"][it][i] for it in fs.ITEMS})
        rows.append(row)
    return rows


def balance(prof_csv: Path, assign_csv: Path) -> dict:
    names = ["attention", "product_appeal", "spending_room", "agreement_style", "fomo_residual",
             "urge_residual", "deadline_belief", "deal_appeal"]
    prof = {r["profile_id"]: r for r in csv.DictReader(prof_csv.open(encoding="utf-8", newline=""))}
    arm = {r["profile_id"]: r["assigned_arm"] for r in csv.DictReader(assign_csv.open(encoding="utf-8", newline=""))}
    X = {g: np.array([[float(prof[p][k]) for k in names] for p in prof if arm[p] == g]) for g in ("A", "B")}
    out = {"smd_B_minus_A": {}, "welch_p": {}}
    for j, k in enumerate(names):
        a, b = X["A"][:, j], X["B"][:, j]
        sd = math.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
        out["smd_B_minus_A"][k] = float((b.mean() - a.mean()) / sd)
        out["welch_p"][k] = float(stats.ttest_ind(b, a, equal_var=False).pvalue)
    # Hotelling T^2 omnibus (the seven active pre-display values; deal_appeal is inactive)
    act = list(range(7))
    A, B = X["A"][:, act], X["B"][:, act]
    na, nb, p = len(A), len(B), len(act)
    S = ((na - 1) * np.cov(A, rowvar=False) + (nb - 1) * np.cov(B, rowvar=False)) / (na + nb - 2)
    diff = B.mean(axis=0) - A.mean(axis=0)
    t2 = float(na * nb / (na + nb) * diff @ np.linalg.solve(S, diff))
    F = (na + nb - p - 1) / (p * (na + nb - 2)) * t2
    out["hotelling_T2_active7"] = dict(T2=t2, F=float(F), df1=p, df2=na + nb - p - 1,
                                       p=float(stats.f.sf(F, p, na + nb - p - 1)))
    # distributional sanity: profile draws should be N(0,1) and U(0,1) by construction
    allp = np.vstack([X["A"], X["B"]])
    out["ks_standard_normal_p"] = {k: float(stats.kstest(allp[:, j], "norm").pvalue) for j, k in enumerate(names)}
    nu = np.array([float(prof[p]["notice_u"]) for p in prof])
    cu = np.array([float(prof[p]["choice_u"]) for p in prof])
    out["ks_uniform_p"] = dict(notice_u=float(stats.kstest(nu, "uniform").pvalue),
                               choice_u=float(stats.kstest(cu, "uniform").pvalue))
    return out


def statsmodels_crosscheck(rows: list[dict]) -> dict:
    try:
        import statsmodels.api as sm
        from statsmodels.stats.weightstats import CompareMeans, DescrStatsW
    except ImportError:
        return {"status": "statsmodels unavailable"}
    out = {}
    for c in ("IBU", "FOMO", "CR"):
        a = fs.scores(fs.arm_rows(rows, "A"), c)
        b = fs.scores(fs.arm_rows(rows, "B"), c)
        cm = CompareMeans(DescrStatsW(b), DescrStatsW(a))
        t, p, df = cm.ttest_ind(usevar="unequal")
        lo, hi = cm.tconfint_diff(usevar="unequal")
        out[c] = dict(t=float(t), p=float(p), df=float(df), ci95=[float(lo), float(hi)])
    jt = [(f, u, 1.0 if r["assigned_arm"] == "B" else 0.0) for r in rows
          if (f := fs.block_score(r, "FOMO")) is not None and (u := fs.block_score(r, "IBU")) is not None]
    arr = np.array(jt)
    m1 = sm.OLS(arr[:, 0], sm.add_constant(arr[:, 2])).fit()
    m2 = sm.OLS(arr[:, 1], sm.add_constant(np.column_stack([arr[:, 2], arr[:, 0]]))).fit()
    out["H3_ols"] = dict(a=float(m1.params[1]), b=float(m2.params[2]), ab=float(m1.params[1] * m2.params[2]))
    return out


def get(d, path):
    for k in path:
        d = d[k]
    return d


def main() -> int:
    rep = json.loads((V2 / "output" / "statistical_results.json").read_text(encoding="utf-8"))
    manifest = json.loads((V2 / "output" / "manifest.json").read_text(encoding="utf-8"))
    boot_seed = fs.derived_seed(20261217, "classroom-scenarios-2", "V2B1", "bootstrap")
    assert boot_seed == manifest["bootstrap_seed"], "bootstrap seed derivation mismatch"
    hist_seed = fs.derived_seed(121607, "historical_v2")

    primary_rows = fs.read_rows(V2 / "output" / "synthetic_records_150.csv")
    primary = fs.full_analysis(primary_rows, DRAWS, NUMPY_SEED, boot_seed)
    primary["statsmodels_crosscheck"] = statsmodels_crosscheck(primary_rows)
    dump("statistics_150_primary.json", primary)

    comparisons = {}
    for scen in ("null", "carryover_dominant", "distrust_dominant"):
        rows = fs.read_rows(V2 / "output" / f"comparison_{scen}_records.csv")
        comparisons[scen] = fs.full_analysis(rows, DRAWS, NUMPY_SEED, boot_seed)
    sdo = regenerate_shared_drivers_off()
    comparisons["kb_mixture_shared_drivers_off"] = fs.full_analysis(sdo, DRAWS, NUMPY_SEED, boot_seed)
    dump("statistics_150_comparisons.json", comparisons)

    hist_rows = fs.read_rows(LEGACY)
    hist = fs.full_analysis(hist_rows, DRAWS, NUMPY_SEED, hist_seed)
    hist["statsmodels_crosscheck"] = statsmodels_crosscheck(hist_rows)
    hist["source_sha256"] = fs.sha256(LEGACY)
    dump("statistics_hist51_complete_case.json", hist)

    bal = balance(V2 / "output" / "profiles_full_draws.csv", V2 / "output" / "assignment.csv")
    bal["power_80pct_min_abs_d"] = {
        "75_vs_75": fs.power_threshold(75, 75), "50_vs_50": fs.power_threshold(50, 50),
        "26_vs_25": fs.power_threshold(26, 25), "25_vs_25": fs.power_threshold(25, 25),
        "20_vs_25 (historical FOMO complete case)": fs.power_threshold(20, 25)}
    dump("balance_and_power.json", bal)

    # ---------------------------------------------------------------- verification table
    vt = []

    def add(source, quantity, reported, independent, tol, note=""):
        diff = None if reported is None or independent is None else abs(reported - independent)
        status = "MATCH" if diff is not None and diff <= tol else "DIFFERENT"
        vt.append(dict(source=source, quantity=quantity, reported=reported, independent=independent,
                       abs_difference=diff, tolerance=tol, status=status, note=note))

    keymap = {"IBU": "H2_primary_IBU", "FOMO": "H1_secondary_FOMO"}
    for label, res_ind, res_rep in [("150 primary kb_mixture", primary, rep["primary"]),
                                    *[(f"150 comparison {s}", comparisons[s], rep["matched_comparisons"][s])
                                      for s in ("null", "carryover_dominant", "distrust_dominant",
                                                "kb_mixture_shared_drivers_off")],
                                    ("historical 51 complete case", hist, rep["historical_51_separate"])]:
        for c, k in keymap.items():
            r, i = res_rep[k], res_ind["contrasts"][c]
            add(label, f"{c} n A/B", r["A"]["n"] * 1000 + r["B"]["n"], i["n_A"] * 1000 + i["n_B"], 0,
                "encoded as nA*1000+nB")
            for q, qi in (("B_minus_A", "B_minus_A"), ("t", "t"), ("df", "df"), ("p_two_sided", "p_two_sided"),
                          ("hedges_g", "hedges_g")):
                add(label, f"{c} {q}", r[q], i[qi], 1e-9)
            add(label, f"{c} CI low", r["ci95"][0], i["ci95"][0], 1e-9)
            add(label, f"{c} CI high", r["ci95"][1], i["ci95"][1], 1e-9)
            add(label, f"{c} mean A", r["A"]["mean"], i["mean_A"], 1e-12)
            add(label, f"{c} mean B", r["B"]["mean"], i["mean_B"], 1e-12)
            add(label, f"{c} SD A", r["A"]["sd"], i["sd_A"], 1e-12)
            add(label, f"{c} SD B", r["B"]["sd"], i["sd_B"], 1e-12)
        rh, ih = res_rep["H3_exploratory"], res_ind["H3"]
        add(label, "H3 a", rh["estimate"]["a"], ih["point"]["a"], 1e-12)
        add(label, "H3 b", rh["estimate"]["b"], ih["point"]["b"], 1e-12)
        add(label, "H3 a*b", rh["estimate"]["product"], ih["point"]["indirect_ab"], 1e-12)
        add(label, "H3 bootstrap CI low (frozen algorithm replay)", rh["ci95"][0], ih["frozen_algorithm_ci95"][0],
            1e-12)
        add(label, "H3 bootstrap CI high (frozen algorithm replay)", rh["ci95"][1], ih["frozen_algorithm_ci95"][1],
            1e-12)
        for arm in ("A", "B"):
            for c in ("FOMO", "IBU", "CR"):
                ra = res_rep["arms"][arm]["constructs"][c]
                add(label, f"{c} alpha arm {arm}", ra["alpha"], res_ind["reliability"][arm][c]["alpha"], 1e-12)
                for it, val in ra["corrected_item_total_r"].items():
                    add(label, f"{c} corrected item-total r {it} arm {arm}", val,
                        res_ind["reliability"][arm][c]["corrected_item_total_r"][it], 1e-12)
            cat = res_rep["arms"][arm]["categorical"]
            add(label, f"CHECKOUT continue arm {arm}", cat["CHECKOUT"]["counts"]["Continue to simulated checkout"],
                res_ind["checkout"][arm]["continue_n"], 0)
            for item in ("MC1", "MC2"):
                for opt, cnt in cat[item]["counts"].items():
                    ind = res_ind["checks"][arm][item]["counts"]["(blank)" if opt == "" else opt]
                    add(label, f"{item} '{opt or '(blank)'}' arm {arm}", cnt, ind, 0)
            for pair, val in res_rep["arms"][arm]["between_constructs"].items():
                l, rr = pair.split("_")
                add(label, f"r({l},{rr}) arm {arm}", val["pearson_r"],
                    res_ind["construct_correlations"][arm][f"{l}-{rr}"]["pearson_r"], 1e-12)
            mx = res_rep["arms"][arm]["mixed_responses"]
            add(label, f"urge>=5 & leave arm {arm}", mx["high_urge_and_leave"],
                res_ind["mixed_patterns"][arm]["high_urge_and_leave"], 0)
            add(label, f"urge>=5 & CR<=3 arm {arm}", mx["high_urge_and_low_credibility"],
                res_ind["mixed_patterns"][arm]["high_urge_and_low_credibility"], 0)
            for it, freq in res_rep["arms"][arm]["item_counts"].items():
                for opt, cnt in freq.items():
                    add(label, f"{it}={opt or '(blank)'} arm {arm}", cnt,
                        res_ind["item_frequencies"][arm][it]["(blank)" if opt == "" else opt], 0)

    with (OUTDIR / "verification_table.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(vt[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(vt)
    n_diff = sum(v["status"] != "MATCH" for v in vt)
    print(f"verification rows: {len(vt)}; DIFFERENT: {n_diff}")
    for v in vt:
        if v["status"] != "MATCH":
            print("  DIFF:", v)
    pc = primary["contrasts"]
    print("\nPRIMARY (independent):")
    for c in ("IBU", "FOMO", "CR"):
        x = pc[c]
        print(f"  {c}: B-A={x['B_minus_A']:+.4f} CI[{x['ci95'][0]:.3f},{x['ci95'][1]:.3f}] t={x['t']:.4f} "
              f"df={x['df']:.2f} p={x['p_two_sided']:.6f} g={x['hedges_g']:+.4f} g95%[{x['hedges_g_ci95_approx'][0]:.3f},"
              f"{x['hedges_g_ci95_approx'][1]:.3f}]")
    h = primary["H3"]
    print(f"  H3: a={h['point']['a']:.4f} b={h['point']['b']:.4f} ab={h['point']['indirect_ab']:.4f} "
          f"frozenCI={h['frozen_algorithm_ci95']} independentCI={h['independent_percentile_ci95']}")
    ck = primary["checkout"]
    print(f"  CHECKOUT: A {ck['A']['continue_n']}/{ck['A']['available_n']} B {ck['B']['continue_n']}/"
          f"{ck['B']['available_n']} RD={ck['risk_difference_B_minus_A']:+.4f} Newcombe={ck['risk_difference_ci95_newcombe']}"
          f" Fisher p={ck['fisher_exact_p_two_sided']:.6f} condOR={ck['conditional_mle_odds_ratio_B_vs_A']:.3f} "
          f"{ck['conditional_or_ci95']}")
    print("  statsmodels:", json.dumps(primary["statsmodels_crosscheck"]))
    print("  alpha A/B CR:", primary["reliability"]["A"]["CR"]["alpha"], primary["reliability"]["B"]["CR"]["alpha"])
    print("BALANCE:", json.dumps(bal["hotelling_T2_active7"]), json.dumps(bal["power_80pct_min_abs_d"]))
    return 0 if n_diff == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
