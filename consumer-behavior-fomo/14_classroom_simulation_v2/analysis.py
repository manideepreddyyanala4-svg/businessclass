"""Frozen analysis plan (verbatim copy of V1 analysis.py; only the import line changed)."""
import math
import random
from itertools import combinations
from statistics import correlation, mean, quantiles, stdev, variance

from mpmath import betainc, workdps

from simulate_v2 import BLOCKS, SCHEMA, categorical_counts, score, validate_rows


def average(values):
    return mean(values) if values else None


def pearson(left, right):
    try:
        return correlation(left, right) if len(left) > 1 else None
    except (ValueError, ZeroDivisionError):
        return None


def t_two_sided(t, df):
    with workdps(32):
        return float(betainc(df / 2, 0.5, 0, df / (df + t * t), regularized=True))


def t_critical(df):
    low, high = 0.0, 16.0
    while t_two_sided(high, df) > 0.05:
        high *= 2
    for _ in range(45):
        mid = (low + high) / 2
        if t_two_sided(mid, df) > 0.05:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def welch(a, b):
    """Report B minus A and exact gamma-ratio pooled Hedges correction."""
    na, nb = len(a), len(b)
    difference = mean(b) - mean(a) if a and b else None
    result = dict(A=dict(n=na, mean=average(a), sd=stdev(a) if na > 1 else None),
                  B=dict(n=nb, mean=average(b), sd=stdev(b) if nb > 1 else None),
                  B_minus_A=difference, ci95=None, t=None, df=None, p_two_sided=None, hedges_g=None)
    if min(na, nb) < 2:
        return dict(result, status="fewer_than_two_complete_scores_in_an_arm")
    va, vb = variance(a), variance(b)
    sa, sb = va / na, vb / nb
    se = math.sqrt(sa + sb)
    if not se:
        return dict(result, status="zero_standard_error")
    df = (sa + sb) ** 2 / (sa * sa / (na - 1) + sb * sb / (nb - 1))
    t = difference / se
    width = t_critical(df) * se
    pooled_df = na + nb - 2
    pooled_sd = math.sqrt(((na - 1) * va + (nb - 1) * vb) / pooled_df)
    correction = math.exp(math.lgamma(pooled_df / 2) - 0.5 * math.log(pooled_df / 2)
                          - math.lgamma((pooled_df - 1) / 2))
    return dict(result, status="estimated", ci95=[difference - width, difference + width],
                t=t, df=df, p_two_sided=t_two_sided(t, df),
                hedges_g=correction * difference / pooled_sd)


def indirect(a, b):
    if not a or not b:
        return None
    cross, sum_squares = 0.0, 0.0
    means = []
    for arm in (a, b):
        avg_fomo = mean(f for f, _ in arm)
        avg_urge = mean(u for _, u in arm)
        means.append(avg_fomo)
        cross += sum((f - avg_fomo) * (u - avg_urge) for f, u in arm)
        sum_squares += sum((f - avg_fomo) ** 2 for f, _ in arm)
    if sum_squares == 0:
        return None
    a_coef = means[1] - means[0]
    b_coef = cross / sum_squares
    return dict(a=a_coef, b=b_coef, product=a_coef * b_coef)


def h3(by_arm, seed, draws):
    joint = {}
    for arm, rows in by_arm.items():
        joint[arm] = [(f, u) for row in rows if (f := score(row, "FOMO")) is not None
                      and (u := score(row, "IBU")) is not None]
    a, b = joint["A"], joint["B"]
    point = indirect(a, b)
    result = dict(n_A=len(a), n_B=len(b), seed=seed, requested_draws=draws, attempted_draws=0,
                  failed_draws=0, ci95=None, estimate=point, status="point_unestimable")
    if point is None:
        return result
    rng = random.Random(seed)
    values = []
    for _ in range(draws):
        result_draw = indirect(rng.choices(a, k=len(a)), rng.choices(b, k=len(b)))
        if result_draw is not None:
            values.append(result_draw["product"])
    result.update(attempted_draws=draws, failed_draws=draws - len(values),
                  status="interval_unestimable")
    if len(values) > 1:
        cuts = quantiles(values, n=40, method="inclusive")
        result.update(ci95=[cuts[0], cuts[-1]], status="estimated")
    return result


