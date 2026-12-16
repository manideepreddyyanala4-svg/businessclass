"""V2 classroom generator: frozen hypothetical profiles -> seeded assignment -> gated scenario outcomes.

Every record produced here is SYNTHETIC. Nothing is fitted to, or validated against, human responses.

Architecture (see methodology.md):
  1. sample_profile()   draws every exogenous random quantity for one hypothetical profile from its
                        own stream. Profiles are written to disk before any outcome is computed.
  2. assign()           seeded permutation -> exactly n_a profiles in A and n_b in B.
  3. outcomes()         deterministic function of (profile, arm, scenario, config). It reproduces the
                        V1 equations exactly; V1 'earlier'/'discrepancy' are expressed as gated components.
  4. v1_compat_rows()   V1 per-arm streams fed through the same outcomes() -> must reproduce the archived
                        V1 example byte-for-byte (regression test of the shared arithmetic).
"""
import csv
import hashlib
import json
import math
import random
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "questionnaire.json").read_text(encoding="utf-8"))
BLOCKS = SCHEMA["constructs"]
ITEMS = tuple(item for page in SCHEMA["pages"][1:] for item in page["ids"])
RATINGS = tuple(item for block in BLOCKS.values() for item in block)
VERSION = "classroom-scenarios-2"
GENERATED_V2 = "SYNTHETIC_CLASSROOM_SIMULATION_V2"
GENERATED_V1 = "SYNTHETIC_CLASSROOM_SCENARIO"
HISTORICAL = "SYNTHETIC_HISTORICAL_V2"
RESERVED_SEEDS = (121605, 121606, 121607)
V1_FIELDS = ("data_status", "scenario", "synthetic_id", "assigned_arm", *ITEMS)
V2_FIELDS = ("data_status", "batch_id", "scenario", "synthetic_id", "profile_id", "assigned_arm", *ITEMS)
GATES = ("all", "noticed", "not_noticed", "attention_increasing_offset", "attention_decreasing_offset")
LATENT_NAMES = ("attention", "product_appeal", "spending_room", "agreement_style",
                "fomo_residual", "urge_residual", "deadline_belief")


def derived_seed(seed, *parts):
    key = json.dumps([seed, *parts], separators=(",", ":")).encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "big")


def logistic(value):
    if value >= 0:
        return 1 / (1 + math.exp(-value))
    odds = math.exp(value)
    return odds / (1 + odds)


def score(row, construct):
    values = [row[item] for item in BLOCKS[construct]]
    if any(value == "" for value in values):
        return None
    return mean(map(int, values))


def categorical_counts(rows, item):
    options = [*SCHEMA["items"][item]["choices"], ""]
    counts = Counter(row[item] for row in rows)
    return dict.fromkeys(options, 0) | dict(counts)


# ---------------------------------------------------------------- profiles

def _draw_v1_order(rng):
    """Consume random numbers in exactly the V1 per-record order."""
    latent = dict(zip(LATENT_NAMES, (rng.gauss(0, 1) for _ in range(7))))
    profile = dict(latent)
    profile["notice_u"] = rng.random()
    profile["check_u"] = [rng.random() for _ in range(6)]
    profile["item_noise"] = {item: rng.gauss(0, 1) for item in RATINGS}
    profile["choice_u"] = rng.random()
    profile["late_u"] = rng.random()
    profile["missing_u"] = {item: rng.random() for item in ITEMS}
    return profile


def sample_profile(seed, batch_id, index):
    if seed in RESERVED_SEEDS:
        raise ValueError(f"Seed {seed} is reserved for the archived V1 package")
    profile = _draw_v1_order(random.Random(derived_seed(seed, VERSION, batch_id, "profile", index)))
    # New quantities come from a separate stream so the V1 draw order is never disturbed.
    extra = random.Random(derived_seed(seed, VERSION, batch_id, "extra", index))
    profile["deal_appeal"] = extra.gauss(0, 1)
    profile["profile_id"] = f"PROF-{batch_id}-{index:04}"
    return profile


def assign(seed, batch_id, profile_ids, n_a, n_b):
    if n_a + n_b != len(profile_ids):
        raise ValueError("Arm counts must sum to the number of profiles")
    order = list(profile_ids)
    random.Random(derived_seed(seed, VERSION, batch_id, "assignment")).shuffle(order)
    arm_a = set(order[:n_a])
    return {pid: ("A" if pid in arm_a else "B") for pid in profile_ids}


