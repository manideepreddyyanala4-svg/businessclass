"""Research figures (static PNG, 200 dpi) and their exact source data (CSV) for the paper and slides.

Palette validated with the dataviz skill's validator: A = #257de0 (slot 1), B = #f47230 (slot 2; contrast
WARN relieved by direct labels); Likert diverging arms #f28482/#dc3b3d/#9e2224 and #6aabf1/#2370cd/#0e3d7e
(ordinal checks pass) with neutral midpoint #d4d4d4. Every figure states in its own subtitle that the data
are synthetic.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from scipy import stats  # noqa: E402

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
PROJECT = AUDIT.parent
V2 = PROJECT / "14_classroom_simulation_v2"
OUTS = AUDIT / "outputs"
FIG = AUDIT / "figures"
FIG.mkdir(exist_ok=True)

A_COL, B_COL = "#257de0", "#f47230"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
EMPH, MUTED = "#257de0", "#9a9a9a"
LIKERT = ["#9e2224", "#dc3b3d", "#f28482", "#d4d4d4", "#6aabf1", "#2370cd", "#0e3d7e"]
plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK, "axes.titlesize": 10,
    "axes.titleweight": "bold", "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "savefig.dpi": 200, "figure.dpi": 100})
SYN_150 = "Synthetic classroom simulation, not real consumers: 150 seeded profiles (75 per condition), scenario kb_mixture."
SYN_51 = "Historical AI-generated fixture (51 records), not real respondents. Completed values are generated replacements."


def load(name):
    return json.loads((OUTS / name).read_text(encoding="utf-8"))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def esc(text):
    return text.replace("$", r"\$")


def header(fig, title, subtitle):
    import textwrap
    w, h = fig.get_size_inches()
    fig.text(0.01, 1 - 0.10 / h, esc(title), ha="left", va="top", fontsize=11.5, fontweight="bold", color=INK)
    wrapped = "\n".join(textwrap.wrap(subtitle, width=int(w * 15.5)))
    fig.text(0.01, 1 - 0.38 / h, esc(wrapped), ha="left", va="top", fontsize=8.5, color=INK2, linespacing=1.3)
    return 1 - (0.62 + 0.17 * wrapped.count("\n")) / h


def save(fig, stem):
    fig.savefig(FIG / f"{stem}.png", facecolor="white")
    plt.close(fig)


def mean_ci(x):
    x = np.asarray(x, float)
    m, se = x.mean(), x.std(ddof=1) / math.sqrt(x.size)
    h = stats.t.ppf(0.975, x.size - 1) * se
    return m, m - h, m + h


# --------------------------------------------------------------- Fig 1 framework
def fig1():
    fig, ax = plt.subplots(figsize=(9.0, 5.2))
    top = header(fig, "Figure 1. Conceptual framework and analysis hierarchy",
                 "Randomized display contrast (bundled timer history) leading to self-reported outcomes. "
                 "Solid arrow = tested B − A contrast; dashed = exploratory association; dotted = alternative "
                 "explanation that can produce the same association.")
    fig.subplots_adjust(left=0.01, right=0.99, top=top - 0.01, bottom=0.01)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#ffffff", ec="#8c8c8c", bold=False, size=8.2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fc=fc, ec=ec, lw=1.1))
        ax.text(x + w / 2, y + h / 2, esc(text), ha="center", va="center", fontsize=size, color=INK,
                fontweight="bold" if bold else "normal", linespacing=1.35)

    def arrow(p, q, style="-", col=INK2, lw=1.3):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=11, lw=lw, color=col, linestyle=style))

    box(1, 25, 28, 22, "Displayed countdown-timer history\n(randomized, between subjects)\n\n"
        "A: 09:00 → 05:00  (consistent)\nB: 01:00 → 05:00  (restarted)\n\n"
        "Same earbuds: NT$999 → NT$699\nClock 14:00 → 14:04 in both", fc="#f4f8fd", ec=A_COL)
    box(41, 41, 22, 11, "Purchase-specific FOMO\nFOMO1–FOMO4 (1–7)\nH1 · secondary", ec="#666666")
    box(76, 25, 23, 16, "Impulse-buying urge\nIBU1–IBU3 (1–7)\nH2 · PRIMARY", fc="#f4f8fd", ec=A_COL, bold=True)
    box(41, 3, 22, 13, "Exploratory outcomes\nDeadline credibility CR1–CR4\nHypothetical checkout", ec="#8c8c8c")
    box(76, 3, 23, 13, "Descriptive checks\nMC1 prompted comparison\nMC2 recall (within arm)", ec="#8c8c8c")
    box(66, 53.5, 33, 7, "Shared drivers (product appeal, response style)\ncan link FOMO and urge with no FOMO → urge path",
        fc="#fafafa", ec="#b0b0b0", size=7.2)
    arrow((29.5, 40), (40.5, 46))
    arrow((29.5, 33), (75.5, 33), lw=1.7, col=INK)
    arrow((63.5, 45), (75.5, 39), style="--")
    arrow((29.5, 28), (40.5, 12))
    ax.add_patch(FancyArrowPatch((70, 53.2), (61, 52.4), arrowstyle="-", lw=1.1, color="#9a9a9a", linestyle=":"))
    ax.add_patch(FancyArrowPatch((88, 53.2), (88, 41.4), arrowstyle="-", lw=1.1, color="#9a9a9a", linestyle=":"))
    ax.text(32, 44.5, "H1", fontsize=8.5, color=INK2)
    ax.text(43, 34.2, "H2: total B − A (Welch)", fontsize=8.5, color=INK)
    ax.text(64.5, 36.0, "H3: a × b\nexploratory;\nnot mediation", fontsize=7.4, color=INK2, linespacing=1.25)
    ax.text(1, 21.5, "One digit changes at least six things:\nC1 earlier urgency · C2 direction of change\n"
            "C3 monotonicity violation · C4 lapsed deadline\nC5 implied history · C6 contrast for 05:00.\n"
            "A is an active scarcity history, not a\nneutral control.", fontsize=7.2, color=INK2, va="top", linespacing=1.3)
    save(fig, "fig01_conceptual_framework")
    write_csv(FIG / "fig01_conceptual_framework_source.csv", [
        dict(element="treatment", text="A 09:00->05:00 vs B 01:00->05:00; NT$999->NT$699; 14:00->14:04"),
        dict(element="H2 primary", text="IBU B-A (Welch)"), dict(element="H1 secondary", text="FOMO B-A (Welch)"),
        dict(element="H3 exploratory", text="a x b, 5,000 stratified bootstrap draws; association only"),
        dict(element="exploratory", text="CR B-A; checkout Fisher exact"),
        dict(element="descriptive", text="MC1 within arm; MC2 within arm")])


# --------------------------------------------------------------- Fig 2 stimulus timeline
def fig2():
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    top = header(fig, "Figure 2. What the two stimulus images depict (both visits shown together in one static image)",
           "Clock advances 4 minutes in both arms. Only the earlier countdown differs (09:00 vs 01:00). "
           "Prices identical: NT$999 → NT$699 (NT$300, 30.0% off).")
    fig.subplots_adjust(left=0.17, right=0.97, top=top - 0.04, bottom=0.2)
    t = lambda hhmm: int(hhmm[:2]) * 60 + int(hhmm[3:])  # noqa: E731
    rows = []
    for y, arm, col, first in ((1, "A", A_COL, "09:00"), (0, "B", B_COL, "01:00")):
        dl1 = t("14:00") + int(first[:2])
        dl2 = t("14:04") + 5
        ax.plot([t("14:00"), dl1], [y + 0.12, y + 0.12], color=col, lw=2, solid_capstyle="round")
        ax.plot([t("14:04"), dl2], [y - 0.12, y - 0.12], color=col, lw=2, solid_capstyle="round", alpha=0.55)
        for x, lab, yy in ((t("14:00"), f"visit 1 shows {first}", y + 0.12), (t("14:04"), "visit 2 shows 05:00", y - 0.12)):
            ax.plot([x], [yy], "o", ms=7, color=col, mec="white", mew=1.5, zorder=3)
            ax.text(x, yy + (0.17 if yy > y else -0.2), lab, ha="left", fontsize=8, color=INK)
        ax.plot([dl1], [y + 0.12], "|", ms=12, color=col, mew=2)
        if arm == "B":
            ax.text(dl1 + 0.12, y + 0.04, f"implied end {dl1 // 60}:{dl1 % 60:02d}", fontsize=7.5, color=INK2, va="center")
        else:
            ax.text(dl1 + 0.08, y + 0.2, f"implied end {dl1 // 60}:{dl1 % 60:02d}", fontsize=7.5, color=INK2)
        ax.plot([dl2], [y - 0.12], "|", ms=12, color=col, mew=2, alpha=0.7)
        if arm == "B":
            ax.text(dl2 - 0.15, y - 0.68, "implied end moves 14:01 → 14:09 (+8 min);\nthe 14:01 deadline lapsed but the offer remains",
                    fontsize=7.5, color=INK2, ha="right")
        else:
            ax.text(dl2 - 0.15, y - 0.4, "implied end stays 14:09 (consistent)", fontsize=7.5, color=INK2, ha="right")
        rows.append(dict(condition=arm, visit1_clock="14:00", visit1_countdown=first,
                         implied_deadline_visit1=f"{dl1 // 60}:{dl1 % 60:02d}", visit2_clock="14:04",
                         visit2_countdown="05:00", implied_deadline_visit2="14:09", elapsed_minutes=4,
                         original_price_NTD=999, offer_price_NTD=699, discount_NTD=300, discount_pct=30.03))
    ax.set_yticks([1, 0], ["A  (09:00 → 05:00)", "B  (01:00 → 05:00)"])
    for lab, col in zip(ax.get_yticklabels(), (A_COL, B_COL)):
        lab.set_color(INK)
    xt = list(range(t("13:59"), t("14:11")))
    ax.set_xticks(xt, [f"{x // 60}:{x % 60:02d}" for x in xt], fontsize=7.5)
    ax.set_xlim(t("13:59"), t("14:10") + 0.5)
    ax.set_ylim(-0.95, 1.6)
    ax.grid(axis="x")
    ax.set_xlabel("Clock time")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "fig02_stimulus_timeline")
    write_csv(FIG / "fig02_stimulus_timeline_source.csv", rows)


# --------------------------------------------------------------- Fig 3 score distributions
def fig3():
    rows = list(csv.DictReader((V2 / "output" / "synthetic_records_150.csv").open(encoding="utf-8")))
    blocks = {"IBU": ["IBU1", "IBU2", "IBU3"], "FOMO": ["FOMO1", "FOMO2", "FOMO3", "FOMO4"],
              "CR": ["CR1", "CR2", "CR3", "CR4"]}
    titles = {"IBU": "Impulse-buying urge (H2, primary)", "FOMO": "Purchase-specific FOMO (H1)",
              "CR": "Deadline credibility (exploratory)"}
    st = load("statistics_150_primary.json")["contrasts"]
    fig, axes = plt.subplots(1, 3, figsize=(8.6, 3.9), sharey=True)
    top = header(fig, "Figure 3. Construct scores by condition: every record, with mean and 95% CI",
           SYN_150)
    fig.subplots_adjust(left=0.07, right=0.99, top=top - 0.05, bottom=0.14, wspace=0.12)
    rng = np.random.default_rng(3)
    src = []
    for ax, c in zip(axes, ("IBU", "FOMO", "CR")):
        for i, (arm, col) in enumerate((("A", A_COL), ("B", B_COL))):
            sc = np.array([np.mean([int(r[it]) for it in blocks[c]]) for r in rows if r["assigned_arm"] == arm])
            x = i + rng.uniform(-0.16, 0.16, sc.size)
            ax.scatter(x, sc, s=14, color=col, alpha=0.45, lw=0, zorder=2)
            m, lo, hi = mean_ci(sc)
            ax.plot([i + 0.3, i + 0.3], [lo, hi], color=INK, lw=2, solid_capstyle="round", zorder=3)
            ax.plot([i + 0.3], [m], "o", ms=7, color=INK, mec="white", mew=1.5, zorder=4)
            ax.text(i + 0.38, m, f"{m:.2f}", va="center", fontsize=8, color=INK)
            for s in sc:
                src.append(dict(construct=c, condition=arm, score=s))
        d = st[c]
        ax.set_title(titles[c], fontsize=9, loc="left")
        ax.text(0.02, 0.015, f"B − A = {d['B_minus_A']:+.3f} [{d['ci95'][0]:+.2f}, {d['ci95'][1]:+.2f}], "
                f"p = {d['p_two_sided']:.3f}", transform=ax.transAxes, fontsize=7.6, color=INK2)
        ax.set_xticks([0, 1], ["A\n09:00→05:00", "B\n01:00→05:00"])
        ax.get_xticklabels()[0].set_color(A_COL)
        ax.get_xticklabels()[1].set_color("#c4561d")
        ax.set_xlim(-0.5, 1.75)
        ax.set_ylim(0.15, 7.4)
        ax.set_yticks(range(1, 8))
        ax.grid(axis="y")
    axes[0].set_ylabel("Score (mean of items, 1–7)")
    save(fig, "fig03_score_distributions_150")
    write_csv(FIG / "fig03_score_distributions_150_source.csv", src)


# --------------------------------------------------------------- Fig 4 forest of scenarios
def fig4():
    comp = load("statistics_150_comparisons.json")
    prim = load("statistics_150_primary.json")
    sens = list(csv.DictReader((OUTS / "sensitivity" / "sensitivity_summary.csv").open(encoding="utf-8")))
    sens_by = {r["scenario"].split()[0]: r for r in sens}
    entries = [("Primary: kb_mixture (predeclared)", "primary", prim["contrasts"])]
    for key, lab in (("null", "Matched: null"), ("carryover_dominant", "Matched: carryover-dominant"),
                     ("distrust_dominant", "Matched: distrust-dominant"),
                     ("kb_mixture_shared_drivers_off", "Matched: shared drivers off")):
        entries.append((lab, "matched", comp[key]["contrasts"]))
    for key, lab in (("S1", "S1 optional items skippable"), ("S2", "S2 ~10% careless responders"),
                     ("S4", "S4 item noise 0.5")):
        r = sens_by[key]
        entries.append((lab, "sensitivity", {c: dict(B_minus_A=float(r[f"{c}_B_minus_A"]),
                                                     ci95=[float(r[f"{c}_ci_low"]), float(r[f"{c}_ci_high"])],
                                                     p_two_sided=float(r[f"{c}_p"])) for c in ("IBU", "FOMO", "CR")}))
    fig, axes = plt.subplots(1, 3, figsize=(9.2, 4.6), sharey=True)
    top = header(fig, "Figure 4. B − A differences (95% Welch CI) under the predeclared scenario, matched scenarios and sensitivity checks",
           SYN_150 + " Same profiles and assignment in every row; only the stated assumption changes.")
    fig.subplots_adjust(left=0.25, right=0.99, top=top - 0.04, bottom=0.12, wspace=0.08)
    ys = np.arange(len(entries))[::-1]
    src = []
    for ax, c, ttl in zip(axes, ("IBU", "FOMO", "CR"), ("Urge (H2, primary)", "FOMO (H1)", "Credibility (exploratory)")):
        ax.axvline(0, color=AXIS, lw=1)
        for y, (lab, kind, res) in zip(ys, entries):
            d = res[c]
            col = EMPH if kind == "primary" else MUTED
            ax.plot(d["ci95"], [y, y], color=col, lw=2, solid_capstyle="round")
            ax.plot([d["B_minus_A"]], [y], "o", ms=6.5 if kind == "primary" else 5.5, color=col, mec="white", mew=1.2)
            if kind == "primary":
                ax.text(d["ci95"][1] + 0.06, y, f"{d['B_minus_A']:+.3f}", ha="left", va="center", fontsize=7.8, color=INK)
            src.append(dict(outcome=c, row=lab, kind=kind, B_minus_A=d["B_minus_A"], ci_low=d["ci95"][0],
                            ci_high=d["ci95"][1], p=d["p_two_sided"]))
        ax.set_title(ttl, fontsize=9, loc="left")
        ax.set_xlim(-1.35, 1.35)
        ax.grid(axis="x")
        ax.set_xlabel("B − A (scale points)")
        ax.axhline(len(entries) - 1.5, color=GRID, lw=0.8)
        ax.axhline(len(entries) - 5.5, color=GRID, lw=0.8)
    axes[0].set_yticks(ys, [e[0] for e in entries], fontsize=8)
    axes[0].tick_params(axis="y", length=0)
    save(fig, "fig04_scenario_forest_plot")
    write_csv(FIG / "fig04_scenario_forest_plot_source.csv", src)


# --------------------------------------------------------------- Fig 5 item-level Likert
def fig5():
    st = load("statistics_150_primary.json")["item_frequencies"]
    items = ["FOMO1", "FOMO2", "FOMO3", "FOMO4", "IBU1", "IBU2", "IBU3", "CR1", "CR2", "CR3", "CR4"]
    fig, ax = plt.subplots(figsize=(8.4, 6.6))
    top = header(fig, "Figure 5. Item-level response distributions by condition (percent of 75 per condition)",
           SYN_150 + " FOMO3 states the cost of waiting.")
    fig.subplots_adjust(left=0.1, right=0.98, top=top - 0.05, bottom=0.1)
    y, ylabels, yt, src = 0, [], [], []
    for it in items[::-1]:
        for arm in ("B", "A"):
            f = st[arm][it]
            vals = np.array([f[str(k)] for k in range(1, 8)], float) / 75 * 100
            left = -vals[:3].sum() - vals[3] / 2
            for k in range(7):
                ax.barh(y, vals[k], left=left, height=0.72, color=LIKERT[k], edgecolor="white", linewidth=1.0)
                if vals[k] >= 15:
                    ax.text(left + vals[k] / 2, y, f"{vals[k]:.0f}", ha="center", va="center", fontsize=6.6,
                            color="#0b0b0b" if k in (2, 3, 4) else "white")
                left += vals[k]
            yt.append(y)
            ylabels.append(f"{it} · {arm}")
            src.append(dict(item=it, condition=arm, **{f"pct_{k + 1}": round(vals[k], 4) for k in range(7)}))
            y += 0.85
        y += 0.55
    ax.set_yticks(yt, ylabels, fontsize=7.4)
    for lab in ax.get_yticklabels():
        lab.set_color(A_COL if lab.get_text().endswith("A") else "#c4561d")
    ax.axvline(0, color=AXIS, lw=0.8)
    ax.set_xlim(-80, 80)
    ax.set_xticks(range(-80, 81, 20), [f"{abs(v)}%" for v in range(-80, 81, 20)])
    ax.set_xlabel("← disagree (1–3)     midpoint 4 centred on 0     agree (5–7) →")
    ax.grid(axis="x")
    ax.tick_params(axis="y", length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in LIKERT]
    ax.legend(handles, ["1 Strongly disagree", "2", "3", "4", "5", "6", "7 Strongly agree"], ncol=7, fontsize=7.2,
              loc="upper center", bbox_to_anchor=(0.5, 1.06), frameon=False, handlelength=1.2, columnspacing=1.0)
    save(fig, "fig05_item_distributions_150")
    write_csv(FIG / "fig05_item_distributions_150_source.csv", src)


# --------------------------------------------------------------- Fig 6 historical completion
def fig6():
    res = json.loads((OUTS / "historical_completion" / "completion_results.json").read_text(encoding="utf-8"))
    cc = res["complete_case"]["contrasts"]
    per = res["donor_knn_same_arm"]["per_completion"]
    per_ao = res["arm_only_sensitivity"]["per_completion"]
    fig, axes = plt.subplots(3, 1, figsize=(8.0, 5.0), sharex=True)
    top = header(fig, "Figure 6. Historical 51: complete-case contrast, legal bounds and 20 + 20 predeclared completions",
           SYN_51)
    fig.subplots_adjust(left=0.2, right=0.98, top=top - 0.04, bottom=0.11, hspace=0.35)
    src = []
    for ax, c, ttl in zip(axes, ("IBU", "FOMO", "CR"), ("Urge", "FOMO", "Credibility")):
        b = res["legal_bounds"][c]
        rows_y = {"complete case (95% CI)": 3, "legal bounds (no assumptions)": 2, "donor completions m = 1–20": 1,
                  "arm-only completions (sensitivity)": 0}
        ax.plot(cc[c]["ci95"], [3, 3], color=INK2, lw=2, solid_capstyle="round")
        ax.plot([cc[c]["B_minus_A"]], [3], "o", ms=6, color=INK, mec="white", mew=1.2)
        ax.plot([b["B_minus_A_min"], b["B_minus_A_max"]], [2, 2], color="#b0b0b0", lw=6, solid_capstyle="butt")
        dv = np.array([p[f"{c}_B_minus_A"] for p in per])
        ax.scatter(dv, np.ones_like(dv) + np.linspace(-0.12, 0.12, dv.size), s=14, color=EMPH, alpha=0.8, lw=0)
        ax.plot([dv[0]], [1], "D", ms=6.5, color="white", mec=INK, mew=1.4, zorder=4)
        av = np.array([p[f"{c}_B_minus_A"] for p in per_ao])
        ax.scatter(av, np.zeros_like(av) + np.linspace(-0.12, 0.12, av.size), s=14, color=MUTED, alpha=0.9, lw=0)
        ax.axvline(0, color=AXIS, lw=1)
        ax.set_yticks(list(rows_y.values()), list(rows_y.keys()), fontsize=7.2)
        ax.set_title(ttl, fontsize=9, loc="left")
        ax.grid(axis="x")
        ax.set_ylim(-0.5, 3.5)
        ax.tick_params(axis="y", length=0)
        src.append(dict(outcome=c, series="complete_case", B_minus_A=cc[c]["B_minus_A"], low=cc[c]["ci95"][0],
                        high=cc[c]["ci95"][1], p=cc[c]["p_two_sided"]))
        src.append(dict(outcome=c, series="legal_bounds", B_minus_A="", low=b["B_minus_A_min"], high=b["B_minus_A_max"], p=""))
        for i, v in enumerate(dv, 1):
            src.append(dict(outcome=c, series=f"donor_m{i:02d}", B_minus_A=v, low="", high="",
                            p=per[i - 1][f"{c}_p_two_sided"]))
        for i, v in enumerate(av, 1):
            src.append(dict(outcome=c, series=f"arm_only_m{i:02d}", B_minus_A=v, low="", high="",
                            p=per_ao[i - 1][f"{c}_p_two_sided"]))
    axes[0].text(0.99, 1.12, "open diamond = display copy m = 1 (predeclared before computing)", transform=axes[0].transAxes,
                 ha="right", fontsize=7.4, color=INK2)
    axes[-1].set_xlabel("B − A (scale points)")
    save(fig, "fig06_historical_completion_spread")
    write_csv(FIG / "fig06_historical_completion_spread_source.csv", src)


# --------------------------------------------------------------- Fig 7 H3 teaching
def fig7():
    ln = load("simulation_claims_and_model_expectations.json")["large_n"]
    prim = load("statistics_150_primary.json")["H3"]["point"]
    panels = [("fomo_only", "B shifts FOMO only (no FOMO → urge path)"),
              ("null_shared_drivers_off", "Null with shared drivers switched off")]
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.2), sharex=True)
    top = header(fig, "Figure 7. Why H3 is not mediation: an 'indirect effect' appears with no causal FOMO → urge path",
           "Synthetic, 200,000 records per arm (independent NumPy PCG64 draws of the documented model). "
           f"Realized 150-record H3: a × b = {prim['indirect_ab']:+.3f}.")
    fig.subplots_adjust(left=0.13, right=0.98, top=top - 0.07, bottom=0.17, wspace=0.55)
    src = []
    for ax, (key, ttl) in zip(axes, panels):
        h = ln[key]["h3"]
        vals = [h["total"], h["indirect"], h["direct"]]
        labs = ["total urge B − A", "'indirect' a × b", "'direct' c′"]
        ys = [2, 1, 0]
        for y, v in zip(ys, vals):
            ax.barh(y, v, height=0.5, color=EMPH if abs(v) > 0.05 else MUTED)
            vv = 0.0 if abs(v) < 0.0005 else v
            ax.text(v + (0.03 if v >= 0 else -0.03), y, f"{vv:+.3f}", va="center", ha="left" if v >= 0 else "right",
                    fontsize=8, color=INK)
        ax.axvline(0, color=AXIS, lw=1)
        ax.set_yticks(ys, labs)
        ax.set_title(ttl, fontsize=9, loc="left")
        ax.set_xlim(-0.9, 0.95)
        ax.grid(axis="x")
        ax.tick_params(axis="y", length=0)
        src.extend(dict(scenario=key, quantity=l_, value=v) for l_, v in zip(labs, vals))
    axes[0].set_xlabel("Scale points")
    axes[1].set_xlabel("Scale points")
    save(fig, "fig07_h3_teaching")
    write_csv(FIG / "fig07_h3_teaching_source.csv", src)


# --------------------------------------------------------------- Fig 8 checks
def fig8():
    ch = load("statistics_150_primary.json")["checks"]
    opts = {"MC1": [("Continued counting down in line with elapsed time", "Continued (target in A)"),
                    ("Appeared to restart / show more time than expected", "Restart / more time (target in B)"),
                    ("Cannot tell", "Cannot tell")],
            "MC2": [("05:00", "05:00 (correct in both)"), ("09:00", "09:00 (shown in A only)"),
                    ("01:00", "01:00 (shown in B only)"), ("Cannot remember", "Cannot remember")]}
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4))
    top = header(fig, "Figure 8. Prompted comparison (MC1) and recall (MC2), within condition",
           SYN_150 + " MC1 targets require different operations in A and B: compare within arm only.")
    fig.subplots_adjust(left=0.22, right=0.98, top=top - 0.07, bottom=0.16, wspace=0.75)
    src = []
    for ax, item in zip(axes, ("MC1", "MC2")):
        labels = opts[item]
        ys = np.arange(len(labels))[::-1]
        for y, (opt, lab) in zip(ys, labels):
            for arm, col, dy in (("A", A_COL, 0.12), ("B", B_COL, -0.12)):
                n = ch[arm][item]["counts"][opt]
                pct = n / ch[arm][item]["available"] * 100
                ax.plot([0, pct], [y + dy, y + dy], color=GRID, lw=1)
                ax.plot([pct], [y + dy], "o", ms=7, color=col, mec="white", mew=1.2)
                ax.text(pct + 2, y + dy, f"{arm} {n}", va="center", fontsize=7.4, color=INK)
                src.append(dict(item=item, option=opt, condition=arm, count=n, percent=pct))
        ax.set_yticks(ys, [l_ for _, l_ in labels], fontsize=7.6)
        ax.set_xlim(0, 100)
        ax.set_xlabel("Percent of condition (n = 75)")
        ax.set_title(item, fontsize=9, loc="left")
        ax.grid(axis="x")
        ax.tick_params(axis="y", length=0)
    save(fig, "fig08_comprehension_recall")
    write_csv(FIG / "fig08_comprehension_recall_source.csv", src)


# --------------------------------------------------------------- Fig 9 replication
def fig9():
    rep = list(csv.DictReader((V2 / "output" / "replication_contrasts.csv").open(encoding="utf-8")))
    comp = load("statistics_150_comparisons.json")
    prim = load("statistics_150_primary.json")["contrasts"]
    realized = {"kb_mixture": prim, **{k: comp[k]["contrasts"] for k in ("null", "carryover_dominant", "distrust_dominant")}}
    scen = [("kb_mixture", "kb_mixture\n(primary)"), ("null", "null"), ("carryover_dominant", "carryover-\ndominant"),
            ("distrust_dominant", "distrust-\ndominant")]
    fig, axes = plt.subplots(3, 4, figsize=(9.0, 5.6), sharex=True, sharey=True)
    top = header(fig, "Figure 9. How much one 75/75 sample varies: B − A in 200 fresh synthetic samples per scenario",
           "Synthetic replication (200 seeds per scenario, stored in folder 14). Line = this study's matched 150-record value; "
           "share = replicates with Welch p < .05.")
    fig.subplots_adjust(left=0.08, right=0.99, top=top - 0.05, bottom=0.09, hspace=0.35, wspace=0.08)
    bins = np.linspace(-1.4, 1.6, 31)
    src = []
    for i, c in enumerate(("IBU", "FOMO", "CR")):
        for j, (key, lab) in enumerate(scen):
            ax = axes[i, j]
            vals = np.array([float(r[f"{c}_B_minus_A"]) for r in rep if r["scenario"] == key])
            ps = np.array([float(r[f"{c}_p"]) for r in rep if r["scenario"] == key])
            ax.hist(vals, bins=bins, color="#b9b9b9", edgecolor="white", linewidth=0.8)
            ax.axvline(0, color=AXIS, lw=0.9)
            ax.axvline(realized[key][c]["B_minus_A"], color=EMPH, lw=2)
            rv = realized[key][c]["B_minus_A"]
            ax.text(0.97 if rv < 0 else 0.03, 0.9, f"p<.05: {np.mean(ps < .05) * 100:.0f}%", transform=ax.transAxes,
                    fontsize=7.2, color=INK2, ha="right" if rv < 0 else "left")
            if i == 0:
                ax.set_title(lab, fontsize=8.5, loc="left")
            if j == 0:
                ax.set_ylabel({"IBU": "Urge", "FOMO": "FOMO", "CR": "Credibility"}[c])
            ax.grid(axis="y")
            for v, p in zip(vals, ps):
                src.append(dict(outcome=c, scenario=key, B_minus_A=v, p=p))
    for ax in axes[-1]:
        ax.set_xlabel("B − A")
    save(fig, "fig09_replication_distributions")
    write_csv(FIG / "fig09_replication_distributions_source.csv", src)


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9):
        f()
        print("done", f.__name__)
