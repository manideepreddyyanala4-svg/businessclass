"""Predeclared donor completion of the 13 blank cells in the historical 51 synthetic fixture.

Implements PREDECLARATION_15.md section 1 (authority: 13_independent_scientific_review/
missing_value_strategy.md). The historical records are themselves AI-generated (pinned workbook names
AI_SIMULATION_v2_FOMO_Form_A/B_Responses.xlsx). Completed values are GENERATED REPLACEMENTS, never
recovered original answers. The source file is read-only and is verified before and after.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fomo_stats as fs  # noqa: E402

PROJECT = HERE.parents[1]
REPO = PROJECT.parent
SOURCE = PROJECT / "12_reproducible_simulation" / "legacy" / "synthetic_v2_outcomes.csv"
SOURCE_REL = "consumer-behavior-fomo/12_reproducible_simulation/legacy/synthetic_v2_outcomes.csv"
EXPECTED_SHA = "a17e567c82cf2e016c649aef17913f84d0ae55b1bfac289373e6d22e22024c26"
VERSION = "hist51-donor-completion-1.0"
BASE = 20261216
M = 20
K = 5
MIN_DONORS = 3
OUTDIR = HERE.parent / "outputs" / "historical_completion"
BLOCK_OF = {it: b for b, items in fs.BLOCKS.items() for it in items}


def verify_source() -> bytes:
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED_SHA:
        raise SystemExit("ABORT: source SHA-256 mismatch")
    committed = subprocess.run(["git", "show", f"0d265be:{SOURCE_REL}"], cwd=REPO, capture_output=True,
                               check=True).stdout
    if committed != raw:
        raise SystemExit("ABORT: source differs from commit 0d265be")
    return raw


def rating_candidates(rows, recipient, item):
    arm = recipient["assigned_arm"]
    others = [i for i in fs.BLOCKS[BLOCK_OF[item]] if i != item and recipient[i] != ""]
    eligible = [r for r in rows if r["assigned_arm"] == arm and r is not recipient and r[item] != ""
                and all(r[i] != "" for i in others)]
    if len(eligible) < MIN_DONORS:
        pool = [r for r in rows if r["assigned_arm"] == arm and r is not recipient and r[item] != ""]
        pool.sort(key=lambda r: r["synthetic_id"])
        return pool, len(pool), "arm_only", {r["synthetic_id"]: None for r in pool}, None, others
    dist = {r["synthetic_id"]: sum(abs(int(r[i]) - int(recipient[i])) for i in others) for r in eligible}
    ranked = sorted(eligible, key=lambda r: (dist[r["synthetic_id"]], r["synthetic_id"]))
    kth = dist[ranked[min(K, len(ranked)) - 1]["synthetic_id"]]
    cands = [r for r in ranked if dist[r["synthetic_id"]] <= kth]
    return cands, len(eligible), "none", dist, kth, others


def mc2_candidates(rows, recipient):
    arm = recipient["assigned_arm"]
    pool = [r for r in rows if r["assigned_arm"] == arm and r is not recipient and r["MC2"] != ""
            and r["MC1"] == recipient["MC1"]]
    fallback = "none"
    if len(pool) < MIN_DONORS:
        pool = [r for r in rows if r["assigned_arm"] == arm and r is not recipient and r["MC2"] != ""]
        fallback = "arm_only"
    pool.sort(key=lambda r: r["synthetic_id"])
    return pool, len(pool), fallback


def arm_only_candidates(rows, recipient, item):
    pool = [r for r in rows if r["assigned_arm"] == recipient["assigned_arm"] and r is not recipient and r[item] != ""]
    pool.sort(key=lambda r: r["synthetic_id"])
    return pool


def complete(rows, blanks, method, m, source_sha):
    tag = "completion" if method == "donor_knn_same_arm" else "completion_arm_only"
    out = [dict(r) for r in rows]
    by_id = {r["synthetic_id"]: r for r in rows}  # donors and distances always use ORIGINAL values
    ledger = []
    for sid, arm, item in blanks:
        recipient = by_id[sid]
        seed = fs.derived_seed(BASE, tag, m, sid, item)
        rng = random.Random(seed)
        kth = dist_used = None
        others = []
        if method == "arm_only_sensitivity":
            cands = arm_only_candidates(rows, recipient, item)
            pool_n, fallback = len(cands), "arm_only_by_design"
        elif item == "MC2":
            cands, pool_n, fallback = mc2_candidates(rows, recipient)
        else:
            cands, pool_n, fallback, dist, kth, others = rating_candidates(rows, recipient, item)
        donor = cands[rng.randrange(len(cands))]
        if method == "donor_knn_same_arm" and item != "MC2" and fallback == "none":
            dist_used = dist[donor["synthetic_id"]]
        value = donor[item]
        out_row = next(r for r in out if r["synthetic_id"] == sid)
        assert out_row[item] == ""
        out_row[item] = value
        ledger.append(dict(
            source_sha256=source_sha, synthetic_id=sid, arm=arm, item=item, original_value="(blank)",
            method=method, version=VERSION, m=m, display_copy=(m == 1 and method == "donor_knn_same_arm"),
            seed_derivation=f'derived_seed({BASE}, "{tag}", {m}, "{sid}", "{item}")', seed=str(seed),
            matching_rule=("same arm; same MC1 category" if item == "MC2" and method == "donor_knn_same_arm"
                           else "same arm; L1 on other answered block items; nearest 5 incl. ties"
                           if method == "donor_knn_same_arm" else "same arm only"),
            recipient_matching_values=("MC1=" + recipient["MC1"] if item == "MC2" else
                                       ";".join(f"{i}={recipient[i]}" for i in others)),
            donor_pool_size=pool_n, candidate_set_size=len(cands), kth_distance=kth, donor_distance=dist_used,
            fallback=fallback, donor_id=donor["synthetic_id"], imputed_value=value))
    return out, ledger


def assert_integrity(original, completed, blanks):
    blank_set = {(s, i) for s, _, i in blanks}
    nonblank_equal = 0
    for o, c in zip(original, completed):
        assert o["synthetic_id"] == c["synthetic_id"]
        for it in fs.ITEMS:
            if (o["synthetic_id"], it) in blank_set:
                assert c[it] != "", "unfilled mask cell"
                dom = fs.RATING_DOMAIN if it in fs.RATINGS else fs.CHOICES[it]
                assert c[it] in dom, "illegal completed value"
            else:
                assert c[it] == o[it], "original nonblank value changed"
                nonblank_equal += 1
        for k in ("data_status", "scenario", "synthetic_id", "assigned_arm"):
            assert c[k] == o[k]
    assert nonblank_equal == 701, nonblank_equal
    return nonblank_equal


def legal_bounds(rows):
    out = {}
    for c, items in fs.BLOCKS.items():
        res = {}
        for arm in ("A", "B"):
            g = fs.arm_rows(rows, arm)
            known = sum(int(r[i]) for r in g for i in items if r[i] != "")
            m = sum(r[i] == "" for r in g for i in items)
            denom = len(items) * len(g)
            res[arm] = dict(n_records=len(g), blank_cells=m, known_sum=known,
                            min_mean=(known + m) / denom, max_mean=(known + 7 * m) / denom)
        res["B_minus_A_min"] = res["B"]["min_mean"] - res["A"]["max_mean"]
        res["B_minus_A_max"] = res["B"]["max_mean"] - res["A"]["min_mean"]
        out[c] = res
    for arm in ("A", "B"):
        g = fs.arm_rows(rows, arm)
        hit = sum(r["MC2"] == "05:00" for r in g)
        blank = sum(r["MC2"] == "" for r in g)
        out[f"MC2_05_rate_{arm}"] = dict(min=hit / len(g), max=(hit + blank) / len(g), blank=blank)
    return out


def summarise(analyses):
    s = {}
    for c in ("IBU", "FOMO", "CR"):
        for q in ("B_minus_A", "p_two_sided", "hedges_g", "mean_A", "mean_B"):
            vals = [a["contrasts"][c][q] for a in analyses]
            s[f"{c} {q}"] = dict(min=min(vals), median=median(vals), max=max(vals))
        s[f"{c} share p<.05"] = sum(a["contrasts"][c]["p_two_sided"] < .05 for a in analyses) / len(analyses)
        for arm in ("A", "B"):
            vals = [a["reliability"][arm][c]["alpha"] for a in analyses]
            s[f"{c} alpha {arm}"] = dict(min=min(vals), median=median(vals), max=max(vals))
    for q in ("indirect_ab", "a", "b"):
        vals = [a["H3"]["point"][q] for a in analyses]
        s[f"H3 {q}"] = dict(min=min(vals), median=median(vals), max=max(vals))
    s["H3 CI includes 0 (share of completions)"] = sum(
        a["H3"]["independent_percentile_ci95"][0] <= 0 <= a["H3"]["independent_percentile_ci95"][1]
        for a in analyses) / len(analyses)
    for arm in ("A", "B"):
        vals = [a["checks"][arm]["MC2"]["target_rate"] for a in analyses]
        s[f"MC2 05:00 rate {arm}"] = dict(min=min(vals), median=median(vals), max=max(vals))
    return s


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    raw = verify_source()
    sha = hashlib.sha256(raw).hexdigest()
    rows = fs.read_rows(SOURCE)
    assert len(rows) == 51 and Counter(r["assigned_arm"] for r in rows) == {"A": 26, "B": 25}
    blanks = [(r["synthetic_id"], r["assigned_arm"], it) for r in rows for it in fs.ITEMS if r[it] == ""]
    assert len(blanks) == 13, len(blanks)
    assert len({b[0] for b in blanks}) == 10
    results = dict(version=VERSION, source=SOURCE_REL, source_sha256=sha, blank_cells=len(blanks),
                   records_with_blanks=len({b[0] for b in blanks}), nonblank_cells=51 * 14 - len(blanks))
    results["complete_case"] = fs.full_analysis(rows, 5000, 20261216, fs.derived_seed(121607, "historical_v2"))
    results["legal_bounds"] = legal_bounds(rows)
    ledger_all = []
    for method in ("donor_knn_same_arm", "arm_only_sensitivity"):
        analyses = []
        for m in range(1, M + 1):
            completed, ledger = complete(rows, blanks, method, m, sha)
            assert_integrity(rows, completed, blanks)
            ledger_all.extend(ledger)
            write_csv(OUTDIR / method / f"completed_m{m:02d}.csv",
                      [dict(r, completion_method=method, completion_m=m, record_status=(
                          "contains generated replacement(s)" if any(b[0] == r["synthetic_id"] for b in blanks)
                          else "all original values")) for r in completed])
            a = fs.full_analysis(completed, 5000, 20261216)
            a["m"] = m
            analyses.append(a)
        results[method] = dict(summary=summarise(analyses),
                               per_completion=[dict(m=a["m"], **{
                                   f"{c}_{q}": a["contrasts"][c][q] for c in ("IBU", "FOMO", "CR")
                                   for q in ("B_minus_A", "p_two_sided", "hedges_g", "mean_A", "mean_B", "n_A", "n_B")},
                                   H3_ab=a["H3"]["point"]["indirect_ab"],
                                   H3_ci_low=a["H3"]["independent_percentile_ci95"][0],
                                   H3_ci_high=a["H3"]["independent_percentile_ci95"][1],
                                   MC2_05_rate_A=a["checks"]["A"]["MC2"]["target_rate"],
                                   MC2_05_rate_B=a["checks"]["B"]["MC2"]["target_rate"],
                                   alpha_FOMO_A=a["reliability"]["A"]["FOMO"]["alpha"],
                                   alpha_FOMO_B=a["reliability"]["B"]["FOMO"]["alpha"],
                                   alpha_IBU_A=a["reliability"]["A"]["IBU"]["alpha"],
                                   alpha_IBU_B=a["reliability"]["B"]["IBU"]["alpha"],
                                   alpha_CR_A=a["reliability"]["A"]["CR"]["alpha"],
                                   alpha_CR_B=a["reliability"]["B"]["CR"]["alpha"]) for a in analyses])
        if method == "donor_knn_same_arm":
            results["display_copy_m1_analysis"] = analyses[0]
    write_csv(OUTDIR / "imputation_ledger.csv", ledger_all)
    cell_dist = {}
    for method in ("donor_knn_same_arm", "arm_only_sensitivity"):
        for sid, arm, item in blanks:
            vals = [l["imputed_value"] for l in ledger_all if l["method"] == method and l["synthetic_id"] == sid
                    and l["item"] == item]
            cell_dist[f"{method}|{sid}|{item}"] = dict(Counter(vals))
    results["cell_value_distributions"] = cell_dist
    results["straight_liner_HIST-V2-A-0024_FOMO1"] = {
        m_: cell_dist[f"{m_}|HIST-V2-A-0024|FOMO1"] for m_ in ("donor_knn_same_arm", "arm_only_sensitivity")}
    # source untouched afterwards
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECTED_SHA
    results["source_unchanged_after_run"] = True
    (OUTDIR / "completion_results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    # console
    print("bounds:", json.dumps({c: [round(results['legal_bounds'][c]['B_minus_A_min'], 4),
                                     round(results['legal_bounds'][c]['B_minus_A_max'], 4)] for c in fs.BLOCKS}))
    cc = results["complete_case"]["contrasts"]
    print("complete case:", {c: (round(cc[c]["B_minus_A"], 4), round(cc[c]["p_two_sided"], 4)) for c in cc})
    for method in ("donor_knn_same_arm", "arm_only_sensitivity"):
        s = results[method]["summary"]
        print(method)
        for c in ("IBU", "FOMO", "CR"):
            d, p = s[f"{c} B_minus_A"], s[f"{c} p_two_sided"]
            print(f"  {c}: B-A min/med/max {d['min']:+.4f}/{d['median']:+.4f}/{d['max']:+.4f}; "
                  f"p {p['min']:.4f}/{p['median']:.4f}/{p['max']:.4f}; share p<.05 {s[c + ' share p<.05']:.2f}")
        print("  H3 ab", {k: round(v, 4) for k, v in s["H3 indirect_ab"].items()}, "CI incl 0:",
              s["H3 CI includes 0 (share of completions)"])
    m1 = results["display_copy_m1_analysis"]["contrasts"]
    print("display copy m=1:", {c: (round(m1[c]["B_minus_A"], 4), round(m1[c]["p_two_sided"], 4)) for c in m1})
    print("straight-liner A-0024 FOMO1:", results["straight_liner_HIST-V2-A-0024_FOMO1"])
    print("fallbacks:", Counter(l["fallback"] for l in ledger_all if l["method"] == "donor_knn_same_arm"))
    print("ledger rows:", len(ledger_all))


if __name__ == "__main__":
    main()