# ---------------------------------------------------------------- scenarios

def v1_to_components(settings):
    """Re-express a V1 scenario (earlier/discrepancy dicts) as gated components."""
    return dict(
        description=settings.get("description", ""),
        components=[
            dict(name="v1_earlier", gate="attention_increasing_offset", shifts=dict(settings["earlier"])),
            dict(name="v1_discrepancy", gate="noticed", shifts=dict(settings["discrepancy"])),
        ],
        missing_b_extra=settings.get("missing_b_extra", 0),
        missing_outcome_slope=settings.get("missing_outcome_slope", 0),
    )


def gate_multiplier(gate, in_b, p_notice, noticed, amplitude=1):
    # Operation order mirrors V1: in_b * (0.5 + p) * amplitude and in_b * noticed * amplitude.
    if gate == "all":
        return in_b * 1 * amplitude
    if gate == "noticed":
        return in_b * noticed * amplitude
    if gate == "not_noticed":
        return in_b * (1 - noticed) * amplitude
    if gate == "attention_increasing_offset":
        return in_b * (0.5 + p_notice) * amplitude
    if gate == "attention_decreasing_offset":
        return in_b * (1.5 - p_notice) * amplitude
    raise ValueError(f"Unknown gate {gate!r}; allowed: {GATES}")


def validate_scenario(scenario):
    for component in scenario["components"]:
        if component["gate"] not in GATES:
            raise ValueError(f"Unknown gate {component['gate']!r}")
        for key in component.get("shifts", {}):
            if key not in ("FOMO", "IBU", "CR", "CHECKOUT"):
                raise ValueError(f"Unknown shift target {key!r}")
        for item in component.get("item_shifts", {}):
            if item not in RATINGS:
                raise ValueError(f"Unknown item shift target {item!r}")


# ---------------------------------------------------------------- outcomes

def timer_answers(arm, noticed, attention, draws, config):
    correct1, unsure1, guess1, correct2, unsure2, guess2 = draws
    expected = SCHEMA["checks"]["MC1"][arm]
    a, b, uncertain = SCHEMA["items"]["MC1"]["choices"]
    other = b if arm == "A" else a
    if noticed and correct1 < config["mc1_success_if_noticed"]:
        mc1 = expected
    elif unsure1 < config["mc1_unsure"]:
        mc1 = uncertain
    else:
        mc1 = expected if guess1 < config["mc1_guess_expected"] else other
    truth = SCHEMA["checks"]["MC2"][arm]
    wrong = "09:00" if arm == "A" else "01:00"
    other_wrong = "01:00" if arm == "A" else "09:00"
    probability = logistic(config["recall_intercept"] + config["recall_attention"] * attention)
    if correct2 < probability:
        mc2 = truth
    elif unsure2 < config["mc2_unsure"]:
        mc2 = "Cannot remember"
    else:
        mc2 = wrong if guess2 < config["guess_earlier"] else other_wrong
    return mc1, mc2


