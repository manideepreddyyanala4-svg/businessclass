"""Run the frozen classroom batch, or analyze a separate offline fixture."""
import argparse
import json
import platform
import random
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from statistics import mean, quantiles

import mpmath

from analysis import analyze, average, complete_scores
from simulate import (
    CONFIG, GENERATED, ROOT, SCHEMA, derived_seed, generate, read_rows, validate_rows, write_csv,
)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def profiles(seed, count):
    """Stratify each bounded hypothetical input separately and shuffle its strata."""
    rng = random.Random(derived_seed(seed, "latin-hypercube"))
    result = [dict(profile=idx + 1) for idx in range(count)]
    for name, (low, high) in CONFIG["sensitivity"].items():
        strata = list(range(count))
        rng.shuffle(strata)
        for profile, stratum in zip(result, strata):
            profile[name] = round(low + (high - low) * (stratum + rng.random()) / count, 8)
    return result


def apply_profile(profile):
    config = deepcopy(CONFIG)
    for key, value in profile.items():
        if "." in key:
            group, setting = key.split(".")
            config[group][setting] = value
    return config


def trial_metrics(observed, full):
    arms = {}
    for arm in ("A", "B"):
        rows = [row for row in observed if row["assigned_arm"] == arm]
        unmasked = [row for row in full if row["assigned_arm"] == arm]
        scores = {key: complete_scores(rows, key) for key in SCHEMA["constructs"]}
        choice = [row["CHECKOUT"] for row in rows if row["CHECKOUT"]]
        mc1 = [row["MC1"] for row in rows if row["MC1"]]
        mc2 = [row["MC2"] for row in rows if row["MC2"]]
        arms[arm] = dict(
            ibu=average(scores["IBU"]), fomo=average(scores["FOMO"]), cr=average(scores["CR"]),
            ibu_unmasked=mean(complete_scores(unmasked, "IBU")),
            fomo_unmasked=mean(complete_scores(unmasked, "FOMO")),
            ibu_complete=len(scores["IBU"]) / len(rows), fomo_complete=len(scores["FOMO"]) / len(rows),
            checkout=average([c == SCHEMA["items"]["CHECKOUT"]["choices"][0] for c in choice]),
            mc1=average([c == SCHEMA["checks"]["MC1"][arm] for c in mc1]),
            mc2=average([c == SCHEMA["checks"]["MC2"][arm] for c in mc2]),
        )
    a, b = arms["A"], arms["B"]
    contrasts = {key: b[key] - a[key] if a[key] is not None and b[key] is not None else None
                 for key in a}
    for key in ("ibu", "fomo"):
        value = contrasts[key]
        contrasts[f"{key}_masking_shift"] = value - contrasts[f"{key}_unmasked"] if value is not None else None
    return contrasts


def sensitivity(runtime):
    seed = runtime["sensitivity_seed"]
    output = []
    for profile in profiles(seed, runtime["sensitivity_profiles"]):
        config = apply_profile(profile)
        for scenario in CONFIG["scenarios"]:
            trials = []
            for rep in range(runtime["sensitivity_trials"]):
                trial_seed = derived_seed(seed, "trial", profile["profile"], rep)
                obs, full = generate(scenario, trial_seed, runtime["n_per_arm"], config,
                                     profile["earlier_amplitude"], profile["discrepancy_amplitude"])
                trials.append(trial_metrics(obs, full))
            result = dict(data_status="SYNTHETIC_SENSITIVITY_SUMMARY", scenario=scenario, **profile)
            for metric in trials[0]:
                available = [trial[metric] for trial in trials if trial[metric] is not None]
                result[f"delta_{metric}_mean"] = round(mean(available), 8) if available else None
                result[f"delta_{metric}_trials"] = len(available)
                if metric in ("ibu", "fomo"):
                    span = quantiles(available, n=10, method="inclusive") if len(available) > 1 else None
                    result[f"delta_{metric}_p10"] = round(span[0], 8) if span else None
                    result[f"delta_{metric}_p90"] = round(span[-1], 8) if span else None
            output.append(result)
    return output


def plot_scores(reports):
    lines = ["SYNTHETIC CLASSROOM OUTPUT. Each # is one complete score.",
             "Bins include their lower bound and exclude their upper bound. 7 is exact.", ""]
    for report in reports:
        for construct in SCHEMA["constructs"]:
            lines.append(f'{report["scenario"]} | {construct}')
            for interval in range(1, 8):
                bars = {}
                for arm in ("A", "B"):
                    hist = report["arms"][arm]["constructs"][construct]["score_histogram"]
                    bars[arm] = sum(n for key, n in hist.items() if int(float(key)) == interval)
                lines.append(f'{interval}  A {"#" * bars["A"]:<14} B {"#" * bars["B"]}')
            lines.append("")
    return "\n".join(lines)


def run_batch(out):
    if out.exists():
        raise FileExistsError(f"Choose a new output directory: {out}")
    runtime = CONFIG["runtime"]
    rows, reports = [], []
    for scenario in CONFIG["scenarios"]:
        observed, _ = generate(scenario, runtime["sample_seed"], runtime["n_per_arm"])
        validate_rows(observed)
        rows.extend(observed)
        reports.append(analyze(observed, derived_seed(runtime["bootstrap_seed"], scenario),
                               runtime["bootstrap_draws"]))
    validate_rows(rows)
    summaries = sensitivity(runtime)

    out.mkdir(parents=True, exist_ok=False)
    write_csv(out / "synthetic_responses.csv", rows)
    write_csv(out / "sensitivity_summary.csv", summaries)
    # Keep detailed count matrices compact for Git readback.
    (out / "sample_diagnostics.json").write_text(
        '[\n' + ',\n'.join(json.dumps(report, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
                           for report in reports) + '\n]\n', encoding="utf-8", newline="\n"
    )
    (out / "score_histograms.txt").write_text(plot_scores(reports), encoding="utf-8", newline="\n")
    artifact_hashes = {file.name: digest(file) for file in sorted(out.iterdir())}
    inputs = ("questionnaire.json", "parameters.json", "simulate.py", "analysis.py", "study.py",
              "requirements.txt")
    write_json(out / "manifest.json", dict(
        data_status=GENERATED, version=CONFIG["version"], instrument=SCHEMA["version"],
        research_snapshot="135e1aee56869a501aebadcfa1af173114e8718a",
        runtime=dict(python=platform.python_version(), mpmath=mpmath.__version__),
        configuration=runtime, scenarios=list(CONFIG["scenarios"]), sample_rows=len(rows),
        sensitivity_trials=len(summaries) * runtime["sensitivity_trials"],
        source_sha256={name: digest(ROOT / name) for name in inputs},
        output_sha256=artifact_hashes,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("batch", help="regenerate the fixed sample and sensitivity analysis")
    run.add_argument("--out", type=Path, required=True)
    fixture = sub.add_parser("analyze", help="apply frozen scoring to an offline fixture")
    fixture.add_argument("input", type=Path)
    args = parser.parse_args()
    if args.command == "batch":
        run_batch(args.out)
    else:
        rows = read_rows(args.input)
        groups = {}
        for row in rows:
            groups.setdefault(row["scenario"], []).append(row)
        runtime = CONFIG["runtime"]
        print(json.dumps([
            analyze(group, derived_seed(runtime["bootstrap_seed"], name), runtime["bootstrap_draws"])
            for name, group in groups.items()
        ], ensure_ascii=True, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
