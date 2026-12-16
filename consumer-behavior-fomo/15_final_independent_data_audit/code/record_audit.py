"""Record-level audit of the 150 synthetic records (folder 14, batch V2B1, scenario kb_mixture).

Checks: workbook = CSV cell for cell; IDs and provenance; domains; duplicates and near-duplicates;
response patterns (straight-lining, long strings, intra-individual variability); floor/ceiling;
coherence patterns vs model expectation; checkout calibration vs model probability; checks by
noticing/attention; assignment randomness; seed handling; and a predictive check that places every
realized sample statistic inside the generator's own sampling distribution (2,000 replicate 75/75
datasets drawn with NumPy PCG64, seed 20261217+17).
SYNTHETIC classroom simulation only.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
import openpyxl
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fomo_stats as fs  # noqa: E402
import vector_model as vm  # noqa: E402

PROJECT = HERE.parents[1]
V2 = PROJECT / "14_classroom_simulation_v2"
OUT = V2 / "output"
OUTDIR = HERE.parent / "outputs"
PRM = json.loads((V2 / "parameters_v2.json").read_text(encoding="utf-8"))
PPC_SEED = 20261217 + 17
PPC_N = 2000


def sheet_rows(ws):
    rows = list(ws.iter_rows(values_only=True))
    h = next(i for i, r in enumerate(rows) if r and r[0] == "data_status")
    header = list(rows[h])
    data = [dict(zip(header, r)) for r in rows[h + 1:] if r and r[0] is not None]
    return header, data


def workbook_check(csv_rows):
    wb = openpyxl.load_workbook(V2 / "FOMO_150_NEW_SYNTHETIC_SIMULATION.xlsx", read_only=True)
    by_id = {r["synthetic_id"]: r for r in csv_rows}
    res = {}
    for name, expect_n in (("All_Records_150", 150), ("Condition_A_75", 75), ("Condition_B_75", 75)):
        header, data = sheet_rows(wb[name])
        mism, score_err, blanks = 0, 0.0, 0
        for r in data:
            src = by_id[r["synthetic_id"]]
            for col in ["data_status", "batch_id", "scenario", "profile_id", "assigned_arm", *fs.ITEMS]:
                v = r[col]
                v = "" if v is None else (str(int(v)) if isinstance(v, (int, float)) and col in fs.RATINGS else str(v))
                blanks += v == ""
                mism += v != src[col]
            for c in ("FOMO", "IBU", "CR"):
                score_err = max(score_err, abs(float(r[f"{c}_score"]) - fs.block_score(src, c)))
        arms = Counter(r["assigned_arm"] for r in data)
        res[name] = dict(rows=len(data), expected_rows=expect_n, cell_mismatches=mism, blank_cells=blanks,
                         arms=dict(arms), max_abs_score_difference=score_err,
                         score_rounding_note="score cells are stored rounded to 4 decimals" if score_err > 1e-12 else "exact")
    return res


def hamming_matrix(mat):
    return (mat[:, None, :] != mat[None, :, :]).sum(axis=2)


def runs_test(seq):
    """Wald-Wolfowitz runs test for randomness of a binary sequence (normal approximation)."""
    seq = np.asarray(seq)
    n1, n2 = int(np.sum(seq == 1)), int(np.sum(seq == 0))
    runs = 1 + int(np.sum(seq[1:] != seq[:-1]))
    mu = 2 * n1 * n2 / (n1 + n2) + 1
    var = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
    z = (runs - mu) / math.sqrt(var)
    return dict(runs=runs, expected=mu, z=z, p_two_sided=float(2 * stats.norm.sf(abs(z))))


def sample_statistics(out_or_rows, in_b=None):
    """Statistics used in the predictive check. Accepts vector-model output (codes) with in_b."""
    o = out_or_rows
    st = {}
    sel = {"A": in_b == 0, "B": in_b == 1}
    sc = {c: np.mean(np.column_stack([o[i] for i in blk]), axis=1) for c, blk in
          (("FOMO", vm.FOMO), ("IBU", vm.IBU), ("CR", vm.CR))}
    for c in sc:
        st[f"{c} B-A"] = float(sc[c][sel["B"]].mean() - sc[c][sel["A"]].mean())
    for arm in ("A", "B"):
        s = sel[arm]
        for c, blk in (("FOMO", vm.FOMO), ("IBU", vm.IBU), ("CR", vm.CR)):
            mat = np.column_stack([o[i][s] for i in blk]).astype(float)
            k = mat.shape[1]
            st[f"alpha {c} {arm}"] = float(k / (k - 1) * (1 - mat.var(axis=0, ddof=1).sum() / mat.sum(axis=1).var(ddof=1)))
            st[f"SD {c} {arm}"] = float(sc[c][s].std(ddof=1))
            st[f"within-block identical {c} {arm}"] = float(np.mean(np.all(mat == mat[:, :1], axis=1)))
        st[f"r(FOMO,IBU) {arm}"] = float(np.corrcoef(sc["FOMO"][s], sc["IBU"][s])[0, 1])
        st[f"r(FOMO,CR) {arm}"] = float(np.corrcoef(sc["FOMO"][s], sc["CR"][s])[0, 1])
        st[f"r(IBU,CR) {arm}"] = float(np.corrcoef(sc["IBU"][s], sc["CR"][s])[0, 1])
        st[f"checkout continue rate {arm}"] = float(np.mean(o["CHECKOUT"][s] == 1))
        tgt = 0 if arm == "A" else 1
        st[f"MC1 target rate {arm}"] = float(np.mean(o["MC1"][s] == tgt))
        st[f"MC1 cannot-tell rate {arm}"] = float(np.mean(o["MC1"][s] == 2))
        st[f"MC2 05:00 rate {arm}"] = float(np.mean(o["MC2"][s] == 1))
        r11 = np.column_stack([o[i][s] for i in vm.RATINGS])
        st[f"mean IRV (SD across 11 ratings) {arm}"] = float(r11.std(axis=1, ddof=1).mean())
    allr = np.column_stack([o[i] for i in vm.RATINGS])
    hm = hamming_matrix(allr)
    np.fill_diagonal(hm, 99)
    st["min Hamming distance between records (11 ratings)"] = float(hm.min())
    st["mean nearest-neighbour Hamming distance"] = float(hm.min(axis=1).mean())
    return st


def rows_to_codes(rows):
    o = {it: np.array([int(r[it]) for r in rows]) for it in vm.RATINGS}
    o["CHECKOUT"] = np.array([1 if r["CHECKOUT"] == fs.CHOICES["CHECKOUT"][0] else 0 for r in rows])
    o["MC1"] = np.array([fs.CHOICES["MC1"].index(r["MC1"]) for r in rows])
    m2 = {"01:00": 0, "05:00": 1, "09:00": 2, "Cannot remember": 3}
    o["MC2"] = np.array([m2[r["MC2"]] for r in rows])
    in_b = np.array([1 if r["assigned_arm"] == "B" else 0 for r in rows])
    return o, in_b


def main():
    rows = fs.read_rows(OUT / "synthetic_records_150.csv")
    audit = {}
    # 1. workbook vs CSV -------------------------------------------------
    audit["workbook_vs_csv"] = workbook_check(rows)
    # 2. identifiers and provenance -------------------------------------
    assign = {r["profile_id"]: r["assigned_arm"] for r in csv.DictReader((OUT / "assignment.csv").open(encoding="utf-8"))}
    ids = [r["synthetic_id"] for r in rows]
    audit["provenance"] = dict(
        n_records=len(rows), arms=dict(Counter(r["assigned_arm"] for r in rows)),
        unique_synthetic_ids=len(set(ids)), unique_profile_ids=len({r["profile_id"] for r in rows}),
        data_status_values=sorted({r["data_status"] for r in rows}), batch_ids=sorted({r["batch_id"] for r in rows}),
        scenarios=sorted({r["scenario"] for r in rows}),
        arm_matches_assignment_file=all(assign[r["profile_id"]] == r["assigned_arm"] for r in rows),
        arm_letter_in_id_matches=all(r["synthetic_id"].split("-")[3] == r["assigned_arm"] for r in rows),
        id_index_matches_profile_index=all(r["synthetic_id"][-4:] == r["profile_id"][-4:] for r in rows),
        blank_outcome_cells=sum(r[it] == "" for r in rows for it in fs.ITEMS),
        admin_fields_present=[c for c in rows[0] if c.upper() in {"TIMESTAMP", "CONSENT", "AGE", "GENDER", "CODE", "GATE"}])
    # seed handling
    seeds = [fs.derived_seed(20261217, "classroom-scenarios-2", "V2B1", "profile", i) for i in range(1, 151)]
    extra = [fs.derived_seed(20261217, "classroom-scenarios-2", "V2B1", "extra", i) for i in range(1, 151)]
    audit["seed_handling"] = dict(
        primary_seed=20261217, batch="V2B1", profile_stream_seeds_unique=len(set(seeds)) == 150,
        extra_stream_seeds_unique=len(set(extra)) == 150, overlap_profile_extra=len(set(seeds) & set(extra)),
        assignment_seed=fs.derived_seed(20261217, "classroom-scenarios-2", "V2B1", "assignment"),
        bootstrap_seed=fs.derived_seed(20261217, "classroom-scenarios-2", "V2B1", "bootstrap"),
        reserved_v1_seeds_refused=[121605, 121606, 121607])
    # 3. duplicates and patterns ----------------------------------------
    vec14 = [tuple(r[it] for it in fs.ITEMS) for r in rows]
    vec11 = np.array([[int(r[it]) for it in fs.RATINGS] for r in rows])
    hm = hamming_matrix(vec11)
    np.fill_diagonal(hm, 99)
    longest = []
    for v in vec11:
        best = cur = 1
        for a, b in zip(v[:-1], v[1:]):
            cur = cur + 1 if a == b else 1
            best = max(best, cur)
        longest.append(best)
    irv = vec11.std(axis=1, ddof=1)
    audit["duplicates_and_patterns"] = dict(
        repeated_14_field_vectors=sum(c > 1 for c in Counter(vec14).values()),
        repeated_11_rating_vectors=sum(c > 1 for c in Counter(map(tuple, vec11)).values()),
        min_hamming_distance_11_ratings=int(hm.min()),
        nearest_neighbour_hamming_distribution=dict(Counter(map(int, hm.min(axis=1)))),
        all_11_ratings_identical=int(np.sum(np.all(vec11 == vec11[:, :1], axis=1))),
        longest_identical_run_distribution=dict(sorted(Counter(longest).items())),
        records_with_run_ge_6=int(np.sum(np.array(longest) >= 6)),
        within_block_identical={c: int(sum(len({r[i] for i in blk}) == 1 for r in rows))
                                for c, blk in fs.BLOCKS.items()},
        irv_sd_across_11=dict(mean=float(irv.mean()), min=float(irv.min()), max=float(irv.max()),
                              n_below_0_5=int(np.sum(irv < 0.5))),
        rating_use_per_record_distinct_values=dict(sorted(Counter(len(set(v)) for v in vec11.tolist()).items())))
    # 4. floor / ceiling -------------------------------------------------
    fc = {}
    for arm in ("A", "B"):
        g = fs.arm_rows(rows, arm)
        fc[arm] = {it: dict(pct_1=sum(r[it] == "1" for r in g) / len(g), pct_7=sum(r[it] == "7" for r in g) / len(g))
                   for it in fs.RATINGS}
    audit["floor_ceiling_items"] = fc
    # 5. trace-based consistency ----------------------------------------
    tr = {r["profile_id"]: r for r in csv.DictReader((OUT / "profile_traces.csv").open(encoding="utf-8"))}
    prob = np.array([float(tr[r["profile_id"]]["checkout_probability"]) for r in rows])
    chose = np.array([r["CHECKOUT"] == fs.CHOICES["CHECKOUT"][0] for r in rows], dtype=float)
    order = np.argsort(prob)
    deciles = np.array_split(order, 5)
    audit["checkout_calibration_quintiles"] = [dict(mean_model_probability=float(prob[d].mean()),
                                                    observed_rate=float(chose[d].mean()), n=int(d.size))
                                               for d in deciles]
    audit["checkout_expected_vs_observed_total"] = dict(expected=float(prob.sum()), observed=int(chose.sum()))
    noticed = np.array([tr[r["profile_id"]]["compares_panels"] == "True" for r in rows])
    mc1_by_notice = {}
    for arm in ("A", "B"):
        for nflag in (True, False):
            g = [r["MC1"] for r, nn in zip(rows, noticed) if r["assigned_arm"] == arm and nn == nflag]
            mc1_by_notice[f"{arm} {'compared panels' if nflag else 'did not compare'}"] = dict(Counter(g), n=len(g))
    audit["MC1_by_model_noticing"] = mc1_by_notice
    # 6. assignment randomness ------------------------------------------
    seq = [1 if assign[f"PROF-V2B1-{i:04}"] == "B" else 0 for i in range(1, 151)]
    audit["assignment"] = dict(runs_test_by_profile_index=runs_test(seq),
                               B_in_first_75_profiles=int(sum(seq[:75])), B_in_last_75_profiles=int(sum(seq[75:])))
    # 7. predictive check -------------------------------------------------
    o, in_b = rows_to_codes(rows)
    realized = sample_statistics(o, in_b)
    rng = np.random.Generator(np.random.PCG64(PPC_SEED))
    sims = {k: [] for k in realized}
    comps = PRM["scenarios"]["kb_mixture"]["components"]
    for _ in range(PPC_N):
        d = vm.fresh_draws(150, rng)
        ib = np.zeros(150)
        ib[rng.permutation(150)[:75]] = 1
        out = vm.simulate(d, ib, comps, PRM)
        s = sample_statistics(out, ib)
        for k in sims:
            sims[k].append(s[k])
    ppc = {}
    for k, v in realized.items():
        arr = np.array(sims[k])
        lo, hi = np.quantile(arr, [0.025, 0.975])
        pct = float(np.mean(arr < v) + 0.5 * np.mean(arr == v))
        ppc[k] = dict(realized=v, generator_median=float(np.median(arr)), generator_2_5pct=float(lo),
                      generator_97_5pct=float(hi), realized_percentile=pct,
                      outside_central_95=bool(v < lo or v > hi))
    audit["predictive_check"] = dict(n_replicate_datasets=PPC_N, seed=PPC_SEED, statistics=ppc,
                                     n_statistics=len(ppc), n_outside_central_95=sum(x["outside_central_95"] for x in ppc.values()))
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / "record_audit_150.json").write_text(json.dumps(audit, indent=2, default=str) + "\n", encoding="utf-8")
    # console summary
    print(json.dumps(audit["workbook_vs_csv"], indent=1))
    print(json.dumps(audit["provenance"], indent=1))
    print(json.dumps(audit["duplicates_and_patterns"], indent=1))
    print("checkout quintiles", [(round(x["mean_model_probability"], 3), round(x["observed_rate"], 3)) for x in audit["checkout_calibration_quintiles"]],
          audit["checkout_expected_vs_observed_total"])
    print("MC1 by noticing", json.dumps(mc1_by_notice))
    print("assignment", audit["assignment"])
    print(f"PPC: {audit['predictive_check']['n_outside_central_95']} of {len(ppc)} statistics outside central 95%")
    for k, x in ppc.items():
        flag = "  <-- outside" if x["outside_central_95"] else ""
        print(f"  {k:52s} realized={x['realized']:+.3f} median={x['generator_median']:+.3f} "
              f"[{x['generator_2_5pct']:+.3f},{x['generator_97_5pct']:+.3f}] pct={x['realized_percentile']:.3f}{flag}")


if __name__ == "__main__":
    main()