def outcomes(profile, arm, scenario, config, complete_response_mode=False,
             earlier_amplitude=1, discrepancy_amplitude=1):
    """Return (observed_answers, pre_mask_answers, trace) for one profile in one arm."""
    baseline, ordinal = config["baseline"], config["ordinal"]
    checks, checkout, missing = config["checks"], config["checkout"], config["missing"]
    thresholds = [value * ordinal["threshold_scale"] for value in ordinal["thresholds"]]
    in_b = int(arm == "B")
    attention, value = profile["attention"], profile["product_appeal"]
    room_to_spend, style = profile["spending_room"], profile["agreement_style"]
    f_noise, u_noise, c_noise = profile["fomo_residual"], profile["urge_residual"], profile["deadline_belief"]
    p_notice = logistic(checks["notice_intercept"] + checks["notice_attention"] * attention)
    noticed = profile["notice_u"] < p_notice

    shifts = {key: 0 for key in ("FOMO", "IBU", "CR", "CHECKOUT")}
    item_shifts = {}
    first = True
    for component in scenario["components"]:
        amplitude = component.get("amplitude", 1)
        if component["name"] == "v1_earlier":
            amplitude = earlier_amplitude
        elif component["name"] == "v1_discrepancy":
            amplitude = discrepancy_amplitude
        multiplier = gate_multiplier(component["gate"], in_b, p_notice, noticed, amplitude)
        for key in shifts:
            term = multiplier * component.get("shifts", {}).get(key, 0)
            shifts[key] = term if first else shifts[key] + term
        for item, delta in component.get("item_shifts", {}).items():
            item_shifts[item] = item_shifts.get(item, 0) + multiplier * delta
        first = False

    f_deviation = baseline["valuation_fomo"] * value + baseline["deadline_fomo"] * c_noise + (
        baseline["fomo_noise"] * f_noise
    )
    if baseline.get("deal_fomo", 0):
        f_deviation += baseline["deal_fomo"] * profile["deal_appeal"]
    latent = {
        "FOMO": baseline["fomo"] + f_deviation + shifts["FOMO"],
        "IBU": baseline["urge"] + baseline["valuation_urge"] * value
        + baseline["shared_fomo_urge"] * f_noise + baseline["urge_noise"] * u_noise
        + shifts["IBU"],
        "CR": baseline["credibility"] + baseline["credibility_noise"] * c_noise + shifts["CR"],
    }
    ratings = {}
    for construct, items in BLOCKS.items():
        for item in items:
            signal = latent[construct] + ordinal["offsets"][item] + ordinal["style"] * style
            signal += ordinal["item_noise"] * profile["item_noise"][item]
            if item in item_shifts:
                signal += item_shifts[item]
            ratings[item] = str(bisect_right(thresholds, signal) + 1)

    choice_logit = checkout["intercept"] + checkout["urge"] * latent["IBU"]
    choice_logit += checkout["credibility"] * latent["CR"] + checkout["budget"] * room_to_spend
    choice_logit += shifts["CHECKOUT"]
    options = SCHEMA["items"]["CHECKOUT"]["choices"]
    choice = options[0] if profile["choice_u"] < logistic(choice_logit) else options[1]
    mc1, mc2 = timer_answers(arm, noticed, attention, profile["check_u"], checks)
    full = dict(ratings, CHECKOUT=choice, MC1=mc1, MC2=mc2)
    observed = dict(full)

    leaves_after_page2 = profile["late_u"] < missing["late_page_probability"]
    missing_logit = missing["item_logit"] + missing["attention"] * attention
    missing_logit += in_b * (missing["arm_b_extra"] + scenario.get("missing_b_extra", 0))
    outcome_slope = missing["outcome_logit_slope"] + scenario.get("missing_outcome_slope", 0)
    for item in ITEMS:
        logit = missing_logit
        if item in RATINGS:
            logit += outcome_slope * (int(ratings[item]) - 4)
        if item in ("MC1", "MC2"):
            logit += missing["check_extra"]
        omitted = profile["missing_u"][item] < logistic(logit)
        if not complete_response_mode and (
                omitted or (leaves_after_page2 and item not in SCHEMA["pages"][1]["ids"])):
            observed[item] = ""
    trace = dict(p_notice=p_notice, compares_panels=noticed, latent_fomo=latent["FOMO"],
                 latent_urge=latent["IBU"], latent_credibility=latent["CR"],
                 checkout_probability=logistic(choice_logit), **{f"shift_{k}": v for k, v in shifts.items()})
    return observed, full, trace


# ---------------------------------------------------------------- batches

def generate_batch(seed, batch_id, scenario_name, scenario, config, n_a, n_b,
                   complete_response_mode=True, profiles=None, assignment=None):
    validate_scenario(scenario)
    if profiles is None:
        profiles = [sample_profile(seed, batch_id, index) for index in range(1, n_a + n_b + 1)]
    if assignment is None:
        assignment = assign(seed, batch_id, [p["profile_id"] for p in profiles], n_a, n_b)
    observed, full, traces = [], [], []
    for index, profile in enumerate(profiles, start=1):
        arm = assignment[profile["profile_id"]]
        obs, pre, trace = outcomes(profile, arm, scenario, config, complete_response_mode)
        meta = dict(data_status=GENERATED_V2, batch_id=batch_id, scenario=scenario_name,
                    synthetic_id=f"SYN-{batch_id}-{scenario_name}-{arm}-{index:04}",
                    profile_id=profile["profile_id"], assigned_arm=arm)
        observed.append(dict(meta, **{item: obs[item] for item in ITEMS}))
        full.append(dict(meta, **{item: pre[item] for item in ITEMS}))
        traces.append(dict(profile_id=profile["profile_id"], assigned_arm=arm, **trace))
    return observed, full, traces, profiles, assignment


