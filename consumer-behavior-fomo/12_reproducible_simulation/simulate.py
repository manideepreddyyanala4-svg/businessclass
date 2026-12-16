"""Generate questionnaire-compatible offline fixtures from explicit assumptions."""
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
CONFIG = json.loads((ROOT / "parameters.json").read_text(encoding="utf-8"))
BLOCKS = SCHEMA["constructs"]
ITEMS = tuple(item for page in SCHEMA["pages"][1:] for item in page["ids"])
RATINGS = tuple(item for block in BLOCKS.values() for item in block)
FIELDS = ("data_status", "scenario", "synthetic_id", "assigned_arm", *ITEMS)
GENERATED = "SYNTHETIC_CLASSROOM_SCENARIO"
HISTORICAL = "SYNTHETIC_HISTORICAL_V2"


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


def validate_rows(rows):
    identifiers = set()
    domains = {
        item: tuple(map(str, SCHEMA["ratings"]["choices"])) if item in RATINGS
        else tuple(SCHEMA["items"][item]["choices"])
        for item in ITEMS
    }
    for row in rows:
        if set(row) != set(FIELDS) or row["assigned_arm"] not in ("A", "B"):
            raise ValueError("Invalid offline fixture schema or assignment")
        status, scenario, sid, arm = (row[key] for key in FIELDS[:4])
        if status == GENERATED and scenario in CONFIG["scenarios"]:
            prefix = f"SYN-{scenario}-{arm}-"
        elif status == HISTORICAL and scenario == "historical_v2":
            prefix = f"HIST-V2-{arm}-"
        else:
            raise ValueError("Unknown synthetic provenance")
        suffix = sid.removeprefix(prefix)
        if not sid.startswith(prefix) or not suffix.isascii() or not suffix.isdecimal():
            raise ValueError("Invalid synthetic identifier")
        if sid in identifiers:
            raise ValueError("Duplicate synthetic identifier")
        identifiers.add(sid)
        for item, domain in domains.items():
            if row[item] != "" and row[item] not in domain:
                raise ValueError(f"{sid}: invalid response for {item}: {row[item]!r}")


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("Only the exact offline fixture header is accepted")
        rows = list(reader)
    if not rows:
        raise ValueError("The offline fixture is empty")
    validate_rows(rows)
    return rows


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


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


def generate(scenario, seed, n_per_arm=25, config=CONFIG, earlier_amplitude=1,
             discrepancy_amplitude=1):
    """Return observed rows and internal pre-mask rows, with independent draws within a trial."""
    if not isinstance(n_per_arm, int) or n_per_arm < 1:
        raise ValueError("n_per_arm must be a positive integer")
    settings = config["scenarios"][scenario]
    baseline, ordinal = config["baseline"], config["ordinal"]
    checks, checkout, missing = config["checks"], config["checkout"], config["missing"]
    thresholds = [value * ordinal["threshold_scale"] for value in ordinal["thresholds"]]
    full, observed = [], []
    for arm in ("A", "B"):
        rng = random.Random(derived_seed(seed, "generation", arm))
        in_b = int(arm == "B")
        for index in range(1, n_per_arm + 1):
            attention, value, room_to_spend, style, f_noise, u_noise, c_noise = (
                rng.gauss(0, 1) for _ in range(7)
            )
            p_notice = logistic(checks["notice_intercept"] + checks["notice_attention"] * attention)
            noticed = rng.random() < p_notice
            check_draws = [rng.random() for _ in range(6)]
            urgency = in_b * (0.5 + p_notice) * earlier_amplitude
            discrepancy = in_b * noticed * discrepancy_amplitude
            shifts = {
                key: urgency * settings["earlier"].get(key, 0)
                + discrepancy * settings["discrepancy"].get(key, 0)
                for key in ("FOMO", "IBU", "CR", "CHECKOUT")
            }
            f_deviation = baseline["valuation_fomo"] * value + baseline["deadline_fomo"] * c_noise + (
                baseline["fomo_noise"] * f_noise
            )
            latent = {
                "FOMO": baseline["fomo"] + f_deviation + shifts["FOMO"],
                "IBU": baseline["urge"] + baseline["valuation_urge"] * value
                + baseline["shared_fomo_urge"] * f_noise + baseline["urge_noise"] * u_noise
                + shifts["IBU"],
                "CR": baseline["credibility"] + baseline["credibility_noise"] * c_noise
                + shifts["CR"],
            }
            ratings = {}
            for construct, items in BLOCKS.items():
                for item in items:
                    signal = latent[construct] + ordinal["offsets"][item] + ordinal["style"] * style
                    signal += ordinal["item_noise"] * rng.gauss(0, 1)
                    ratings[item] = str(bisect_right(thresholds, signal) + 1)

            choice_logit = checkout["intercept"] + checkout["urge"] * latent["IBU"]
            choice_logit += checkout["credibility"] * latent["CR"] + checkout["budget"] * room_to_spend
            choice_logit += shifts["CHECKOUT"]
            options = SCHEMA["items"]["CHECKOUT"]["choices"]
            choice = options[0] if rng.random() < logistic(choice_logit) else options[1]
            mc1, mc2 = timer_answers(arm, noticed, attention, check_draws, checks)
            answers = dict(ratings, CHECKOUT=choice, MC1=mc1, MC2=mc2)
            meta = dict(data_status=GENERATED, scenario=scenario,
                        synthetic_id=f"SYN-{scenario}-{arm}-{index:04}", assigned_arm=arm)
            full.append(dict(meta, **{item: answers[item] for item in ITEMS}))

            leaves_after_page2 = rng.random() < missing["late_page_probability"]
            missing_logit = missing["item_logit"] + missing["attention"] * attention
            missing_logit += in_b * (missing["arm_b_extra"] + settings["missing_b_extra"])
            outcome_slope = missing["outcome_logit_slope"] + settings.get("missing_outcome_slope", 0)
            for item in ITEMS:
                logit = missing_logit
                if item in RATINGS:
                    logit += outcome_slope * (int(ratings[item]) - 4)
                if item in ("MC1", "MC2"):
                    logit += missing["check_extra"]
                omitted = rng.random() < logistic(logit)
                if omitted or (leaves_after_page2 and item not in SCHEMA["pages"][1]["ids"]):
                    answers[item] = ""
            observed.append(dict(meta, **{item: answers[item] for item in ITEMS}))
    return observed, full


def categorical_counts(rows, item):
    options = [*SCHEMA["items"][item]["choices"], ""]
    counts = Counter(row[item] for row in rows)
    return dict.fromkeys(options, 0) | dict(counts)
