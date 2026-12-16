"""Vectorised re-statement of the documented V2 model for large-n expectations and sensitivity scenarios.

* `simulate(draws, in_b, components, prm)` maps arrays of exogenous draws to answers (integer codes) and
  latent traces. It must reproduce independent_generator_check.regenerate() exactly on the stored draws.
* `fresh_draws(n, rng)` creates new exogenous draws from a NumPy Generator (PCG64), i.e. an RNG that
  differs from the project's Python Mersenne Twister. Results are therefore Monte Carlo replications
  of the *documented model*, not replays of the project's streams.

Codes: ratings 1..7; CHECKOUT 1 = continue, 0 = leave; MC1 0 = continued, 1 = restart, 2 = cannot tell;
MC2 0 = 01:00, 1 = 05:00, 2 = 09:00, 3 = cannot remember. SYNTHETIC classroom simulation only.
"""
from __future__ import annotations

import numpy as np

FOMO = ["FOMO1", "FOMO2", "FOMO3", "FOMO4"]
IBU = ["IBU1", "IBU2", "IBU3"]
CR = ["CR1", "CR2", "CR3", "CR4"]
RATINGS = FOMO + IBU + CR
LATENTS = ["attention", "product_appeal", "spending_room", "agreement_style",
           "fomo_residual", "urge_residual", "deadline_belief"]


def logistic(x):
    return 1.0 / (1.0 + np.exp(-x))


def fresh_draws(n: int, rng: np.random.Generator) -> dict:
    d = {k: rng.standard_normal(n) for k in LATENTS}
    d["notice_u"] = rng.random(n)
    d["check_u"] = rng.random((n, 6))
    d["item_noise"] = {it: rng.standard_normal(n) for it in RATINGS}
    d["choice_u"] = rng.random(n)
    d["late_u"] = rng.random(n)
    d["missing_u"] = {it: rng.random(n) for it in RATINGS + ["CHECKOUT", "MC1", "MC2"]}
    return d


