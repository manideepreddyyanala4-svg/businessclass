"""Independent statistics for the FOMO classroom datasets (audit folder 15).

Design rule: this module re-implements every statistic with a stack that differs from the
frozen project analysis (14_classroom_simulation_v2/analysis.py, pure Python + mpmath):

* t / F / normal distributions from SciPy; Welch df from the Satterthwaite formula;
* H3 coefficients from NumPy least squares on the design [1, Z, FOMO] (not the pooled-slope formula);
* bootstrap with NumPy's PCG64 generator (a different RNG from Python's Mersenne Twister);
* statsmodels used as a third, external cross-check where available.

Conventions (fixed before any result was viewed):
* Complete-block scoring: a construct score is the mean of its items only when every item is present.
* B minus A for every contrast. Two-sided p-values. 95% intervals.
* Quartiles: linear interpolation (Hyndman-Fan type 7), identical to Excel QUARTILE.INC.
* Hedges g: pooled SD, exact gamma-function small-sample correction J(df); approximate 95% CI from the
  large-sample variance of d (Hedges & Olkin 1985), scaled by J.
* Cronbach alpha: classical formula; 95% CI by Feldt (1965).
* Fisher exact test: two-sided, scipy (sum of probabilities <= observed table).

All inputs are SYNTHETIC classroom data. Nothing here describes real people.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import special, stats

FOMO = ["FOMO1", "FOMO2", "FOMO3", "FOMO4"]
IBU = ["IBU1", "IBU2", "IBU3"]
CR = ["CR1", "CR2", "CR3", "CR4"]
BLOCKS = {"FOMO": FOMO, "IBU": IBU, "CR": CR}
RATINGS = FOMO + IBU + CR
ITEMS = FOMO + IBU + ["CHECKOUT"] + CR + ["MC1", "MC2"]
CHOICES = {
    "CHECKOUT": ["Continue to simulated checkout", "Leave the offer"],
    "MC1": ["Continued counting down in line with elapsed time",
            "Appeared to restart / show more time than expected", "Cannot tell"],
    "MC2": ["01:00", "05:00", "09:00", "Cannot remember"],
}
MC_TARGET = {"MC1": {"A": CHOICES["MC1"][0], "B": CHOICES["MC1"][1]}, "MC2": {"A": "05:00", "B": "05:00"}}
RATING_DOMAIN = [str(i) for i in range(1, 8)]


# --------------------------------------------------------------------------- loading

def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def derived_seed(seed, *parts) -> int:
    """Independent re-statement of the project's documented seed derivation (JSON -> SHA-256 -> 8 bytes)."""
    key = json.dumps([seed, *parts], separators=(",", ":")).encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "big")