def complete_scores(rows, construct):
    return [value for row in rows if (value := score(row, construct)) is not None]


def block_diagnostics(rows, construct):
    items = BLOCKS[construct]
    scores = complete_scores(rows, construct)
    matrix = [tuple(int(row[item]) for item in items) for row in rows
              if all(row[item] != "" for item in items)]
    columns = tuple(zip(*matrix)) if matrix else ((),) * len(items)
    totals = [sum(row) for row in matrix]
    total_variance = variance(totals) if len(totals) > 1 else 0
    alpha = None
    if total_variance:
        alpha = len(items) / (len(items) - 1) * (
            1 - sum(map(variance, columns)) / total_variance
        )
    return dict(
        n=len(scores), missing=len(rows) - len(scores), mean=average(scores),
        sd=stdev(scores) if len(scores) > 1 else None,
        floor_n=scores.count(1), ceiling_n=scores.count(7),
        score_histogram={f"{point / len(items):.6f}": scores.count(point / len(items))
                         for point in range(len(items), 7 * len(items) + 1)},
        alpha=alpha,
        corrected_item_total_r={
            item: pearson(col, [total - value for total, value in zip(totals, col)])
            for item, col in zip(items, columns)
        },
    )


def describe(arm, rows):
    block = {key: block_diagnostics(rows, key) for key in BLOCKS}
    item_counts = {}
    for items in BLOCKS.values():
        for item in items:
            frequency = {label: 0 for label in ("1", "2", "3", "4", "5", "6", "7", "")}
            for row in rows:
                frequency[row[item]] += 1
            item_counts[item] = frequency
    between = {}
    for left, right in combinations(BLOCKS, 2):
        pairs = [(a, b) for row in rows if (a := score(row, left)) is not None
                 and (b := score(row, right)) is not None]
        between[f"{left}_{right}"] = dict(n=len(pairs), pearson_r=pearson(*zip(*pairs))
                                        if pairs else None)
    options = {item: categorical_counts(rows, item) for item in ("CHECKOUT", "MC1", "MC2")}
    categorical = {}
    for item, counts in options.items():
        positive = SCHEMA["items"][item]["choices"][0] if item == "CHECKOUT" else (
            SCHEMA["checks"][item][arm]
        )
        n = len(rows) - counts[""]
        categorical[item] = dict(counts=counts, available=n, target_option=positive,
                                 available_rate=counts[positive] / n if n else None)
    mixed = dict(high_urge_and_leave=0, high_urge_and_low_credibility=0,
                 urge_checkout_joint_n=0, urge_credibility_joint_n=0)
    leave = SCHEMA["items"]["CHECKOUT"]["choices"][1]
    for row in rows:
        urge, credibility = score(row, "IBU"), score(row, "CR")
        if urge is not None and row["CHECKOUT"]:
            mixed["urge_checkout_joint_n"] += 1
            mixed["high_urge_and_leave"] += urge >= 5 and row["CHECKOUT"] == leave
        if urge is not None and credibility is not None:
            mixed["urge_credibility_joint_n"] += 1
            mixed["high_urge_and_low_credibility"] += urge >= 5 and credibility <= 3
    return dict(n=len(rows), constructs=block, item_counts=item_counts,
                between_constructs=between, categorical=categorical, mixed_responses=mixed)


def analyze(rows, seed, draws):
    validate_rows(rows)
    if len({(row["data_status"], row["scenario"]) for row in rows}) != 1:
        raise ValueError("Analyze one nonempty synthetic scenario at a time")
    by_arm = {arm: [row for row in rows if row["assigned_arm"] == arm] for arm in ("A", "B")}
    return dict(
        data_status=rows[0]["data_status"], scenario=rows[0]["scenario"],
        H2_primary_IBU=welch(*(complete_scores(by_arm[arm], "IBU") for arm in ("A", "B"))),
        H1_secondary_FOMO=welch(*(complete_scores(by_arm[arm], "FOMO") for arm in ("A", "B"))),
        H3_exploratory=h3(by_arm, seed, draws),
        arms={arm: describe(arm, group) for arm, group in by_arm.items()},
    )