def v1_compat_rows(scenario_name, v1_config, seed, n_per_arm, earlier_amplitude=1, discrepancy_amplitude=1):
    """V1 streams through the V2 outcome function; must equal V1 simulate.generate() output."""
    scenario = v1_to_components(v1_config["scenarios"][scenario_name])
    observed, full = [], []
    for arm in ("A", "B"):
        rng = random.Random(derived_seed(seed, "generation", arm))
        for index in range(1, n_per_arm + 1):
            profile = _draw_v1_order(rng)
            obs, pre, _ = outcomes(profile, arm, scenario, v1_config, False,
                                   earlier_amplitude, discrepancy_amplitude)
            meta = dict(data_status=GENERATED_V1, scenario=scenario_name,
                        synthetic_id=f"SYN-{scenario_name}-{arm}-{index:04}", assigned_arm=arm)
            observed.append(dict(meta, **{item: obs[item] for item in ITEMS}))
            full.append(dict(meta, **{item: pre[item] for item in ITEMS}))
    return observed, full


# ---------------------------------------------------------------- validation and I/O

def validate_rows(rows):
    identifiers = set()
    rating_domain = tuple(map(str, SCHEMA["ratings"]["choices"]))
    domains = {item: rating_domain if item in RATINGS else tuple(SCHEMA["items"][item]["choices"])
               for item in ITEMS}
    for row in rows:
        status = row.get("data_status")
        if status == GENERATED_V2:
            if tuple(row) != V2_FIELDS:
                raise ValueError("Invalid V2 field order")
            prefix = f"SYN-{row['batch_id']}-{row['scenario']}-{row['assigned_arm']}-"
        elif status == HISTORICAL:
            if tuple(row) != V1_FIELDS or row["scenario"] != "historical_v2":
                raise ValueError("Invalid historical fixture schema")
            prefix = f"HIST-V2-{row['assigned_arm']}-"
        else:
            raise ValueError(f"Unknown synthetic provenance {status!r}")
        if row["assigned_arm"] not in ("A", "B"):
            raise ValueError("Invalid assignment")
        sid = row["synthetic_id"]
        suffix = sid.removeprefix(prefix)
        if not sid.startswith(prefix) or not suffix.isascii() or not suffix.isdecimal():
            raise ValueError(f"Invalid synthetic identifier {sid!r}")
        if sid in identifiers:
            raise ValueError(f"Duplicate synthetic identifier {sid!r}")
        identifiers.add(sid)
        for item, domain in domains.items():
            if row[item] != "" and row[item] not in domain:
                raise ValueError(f"{sid}: invalid response for {item}: {row[item]!r}")


def read_rows(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError("Empty fixture")
    validate_rows(rows)
    return rows


def write_csv(path, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def h3_decomposition(rows):
    """Large-n point decomposition (no bootstrap). Same estimand as analysis.indirect():
    a = B-A FOMO mean, b = pooled within-arm slope of IBU on FOMO; direct = total IBU B-A - a*b."""
    from math import fsum, sqrt
    by = {arm: [(score(r, "FOMO"), score(r, "IBU")) for r in rows if r["assigned_arm"] == arm] for arm in ("A", "B")}
    stats = {}
    cross = ss = 0.0
    for arm, pairs in by.items():
        n = len(pairs)
        mf = fsum(f for f, _ in pairs) / n
        mu = fsum(u for _, u in pairs) / n
        vu = fsum((u - mu) ** 2 for _, u in pairs) / (n - 1)
        vf = fsum((f - mf) ** 2 for f, _ in pairs) / (n - 1)
        cxy = fsum((f - mf) * (u - mu) for f, u in pairs)
        cross += cxy
        ss += fsum((f - mf) ** 2 for f, _ in pairs)
        stats[arm] = dict(n=n, mf=mf, mu=mu, vu=vu, corr=cxy / ((n - 1) * sqrt(vf * vu)))
    a = stats["B"]["mf"] - stats["A"]["mf"]
    b = cross / ss
    total = stats["B"]["mu"] - stats["A"]["mu"]
    se_total = sqrt(stats["A"]["vu"] / stats["A"]["n"] + stats["B"]["vu"] / stats["B"]["n"])
    return dict(a_fomo_B_minus_A=a, b_within_slope=b, indirect_a_times_b=a * b, total_IBU_B_minus_A=total,
                total_se=se_total, direct=total - a * b,
                within_arm_corr_FOMO_IBU=dict(A=stats["A"]["corr"], B=stats["B"]["corr"]))