def read_rows(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for it in ITEMS:
            v = r[it]
            if v == "":
                continue
            domain = RATING_DOMAIN if it in RATINGS else CHOICES[it]
            if v not in domain:
                raise ValueError(f"{r.get('synthetic_id')}: {it}={v!r} outside the legal domain")
    return rows


def arm_rows(rows: list[dict], arm: str) -> list[dict]:
    return [r for r in rows if r["assigned_arm"] == arm]


def block_score(row: dict, construct: str) -> float | None:
    vals = [row[i] for i in BLOCKS[construct]]
    if any(v == "" for v in vals):
        return None
    return sum(int(v) for v in vals) / len(vals)


def scores(rows: list[dict], construct: str) -> np.ndarray:
    return np.array([s for r in rows if (s := block_score(r, construct)) is not None], dtype=float)


# --------------------------------------------------------------------------- descriptives

def describe(x: np.ndarray, k_items: int) -> dict:
    n = int(x.size)
    if n == 0:
        return dict(n=0)
    q1, med, q3 = np.quantile(x, [0.25, 0.5, 0.75])  # type 7 = Excel QUARTILE.INC
    return dict(
        n=n, mean=float(x.mean()), sd=float(x.std(ddof=1)) if n > 1 else None,
        median=float(med), q1=float(q1), q3=float(q3), iqr=float(q3 - q1),
        min=float(x.min()), max=float(x.max()),
        skewness=float(stats.skew(x, bias=False)) if n > 2 else None,
        excess_kurtosis=float(stats.kurtosis(x, bias=False)) if n > 3 else None,
        floor_n=int(np.sum(np.isclose(x, 1.0))), ceiling_n=int(np.sum(np.isclose(x, 7.0))),
        distinct_values=int(np.unique(np.round(x * k_items)).size),
    )


def item_frequencies(rows: list[dict], item: str) -> dict:
    domain = RATING_DOMAIN if item in RATINGS else CHOICES[item]
    counts = {v: 0 for v in domain}
    counts["(blank)"] = 0
    for r in rows:
        counts[r[item] if r[item] != "" else "(blank)"] += 1
    return counts


def item_summary(rows: list[dict], item: str) -> dict:
    vals = np.array([int(r[item]) for r in rows if r[item] != ""], dtype=float)
    if vals.size == 0:
        return dict(n=0)
    return dict(n=int(vals.size), missing=len(rows) - int(vals.size), mean=float(vals.mean()),
                sd=float(vals.std(ddof=1)), median=float(np.median(vals)),
                pct_1=float(np.mean(vals == 1)), pct_7=float(np.mean(vals == 7)),
                pct_top2=float(np.mean(vals >= 6)), pct_bottom2=float(np.mean(vals <= 2)))


# --------------------------------------------------------------------------- reliability

def reliability(rows: list[dict], construct: str) -> dict:
    items = BLOCKS[construct]
    mat = np.array([[int(r[i]) for i in items] for r in rows if all(r[i] != "" for i in items)], dtype=float)
    n, k = mat.shape
    total = mat.sum(axis=1)
    item_var = mat.var(axis=0, ddof=1)
    alpha = k / (k - 1) * (1 - item_var.sum() / total.var(ddof=1))
    corr = np.corrcoef(mat, rowvar=False)
    off = corr[np.triu_indices(k, 1)]
    citc = {it: float(np.corrcoef(mat[:, j], total - mat[:, j])[0, 1]) for j, it in enumerate(items)}
    aid = {}
    for j, it in enumerate(items):
        sub = np.delete(mat, j, axis=1)
        aid[it] = float((k - 1) / (k - 2) * (1 - sub.var(axis=0, ddof=1).sum() / sub.sum(axis=1).var(ddof=1))) \
            if k > 2 else None
    df1, df2 = n - 1, (n - 1) * (k - 1)
    feldt = [float(1 - (1 - alpha) * stats.f.ppf(0.975, df1, df2)),
             float(1 - (1 - alpha) * stats.f.ppf(0.025, df1, df2))]
    # standardized alpha from mean inter-item correlation (Spearman-Brown form)
    rbar = float(off.mean())
    return dict(n=int(n), k=int(k), alpha=float(alpha), alpha_ci95_feldt=feldt,
                standardized_alpha=float(k * rbar / (1 + (k - 1) * rbar)), mean_inter_item_r=rbar,
                min_inter_item_r=float(off.min()), max_inter_item_r=float(off.max()),
                inter_item_r={f"{items[i]}-{items[j]}": float(corr[i, j]) for i, j in combinations(range(k), 2)},
                corrected_item_total_r=citc, alpha_if_item_deleted=aid)


# --------------------------------------------------------------------------- contrasts

def hedges_j(df: float) -> float:
    return math.exp(special.gammaln(df / 2) - 0.5 * math.log(df / 2) - special.gammaln((df - 1) / 2))


def welch(a: np.ndarray, b: np.ndarray) -> dict:
    """B minus A Welch contrast, independent implementation (SciPy t distribution)."""
    na, nb = a.size, b.size
    va, vb = a.var(ddof=1), b.var(ddof=1)
    sa, sb = va / na, vb / nb
    se = math.sqrt(sa + sb)
    diff = float(b.mean() - a.mean())
    df = (sa + sb) ** 2 / (sa ** 2 / (na - 1) + sb ** 2 / (nb - 1))
    t = diff / se
    p = float(2 * stats.t.sf(abs(t), df))
    crit = float(stats.t.ppf(0.975, df))
    sp_df = na + nb - 2
    sp = math.sqrt(((na - 1) * va + (nb - 1) * vb) / sp_df)
    d = diff / sp
    J = hedges_j(sp_df)
    g = J * d
    se_d = math.sqrt((na + nb) / (na * nb) + d * d / (2 * (na + nb)))
    scipy_check = stats.ttest_ind(b, a, equal_var=False)
    return dict(n_A=int(na), n_B=int(nb), mean_A=float(a.mean()), mean_B=float(b.mean()),
                sd_A=float(math.sqrt(va)), sd_B=float(math.sqrt(vb)), B_minus_A=diff, se=se,
                ci95=[diff - crit * se, diff + crit * se], t=float(t), df=float(df), p_two_sided=p,
                cohen_d_pooled=float(d), hedges_J=float(J), hedges_g=float(g),
                hedges_g_ci95_approx=[float(g - 1.959963984540054 * J * se_d), float(g + 1.959963984540054 * J * se_d)],
                scipy_ttest_ind_t=float(scipy_check.statistic), scipy_ttest_ind_p=float(scipy_check.pvalue),
                variance_ratio_B_over_A=float(vb / va))


def rank_robustness(a: np.ndarray, b: np.ndarray) -> dict:
    """Robustness check (not in the frozen plan; computed for every outcome regardless of result)."""
    mw = stats.mannwhitneyu(b, a, alternative="two-sided", method="asymptotic", use_continuity=True)
    gt = (b[:, None] > a[None, :]).mean()
    eq = (b[:, None] == a[None, :]).mean()
    bm = stats.brunnermunzel(b, a, alternative="two-sided")
    return dict(mann_whitney_U_B=float(mw.statistic), mann_whitney_p=float(mw.pvalue),
                prob_superiority_B_over_A=float(gt + 0.5 * eq),
                brunner_munzel_W=float(bm.statistic), brunner_munzel_p=float(bm.pvalue))


def wilson(x: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = x / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def checkout_contrast(rows: list[dict]) -> dict:
    cont = CHOICES["CHECKOUT"][0]
    out = {}
    for arm in ("A", "B"):
        avail = [r["CHECKOUT"] for r in arm_rows(rows, arm) if r["CHECKOUT"] != ""]
        out[arm] = dict(continue_n=sum(v == cont for v in avail), available_n=len(avail))
    xa, na = out["A"]["continue_n"], out["A"]["available_n"]
    xb, nb = out["B"]["continue_n"], out["B"]["available_n"]
    table = np.array([[xb, nb - xb], [xa, na - xa]])  # rows: B, A ; cols: continue, leave
    sample_or, p = stats.fisher_exact(table, alternative="two-sided")
    cond = stats.contingency.odds_ratio(table, kind="conditional")
    ci = cond.confidence_interval(0.95)
    pa, pb = xa / na, xb / nb
    la, ua = wilson(xa, na)
    lb, ub = wilson(xb, nb)
    rd = pb - pa
    newcombe = [rd - math.sqrt((pb - lb) ** 2 + (ua - pa) ** 2), rd + math.sqrt((ub - pb) ** 2 + (pa - la) ** 2)]
    return dict(A=dict(out["A"], rate=pa, wilson95=[la, ua]), B=dict(out["B"], rate=pb, wilson95=[lb, ub]),
                risk_difference_B_minus_A=rd, risk_difference_ci95_newcombe=newcombe,
                fisher_exact_p_two_sided=float(p), sample_odds_ratio_B_vs_A=float(sample_or),
                conditional_mle_odds_ratio_B_vs_A=float(cond.statistic),
                conditional_or_ci95=[float(ci.low), float(ci.high)], table_rows_B_A_cols_continue_leave=table.tolist())


# --------------------------------------------------------------------------- H3

def h3_point(fa: np.ndarray, ua: np.ndarray, fb: np.ndarray, ub: np.ndarray) -> dict:
    """a from OLS FOMO ~ 1 + Z; b from OLS IBU ~ 1 + Z + FOMO (NumPy least squares)."""
    z = np.r_[np.zeros(fa.size), np.ones(fb.size)]
    f = np.r_[fa, fb]
    u = np.r_[ua, ub]
    X1 = np.column_stack([np.ones_like(z), z])
    a = np.linalg.lstsq(X1, f, rcond=None)[0][1]
    X2 = np.column_stack([np.ones_like(z), z, f])
    coef = np.linalg.lstsq(X2, u, rcond=None)[0]
    total = np.linalg.lstsq(X1, u, rcond=None)[0][1]
    return dict(a=float(a), b=float(coef[2]), indirect_ab=float(a * coef[2]), c_prime_direct=float(coef[1]),
                c_total=float(total))


def h3(rows: list[dict], draws: int, numpy_seed: int, frozen_seed: int | None = None) -> dict:
    joint = {}
    for arm in ("A", "B"):
        pairs = [(f, u) for r in arm_rows(rows, arm)
                 if (f := block_score(r, "FOMO")) is not None and (u := block_score(r, "IBU")) is not None]
        joint[arm] = np.array(pairs, dtype=float)
    A, B = joint["A"], joint["B"]
    point = h3_point(A[:, 0], A[:, 1], B[:, 0], B[:, 1])
    rng = np.random.Generator(np.random.PCG64(numpy_seed))
    vals = np.empty(draws)
    for d in range(draws):
        ia = rng.integers(0, len(A), len(A))
        ib = rng.integers(0, len(B), len(B))
        vals[d] = h3_point(A[ia, 0], A[ia, 1], B[ib, 0], B[ib, 1])["indirect_ab"]
    res = dict(n_A=int(len(A)), n_B=int(len(B)), point=point, draws=draws, numpy_pcg64_seed=numpy_seed,
               independent_percentile_ci95=[float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))],
               independent_bootstrap_sd=float(vals.std(ddof=1)),
               independent_share_below_zero=float(np.mean(vals < 0)))
    if frozen_seed is not None:
        res["frozen_algorithm_ci95"] = frozen_h3_bootstrap(A, B, frozen_seed, draws)
        res["frozen_seed"] = frozen_seed
    return res


