"""Run the predeclared V2 classroom simulation (150 synthetic records) and its frozen analyses.

Usage (from this directory):
    python study_v2.py run --out local_runs/<new_dir>
Outputs are written only to a directory that does not yet exist.
"""
import argparse
import json
import math
import platform
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from statistics import mean, stdev, variance

import mpmath

import simulate_v2 as S
from analysis import analyze, complete_scores, t_two_sided

ROOT = Path(__file__).resolve().parent
PARAMS = json.loads((ROOT / "parameters_v2.json").read_text(encoding="utf-8"))
LEGACY = ROOT.parent / "12_reproducible_simulation" / "legacy" / "synthetic_v2_outcomes.csv"
SOURCES = ("questionnaire.json", "parameters_v2.json", "simulate_v2.py", "analysis.py", "study_v2.py",
           "requirements.txt", "PREDECLARATION.md")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
                          encoding="utf-8", newline="\n")


def config_variant(name):
    config = deepcopy(PARAMS)
    for key, value in PARAMS["config_variants"].get(name, {}).items():
        group, setting = key.split(".")
        config[group][setting] = value
    return config


def quick_contrast(rows, construct):
    a = complete_scores([r for r in rows if r["assigned_arm"] == "A"], construct)
    b = complete_scores([r for r in rows if r["assigned_arm"] == "B"], construct)
    sa, sb = variance(a) / len(a), variance(b) / len(b)
    diff = mean(b) - mean(a)
    df = (sa + sb) ** 2 / (sa * sa / (len(a) - 1) + sb * sb / (len(b) - 1))
    return diff, t_two_sided(diff / math.sqrt(sa + sb), df)


def checkout_rate(rows, arm):
    chosen = [r["CHECKOUT"] for r in rows if r["assigned_arm"] == arm and r["CHECKOUT"]]
    return sum(c == S.SCHEMA["items"]["CHECKOUT"]["choices"][0] for c in chosen) / len(chosen)


def large_n_h3(scenario_name, config, n_per_arm, seed):
    """Point decomposition at large n (no bootstrap): total, indirect (a*b) and direct = total - a*b."""
    profiles = [S.sample_profile(seed, "LARGE", i) for i in range(1, 2 * n_per_arm + 1)]
    rows, *_ = S.generate_batch(seed, "LARGE", scenario_name, PARAMS["scenarios"][scenario_name],
                                config, n_per_arm, n_per_arm, True, profiles)
    return dict(scenario=scenario_name, n_per_arm=n_per_arm, seed=seed, **S.h3_decomposition(rows))