def simulate(d: dict, in_b: np.ndarray, components: list[dict], prm: dict,
             mc1_guess_expected_override: dict | None = None) -> dict:
    """Documented equations. `mc1_guess_expected_override` = {'A': p, 'B': p} gives the probability that a
    non-noticing guesser picks option 'Continued counting down' (sensitivity scenario S3); None keeps the
    frozen symmetric rule (pick the arm's expected option with probability mc1_guess_expected)."""
    base, ordn, chk, co = prm["baseline"], prm["ordinal"], prm["checks"], prm["checkout"]
    n = in_b.size
    p_notice = logistic(chk["notice_intercept"] + chk["notice_attention"] * d["attention"])
    noticed = (d["notice_u"] < p_notice).astype(float)
    gates = {"all": np.ones(n), "noticed": noticed, "not_noticed": 1 - noticed,
             "attention_decreasing_offset": 1.5 - p_notice, "attention_increasing_offset": 0.5 + p_notice}
    shift = {k: np.zeros(n) for k in ("FOMO", "IBU", "CR", "CHECKOUT")}
    item_shift = {it: np.zeros(n) for it in RATINGS}
    for comp in components:
        mult = in_b * gates[comp["gate"]] * comp.get("amplitude", 1)
        for k, v in comp.get("shifts", {}).items():
            shift[k] = shift[k] + mult * v
        for it, v in comp.get("item_shifts", {}).items():
            item_shift[it] = item_shift[it] + mult * v
    lat = {
        "FOMO": base["fomo"] + base["valuation_fomo"] * d["product_appeal"]
        + base["deadline_fomo"] * d["deadline_belief"] + base["fomo_noise"] * d["fomo_residual"] + shift["FOMO"],
        "IBU": base["urge"] + base["valuation_urge"] * d["product_appeal"]
        + base["shared_fomo_urge"] * d["fomo_residual"] + base["urge_noise"] * d["urge_residual"] + shift["IBU"],
        "CR": base["credibility"] + base["credibility_noise"] * d["deadline_belief"] + shift["CR"],
    }
    thr = np.array(ordn["thresholds"]) * ordn["threshold_scale"]
    out = {}
    for block, items in (("FOMO", FOMO), ("IBU", IBU), ("CR", CR)):
        for it in items:
            s = (lat[block] + ordn["offsets"][it] + ordn["style"] * d["agreement_style"]
                 + ordn["item_noise"] * d["item_noise"][it] + item_shift[it])
            out[it] = (s[:, None] >= thr[None, :]).sum(axis=1) + 1
    pc = logistic(co["intercept"] + co["urge"] * lat["IBU"] + co["credibility"] * lat["CR"]
                  + co["budget"] * d["spending_room"] + shift["CHECKOUT"])
    out["CHECKOUT"] = (d["choice_u"] < pc).astype(int)
    c1, s1, g1, c2, s2, g2 = (d["check_u"][:, j] for j in range(6))
    is_b = in_b.astype(bool)
    expected = np.where(is_b, 1, 0)          # A expects 'continued' (0); B expects 'restart' (1)
    other = 1 - expected
    if mc1_guess_expected_override is None:
        guess = np.where(g1 < chk["mc1_guess_expected"], expected, other)
    else:  # probability of choosing 'continued' (code 0) when guessing, by arm
        p_cont = np.where(is_b, mc1_guess_expected_override["B"], mc1_guess_expected_override["A"])
        guess = np.where(g1 < p_cont, 0, 1)
    mc1 = np.where((noticed == 1) & (c1 < chk["mc1_success_if_noticed"]), expected,
                   np.where(s1 < chk["mc1_unsure"], 2, guess))
    recall = logistic(chk["recall_intercept"] + chk["recall_attention"] * d["attention"])
    earlier = np.where(is_b, 0, 2)           # B earlier value 01:00 (0); A earlier value 09:00 (2)
    never = np.where(is_b, 2, 0)
    mc2 = np.where(c2 < recall, 1, np.where(s2 < chk["mc2_unsure"], 3, np.where(g2 < chk["guess_earlier"],
                                                                                  earlier, never)))
    out["MC1"], out["MC2"] = mc1, mc2
    out["_trace"] = dict(p_notice=p_notice, noticed=noticed, checkout_probability=pc, **{
        f"latent_{k}": v for k, v in lat.items()}, **{f"shift_{k}": v for k, v in shift.items()})
    return out


def missing_mask(d: dict, out: dict, in_b: np.ndarray, prm: dict) -> dict:
    """Frozen V1 omission layer (used only by sensitivity scenario S1; the primary run switched it off)."""
    m = prm["missing"]
    items = FOMO + IBU + ["CHECKOUT"] + CR + ["MC1", "MC2"]
    page2 = set(FOMO + IBU)
    leaves = d["late_u"] < m["late_page_probability"]
    base_logit = m["item_logit"] + m["attention"] * d["attention"] + in_b * m["arm_b_extra"]
    mask = {}
    for it in items:
        logit = base_logit.copy()
        if it in RATINGS:
            logit = logit + m["outcome_logit_slope"] * (out[it] - 4)
        if it in ("MC1", "MC2"):
            logit = logit + m["check_extra"]
        omitted = d["missing_u"][it] < logistic(logit)
        mask[it] = omitted | (leaves & (it not in page2))
    return mask


CODE_LABELS = {
    "CHECKOUT": {1: "Continue to simulated checkout", 0: "Leave the offer"},
    "MC1": {0: "Continued counting down in line with elapsed time",
            1: "Appeared to restart / show more time than expected", 2: "Cannot tell"},
    "MC2": {0: "01:00", 1: "05:00", 2: "09:00", 3: "Cannot remember"},
}


def to_rows(out: dict, arms: list[str], ids: list[str], mask: dict | None = None) -> list[dict]:
    rows = []
    for i, (arm, sid) in enumerate(zip(arms, ids)):
        r = dict(synthetic_id=sid, assigned_arm=arm)
        for it in FOMO + IBU + ["CHECKOUT"] + CR + ["MC1", "MC2"]:
            v = out[it][i]
            val = str(int(v)) if it in RATINGS else CODE_LABELS[it][int(v)]
            if mask is not None and mask[it][i]:
                val = ""
            r[it] = val
        rows.append(r)
    return rows