def frozen_h3_bootstrap(A: np.ndarray, B: np.ndarray, seed: int, draws: int) -> list[float]:
    """Replays the frozen plan's own resampling (Python random.choices, statistics.quantiles inclusive)
    to confirm the reported interval. This reuses the original RNG stream by design."""
    import random
    from statistics import quantiles
    a = [tuple(x) for x in A.tolist()]
    b = [tuple(x) for x in B.tolist()]
    rng = random.Random(seed)
    out = []
    for _ in range(draws):
        sa, sb = rng.choices(a, k=len(a)), rng.choices(b, k=len(b))
        cross = ss = 0.0
        means = []
        for arm in (sa, sb):
            mf = sum(f for f, _ in arm) / len(arm)
            mu = sum(u for _, u in arm) / len(arm)
            means.append(mf)
            cross += sum((f - mf) * (u - mu) for f, u in arm)
            ss += sum((f - mf) ** 2 for f, _ in arm)
        if ss:
            out.append((means[1] - means[0]) * cross / ss)
    cuts = quantiles(out, n=40, method="inclusive")
    return [cuts[0], cuts[-1]]


# --------------------------------------------------------------------------- correlations

def fisher_z_ci(r: float, n: int) -> list[float]:
    if n < 4 or abs(r) >= 1:
        return [float("nan"), float("nan")]
    z, se = math.atanh(r), 1 / math.sqrt(n - 3)
    return [math.tanh(z - 1.959963984540054 * se), math.tanh(z + 1.959963984540054 * se)]