def run(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"Choose a new output directory: {out}")
    rt = PARAMS["runtime"]
    seed, batch, n_a, n_b = rt["seed"], rt["batch_id"], rt["n_a"], rt["n_b"]
    out.mkdir(parents=True)
    stages = {}

    # Stage 1: profiles, frozen to disk before any outcome exists.
    profiles = [S.sample_profile(seed, batch, i) for i in range(1, n_a + n_b + 1)]
    flat = []
    for p in profiles:
        row = dict(profile_id=p["profile_id"], **{k: repr(p[k]) for k in S.LATENT_NAMES},
                   deal_appeal=repr(p["deal_appeal"]), notice_u=repr(p["notice_u"]),
                   check_u=json.dumps(p["check_u"]), item_noise=json.dumps(p["item_noise"]),
                   choice_u=repr(p["choice_u"]), late_u=repr(p["late_u"]),
                   missing_u=json.dumps(p["missing_u"]))
        flat.append(row)
    S.write_csv(out / "profiles_full_draws.csv", flat)
    stages["1_profiles_sha256"] = digest(out / "profiles_full_draws.csv")

    # Stage 2: assignment.
    assignment = S.assign(seed, batch, [p["profile_id"] for p in profiles], n_a, n_b)
    S.write_csv(out / "assignment.csv", [dict(profile_id=k, assigned_arm=v) for k, v in assignment.items()])
    stages["2_assignment_sha256"] = digest(out / "assignment.csv")

    # Stage 3: primary outcomes (complete-response mode by assumption).
    primary = PARAMS["primary_scenario"]
    observed, full, traces, _, _ = S.generate_batch(seed, batch, primary, PARAMS["scenarios"][primary], PARAMS,
                                                    n_a, n_b, rt["complete_response_mode"], profiles, assignment)
    S.validate_rows(observed)
    S.write_csv(out / "synthetic_records_150.csv", observed)
    S.write_csv(out / "premask_records_150.csv", full)
    S.write_csv(out / "profile_traces.csv", [{k: (repr(v) if isinstance(v, float) else v) for k, v in t.items()}
                                              for t in traces])
    stages["3_records_sha256"] = digest(out / "synthetic_records_150.csv")

    boot = S.derived_seed(seed, S.VERSION, batch, "bootstrap")
    results = dict(primary=analyze(observed, boot, rt["bootstrap_draws"]))

    # Matched comparisons: same profiles and assignment, other predeclared scenarios / variant.
    comparisons = {}
    for name in PARAMS["comparison_scenarios"]:
        rows, *_ = S.generate_batch(seed, batch, name, PARAMS["scenarios"][name], PARAMS, n_a, n_b, True,
                                    profiles, assignment)
        S.write_csv(out / f"comparison_{name}_records.csv", rows)
        comparisons[name] = analyze(rows, boot, rt["bootstrap_draws"])
    variant_rows, *_ = S.generate_batch(seed, batch, primary, PARAMS["scenarios"][primary],
                                        config_variant("shared_drivers_off"), n_a, n_b, True, profiles, assignment)
    comparisons["kb_mixture_shared_drivers_off"] = analyze(variant_rows, boot, rt["bootstrap_draws"])
    results["matched_comparisons"] = comparisons

    # Replication: the realized sample is one of many under the same assumptions.
    replication = []
    for r in range(1, rt["replication_seeds"] + 1):
        rseed = S.derived_seed(seed, "replication", r) % (2 ** 31)
        rprof = [S.sample_profile(rseed, "REP", i) for i in range(1, n_a + n_b + 1)]
        rassign = S.assign(rseed, "REP", [p["profile_id"] for p in rprof], n_a, n_b)
        for name in [primary, *PARAMS["comparison_scenarios"]]:
            rows, *_ = S.generate_batch(rseed, "REP", name, PARAMS["scenarios"][name], PARAMS, n_a, n_b, True,
                                        rprof, rassign)
            rec = dict(replicate=r, seed=rseed, scenario=name)
            for construct in ("IBU", "FOMO", "CR"):
                rec[f"{construct}_B_minus_A"], rec[f"{construct}_p"] = quick_contrast(rows, construct)
            rec["checkout_B_minus_A"] = checkout_rate(rows, "B") - checkout_rate(rows, "A")
            replication.append(rec)
    S.write_csv(out / "replication_contrasts.csv", [{k: (repr(v) if isinstance(v, float) else v)
                                                     for k, v in r.items()} for r in replication])
    summary = {}
    for name in [primary, *PARAMS["comparison_scenarios"]]:
        recs = [r for r in replication if r["scenario"] == name]
        summary[name] = {}
        for construct in ("IBU", "FOMO", "CR"):
            vals = sorted(r[f"{construct}_B_minus_A"] for r in recs)
            summary[name][construct] = dict(
                mean_B_minus_A=mean(vals), sd=stdev(vals), p05=vals[int(0.05 * len(vals))],
                p95=vals[int(0.95 * len(vals)) - 1],
                share_p_below_05=sum(r[f"{construct}_p"] < 0.05 for r in recs) / len(recs))
    results["replication_summary"] = summary

    # H3 teaching demonstrations at large n.
    teach_seed = S.derived_seed(seed, "teaching") % (2 ** 31)
    results["h3_teaching"] = [large_n_h3("fomo_only", PARAMS, rt["large_n_per_arm"], teach_seed),
                              large_n_h3("null", config_variant("shared_drivers_off"), rt["large_n_per_arm"],
                                         teach_seed)]

    # Historical 51: separate, unchanged, V1 bootstrap seed derivation for comparability.
    legacy_rows = S.read_rows(LEGACY)
    results["historical_51_separate"] = analyze(legacy_rows, S.derived_seed(121607, "historical_v2"), 5000)
    write_json(out / "statistical_results.json", results)

    write_json(out / "manifest.json", dict(
        data_status=S.GENERATED_V2, disclosure="All records are synthetic classroom simulation output.",
        version=S.VERSION, instrument=S.SCHEMA["version"], batch_id=batch, seed=seed,
        primary_scenario=primary, n_a=n_a, n_b=n_b, complete_response_mode=rt["complete_response_mode"],
        bootstrap_seed=boot, replication_seeds=rt["replication_seeds"], teaching_seed=teach_seed,
        runtime=dict(python=platform.python_version(), mpmath=mpmath.__version__),
        stage_hashes=stages,
        source_sha256={name: digest(ROOT / name) for name in SOURCES},
        historical_input=dict(path="../12_reproducible_simulation/legacy/synthetic_v2_outcomes.csv",
                              sha256=digest(LEGACY)),
        output_sha256={f.name: digest(f) for f in sorted(out.iterdir()) if f.name != "manifest.json"},
    ))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    args = parser.parse_args()
    print(run(args.out))


if __name__ == "__main__":
    main()
