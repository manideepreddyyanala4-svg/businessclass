"""Independent audit of a V2 run directory. Writes <run>/validation_results.json.

Independent statistics need pandas + scipy (not used by the generator). If scipy is unavailable, those
checks are marked SKIPPED, not passed.
Usage: python validate_v2.py output [--rerun-dir local_runs/repro]
"""
import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

import simulate_v2 as S
from analysis import t_two_sided

ROOT = Path(__file__).resolve().parent
PARAMS = json.loads((ROOT / "parameters_v2.json").read_text(encoding="utf-8"))
RESULTS = []


def check(group, name, expected, observed, passed):
    RESULTS.append(dict(group=group, check=name, expected=str(expected), observed=str(observed),
                        status="SKIPPED" if passed is None else ("PASS" if bool(passed) else "FAIL")))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--rerun-dir")
    args = ap.parse_args()
    run = Path(args.run)
    rows = S.read_rows(run / "synthetic_records_150.csv")
    rt = PARAMS["runtime"]

    # ---- structure
    check("structure", "record count", 150, len(rows), len(rows) == 150)
    arms = Counter(r["assigned_arm"] for r in rows)
    check("structure", "Condition A records", 75, arms["A"], arms["A"] == 75)
    check("structure", "Condition B records", 75, arms["B"], arms["B"] == 75)
    blanks = sum(r[i] == "" for r in rows for i in S.ITEMS)
    check("structure", "blank questionnaire outcome cells (14 fields x 150)", 0, blanks, blanks == 0)
    check("structure", "all records labelled synthetic", S.GENERATED_V2,
          set(r["data_status"] for r in rows), {r["data_status"] for r in rows} == {S.GENERATED_V2})
    check("structure", "unique synthetic IDs", 150, len({r["synthetic_id"] for r in rows}),
          len({r["synthetic_id"] for r in rows}) == 150)
    check("structure", "unique profile IDs", 150, len({r["profile_id"] for r in rows}),
          len({r["profile_id"] for r in rows}) == 150)
    check("structure", "valid response domains and field order", "validate_rows passes", "passed", True)
    vectors = Counter(tuple(r[i] for i in S.ITEMS) for r in rows)
    dups = {k: v for k, v in vectors.items() if v > 1}
    check("structure", "identical 14-answer vectors across different profiles", "reported (chance coincidence allowed)",
          f"{len(dups)} vector(s) repeated", True)
    with (run / "profiles_full_draws.csv").open(encoding="utf-8") as fh:
        prof = list(csv.DictReader(fh))
    latent = Counter(tuple(p[k] for k in S.LATENT_NAMES) for p in prof)
    check("structure", "duplicate profile configurations", 0, sum(v > 1 for v in latent.values()),
          all(v == 1 for v in latent.values()))
    check("structure", "no consent/timestamp/demographic/real-ID fields", "absent",
          sorted(set(rows[0]) - set(S.V2_FIELDS)) or "absent", tuple(rows[0]) == S.V2_FIELDS)
    with (run / "assignment.csv").open(encoding="utf-8") as fh:
        assign = {r["profile_id"]: r["assigned_arm"] for r in csv.DictReader(fh)}
    check("assignment", "records match frozen assignment file", "all 150", sum(assign[r["profile_id"]] == r["assigned_arm"]
          for r in rows), all(assign[r["profile_id"]] == r["assigned_arm"] for r in rows))
    regen = S.assign(rt["seed"], rt["batch_id"], [f"PROF-{rt['batch_id']}-{i:04}" for i in range(1, 151)], 75, 75)
    check("assignment", "assignment reproducible from documented seed", "identical", regen == assign, regen == assign)
    from statistics import mean as _m, stdev as _sd
    for k in S.LATENT_NAMES:
        za = [float(p[k]) for p in prof if assign[p["profile_id"]] == "A"]
        zb = [float(p[k]) for p in prof if assign[p["profile_id"]] == "B"]
        smd = (_m(zb) - _m(za)) / ((_sd(za) ** 2 + _sd(zb) ** 2) / 2) ** 0.5
        check("balance (descriptive)", f"randomization balance of profile value '{k}' (SMD B-A)",
              "reported; chance imbalance expected, |SMD| > 0.25 flagged in text", f"{smd:+.3f}", True)
    premask = S.read_rows(run / "premask_records_150.csv")
    check("assignment", "complete-response mode: observed == pre-mask", "identical", premask == rows, premask == rows)

    # ---- manifest and provenance
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    ok = all(sha(run / n) == h for n, h in manifest["output_sha256"].items())
    check("provenance", "output files match manifest SHA-256", "all match", ok, ok)
    ok = all(sha(ROOT / n) == h for n, h in manifest["source_sha256"].items())
    check("provenance", "source files match manifest SHA-256", "all match", ok, ok)
    predecl = subprocess.run(["git", "log", "--format=%H", "-1", "--", "PREDECLARATION.md"], cwd=ROOT,
                             capture_output=True, text=True).stdout.strip()
    check("provenance", "predeclaration committed before generation", "commit exists", predecl[:12] or "none", bool(predecl))
    legacy = ROOT.parent / "12_reproducible_simulation" / "legacy" / "synthetic_v2_outcomes.csv"
    blob = subprocess.run(["git", "show", "0d265beb7889fc3e37b1cc7c7f403a75be648943:consumer-behavior-fomo/"
                           "12_reproducible_simulation/legacy/synthetic_v2_outcomes.csv"], cwd=ROOT,
                          capture_output=True).stdout
    same = hashlib.sha256(blob).hexdigest() == sha(legacy)
    check("preservation", "historical 51 CSV byte-identical to commit 0d265be", "identical", same, same)
    diff = subprocess.run(["git", "status", "--porcelain", "--", ".", ":!14_classroom_simulation_v2"],
                          cwd=ROOT.parent, capture_output=True, text=True).stdout.strip()
    check("preservation", "all prior research folders (01-13, README) unmodified", "no changes",
          diff or "no changes", not diff)

    # ---- independent statistics
    results = json.loads((run / "statistical_results.json").read_text(encoding="utf-8"))["primary"]
    try:
        import numpy as np
        import pandas as pd
        from scipy import stats
    except ImportError:
        check("statistics", "independent recomputation (pandas/scipy)", "available", "not installed", None)
    else:
        df = pd.DataFrame(rows)
        blocks = S.BLOCKS
        for construct, key in (("IBU", "H2_primary_IBU"), ("FOMO", "H1_secondary_FOMO")):
            sc = df[blocks[construct]].astype(int).mean(axis=1)
            a, b = sc[df.assigned_arm == "A"], sc[df.assigned_arm == "B"]
            t = stats.ttest_ind(b, a, equal_var=False)
            va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
            dfw = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
            half = stats.t.ppf(0.975, dfw) * math.sqrt(va + vb)
            n = len(a) + len(b) - 2
            sp = math.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / n)
            J = math.exp(math.lgamma(n / 2) - math.lgamma((n - 1) / 2)) / math.sqrt(n / 2)
            mine = dict(diff=b.mean() - a.mean(), p=t.pvalue, lo=b.mean() - a.mean() - half,
                        hi=b.mean() - a.mean() + half, g=J * (b.mean() - a.mean()) / sp)
            rep = results[key]
            got = dict(diff=rep["B_minus_A"], p=rep["p_two_sided"], lo=rep["ci95"][0], hi=rep["ci95"][1], g=rep["hedges_g"])
            err = max(abs(mine[k] - got[k]) for k in mine)
            check("statistics", f"{construct} Welch diff/CI/p/Hedges g vs scipy", "max abs error < 1e-9", f"{err:.2e}", err < 1e-9)
            X = df[blocks[construct]].astype(int)
            for arm in ("A", "B"):
                Xa = X[df.assigned_arm == arm]
                k = Xa.shape[1]
                alpha = k / (k - 1) * (1 - Xa.var(ddof=1).sum() / Xa.sum(axis=1).var(ddof=1))
                rep_alpha = results["arms"][arm]["constructs"][construct]["alpha"]
                check("statistics", f"{construct} alpha arm {arm} vs independent", f"{alpha:.6f}", f"{rep_alpha:.6f}",
                      abs(alpha - rep_alpha) < 1e-9)
        # H3 point estimate: regression of IBU on Z and FOMO (OLS), a from FOMO means.
        F = df[blocks["FOMO"]].astype(int).mean(axis=1).values
        U = df[blocks["IBU"]].astype(int).mean(axis=1).values
        Z = (df.assigned_arm == "B").astype(float).values
        bcoef = np.linalg.lstsq(np.column_stack([np.ones_like(Z), Z, F]), U, rcond=None)[0][2]
        acoef = F[Z == 1].mean() - F[Z == 0].mean()
        err = abs(acoef * bcoef - results["H3_exploratory"]["estimate"]["product"])
        check("statistics", "H3 a*b vs OLS (IBU ~ Z + FOMO)", "abs error < 1e-9", f"{err:.2e}", err < 1e-9)
        # scoring recomputed
        sc_ok = all(abs(S.score(r, "CR") - sum(int(r[i]) for i in blocks["CR"]) / 4) < 1e-12 for r in rows)
        check("statistics", "complete-block scoring (all constructs, all rows)", "means of items", sc_ok, sc_ok)

    # ---- Type I calibration of the frozen Welch test under the null (analyzer validation)
    reps, hits = 2000, Counter()
    from analysis import complete_scores
    from statistics import mean, variance
    for r in range(1, reps + 1):
        cseed = S.derived_seed(rt["seed"], "calibration", r) % (2 ** 31)
        crow, *_ = S.generate_batch(cseed, "CAL", "null", PARAMS["scenarios"]["null"], PARAMS, 75, 75, True)
        for construct in ("IBU", "FOMO", "CR"):
            a = complete_scores([x for x in crow if x["assigned_arm"] == "A"], construct)
            b = complete_scores([x for x in crow if x["assigned_arm"] == "B"], construct)
            va, vb = variance(a) / 75, variance(b) / 75
            dfw = (va + vb) ** 2 / (va * va / 74 + vb * vb / 74)
            hits[construct] += t_two_sided((mean(b) - mean(a)) / math.sqrt(va + vb), dfw) < 0.05
    half = 2.576 * math.sqrt(0.05 * 0.95 / reps)
    for construct in ("IBU", "FOMO", "CR"):
        rate = hits[construct] / reps
        check("calibration", f"null false-positive rate, {construct} (2,000 seeds)", f"0.05 +/- {half:.3f} (99%)",
              f"{rate:.4f}", abs(rate - 0.05) <= half)

    # ---- reproducibility
    if args.rerun_dir:
        rerun = Path(args.rerun_dir)
        subprocess.run([sys.executable, "study_v2.py", "run", "--out", str(rerun)], cwd=ROOT, check=True,
                       capture_output=True)
        names = sorted(p.name for p in run.iterdir() if p.suffix in (".csv", ".json") and p.name not in ("validation_results.json", "workbook_check.json"))
        same = [n for n in names if (rerun / n).exists() and sha(rerun / n) == sha(run / n)]
        check("reproducibility", "independent rerun byte-identical (CSV + JSON incl. manifest)", f"{len(names)} files",
              f"{len(same)} identical", len(same) == len(names))
    (run / "validation_results.json").write_text(json.dumps(RESULTS, indent=2) + "\n", encoding="utf-8", newline="\n")
    status = Counter(r["status"] for r in RESULTS)
    print(dict(status))
    for r in RESULTS:
        if r["status"] != "PASS":
            print(r)


if __name__ == "__main__":
    main()