def construct_correlations(rows: list[dict]) -> dict:
    out = {}
    for left, right in combinations(BLOCKS, 2):
        pairs = np.array([(x, y) for r in rows if (x := block_score(r, left)) is not None
                          and (y := block_score(r, right)) is not None], dtype=float)
        if len(pairs) < 3:
            continue
        r = float(np.corrcoef(pairs[:, 0], pairs[:, 1])[0, 1])
        rho = float(stats.spearmanr(pairs[:, 0], pairs[:, 1]).statistic)
        out[f"{left}-{right}"] = dict(n=int(len(pairs)), pearson_r=r, pearson_ci95=fisher_z_ci(r, len(pairs)),
                                      spearman_rho=rho)
    return out


def pooled_within_arm_correlations(rows: list[dict]) -> dict:
    """Correlations after centring each construct within arm (removes the arm mean difference)."""
    out = {}
    for left, right in combinations(BLOCKS, 2):
        xs, ys = [], []
        for arm in ("A", "B"):
            pr = np.array([(x, y) for r in arm_rows(rows, arm) if (x := block_score(r, left)) is not None
                           and (y := block_score(r, right)) is not None], dtype=float)
            if len(pr):
                xs.append(pr[:, 0] - pr[:, 0].mean())
                ys.append(pr[:, 1] - pr[:, 1].mean())
        x, y = np.concatenate(xs), np.concatenate(ys)
        r = float(np.sum(x * y) / math.sqrt(np.sum(x * x) * np.sum(y * y)))
        out[f"{left}-{right}"] = dict(n=int(x.size), pooled_within_r=r, ci95=fisher_z_ci(r, x.size - 1))
    return out


# --------------------------------------------------------------------------- checks

def check_items(rows: list[dict]) -> dict:
    out = {}
    for arm in ("A", "B"):
        g = arm_rows(rows, arm)
        res = {}
        for item in ("MC1", "MC2"):
            counts = item_frequencies(g, item)
            avail = len(g) - counts["(blank)"]
            tgt = MC_TARGET[item][arm]
            res[item] = dict(counts=counts, available=avail, target=tgt,
                             target_n=counts[tgt], target_rate=counts[tgt] / avail if avail else None,
                             target_wilson95=list(wilson(counts[tgt], avail)) if avail else None)
        earlier = "09:00" if arm == "A" else "01:00"
        never = "01:00" if arm == "A" else "09:00"
        res["MC2_error_types"] = dict(earlier_displayed_value=res["MC2"]["counts"][earlier],
                                      never_displayed_value=res["MC2"]["counts"][never],
                                      cannot_remember=res["MC2"]["counts"]["Cannot remember"])
        out[arm] = res
    return out


def mixed_patterns(rows: list[dict]) -> dict:
    out = {}
    leave = CHOICES["CHECKOUT"][1]
    cont = CHOICES["CHECKOUT"][0]
    for arm in ("A", "B"):
        g = arm_rows(rows, arm)
        res = dict(high_urge_and_leave=0, high_urge_and_low_credibility=0, low_urge_and_continue=0,
                   low_credibility_and_continue=0, high_fomo_and_low_urge=0, low_fomo_and_high_urge=0)
        for r in g:
            u, f, c = block_score(r, "IBU"), block_score(r, "FOMO"), block_score(r, "CR")
            ch = r["CHECKOUT"]
            if u is not None and ch:
                res["high_urge_and_leave"] += u >= 5 and ch == leave
                res["low_urge_and_continue"] += u <= 3 and ch == cont
            if c is not None and ch:
                res["low_credibility_and_continue"] += c <= 3 and ch == cont
            if u is not None and c is not None:
                res["high_urge_and_low_credibility"] += u >= 5 and c <= 3
            if u is not None and f is not None:
                res["high_fomo_and_low_urge"] += f >= 5 and u <= 3
                res["low_fomo_and_high_urge"] += f <= 3 and u >= 5
        out[arm] = res
    return out


def power_threshold(n_a: int, n_b: int, power: float = 0.80, alpha: float = 0.05) -> float:
    """Smallest |d| with the requested power for a two-sided two-sample t-test (noncentral t, pooled df)."""
    from scipy.optimize import brentq
    df = n_a + n_b - 2
    crit = stats.t.ppf(1 - alpha / 2, df)
    scale = math.sqrt(n_a * n_b / (n_a + n_b))

    def pw(d):
        nc = d * scale
        lower_tail = float(np.nan_to_num(stats.nct.cdf(-crit, df, nc), nan=0.0))
        return float(stats.nct.sf(crit, df, nc)) + lower_tail - power

    return float(brentq(pw, 1e-6, 2.0))


def full_analysis(rows: list[dict], draws: int, numpy_seed: int, frozen_seed: int | None = None) -> dict:
    res = dict(n_records=len(rows), n_A=len(arm_rows(rows, "A")), n_B=len(arm_rows(rows, "B")))
    res["contrasts"] = {}
    res["robustness_rank_tests"] = {}
    for construct in ("IBU", "FOMO", "CR"):
        a, b = scores(arm_rows(rows, "A"), construct), scores(arm_rows(rows, "B"), construct)
        res["contrasts"][construct] = welch(a, b)
        res["robustness_rank_tests"][construct] = rank_robustness(a, b)
    res["H3"] = h3(rows, draws, numpy_seed, frozen_seed)
    res["checkout"] = checkout_contrast(rows)
    res["checks"] = check_items(rows)
    res["mixed_patterns"] = mixed_patterns(rows)
    res["descriptives"] = {}
    res["reliability"] = {}
    res["item_frequencies"] = {}
    res["item_summaries"] = {}
    res["missing_by_item"] = {}
    for arm in ("A", "B", "ALL"):
        g = rows if arm == "ALL" else arm_rows(rows, arm)
        res["descriptives"][arm] = {c: describe(scores(g, c), len(BLOCKS[c])) for c in BLOCKS}
        res["reliability"][arm] = {c: reliability(g, c) for c in BLOCKS}
        res["item_frequencies"][arm] = {it: item_frequencies(g, it) for it in ITEMS}
        res["item_summaries"][arm] = {it: item_summary(g, it) for it in RATINGS}
        res["missing_by_item"][arm] = {it: sum(r[it] == "" for r in g) for it in ITEMS}
        res.setdefault("construct_correlations", {})[arm] = construct_correlations(g)
    res["pooled_within_arm_correlations"] = pooled_within_arm_correlations(rows)
    return res
