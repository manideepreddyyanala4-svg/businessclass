# Methodology: V2 classroom simulation (150 new synthetic profiles)

## 1. Purpose and claim boundary

A transparent, reproducible classroom exercise. It shows what the frozen analysis plan returns when 150 hypothetical profiles answer the archived questionnaire under **stated** assumptions drawn from the project knowledge base ([13_independent_scientific_review](../13_independent_scientific_review/README.md)).

| Supported claim | Unsupported claim |
|---|---|
| "Under scenario S, the frozen analysis of these 150 synthetic records gives X." | "Students or consumers respond like this." |
| "Different mechanisms can produce the same or opposite summaries from identical profiles." | "B readers detected manipulation." |
| "H3 can be non-zero without mediation." | "CHECKOUT is a purchase or conversion rate." |

## 2. Choosing the approach: direct language-model answers versus the seeded generator

| | Direct LLM responses | Seeded generator (used) |
|---|---|---|
| How it works | An AI writes 150 answer sets "as" imagined shoppers | Random profile values pass through explicit equations to ordinal answers |
| Strengths | Rich narrative; may forecast the *direction* of some survey effects (Hewitt et al.: r = 0.85 with 476 real effects) | Reproducible to the byte; every assumption is a named parameter; scenarios can be swapped on identical profiles |
| Weaknesses | Not reproducible; the treatment is confounded with covariates the model infers from the prompt (Gui & Toubia); variance and regression structure distorted (Bisbee et al. 2024); effect sizes overestimated (Hewitt et al.); hidden assumptions cannot be audited | Psychology reduced to signs and sizes of stipulated shifts; equal loadings and common thresholds; no process-level cognition |
| Human accuracy for this instrument | Unknown | Unknown |

**Decision: the seeded generator.** For a teaching exercise, the decisive property is that the assumptions can be inspected, varied and reproduced. Neither approach thinks like a human. Plausible-looking answers are not evidence of human accuracy.

## 3. Hypothetical profiles

Each profile is a set of independent standard-normal values drawn from its own SHA-256-derived stream (`seed 20261217`, batch `V2B1`, index 1–150). Profiles are written to `output/profiles_full_draws.csv` **before** assignment and before any outcome is computed.

| Profile value | Knowledge-base concept it stands in for | Where it acts |
|---|---|---|
| attention to page details | Selective attention; comparing panels (KB perception file) | Probability of comparing the two visits; recall; MC checks |
| product appeal | Acquisition utility / product need (Thaler; Brochado & Shynkarenko) | FOMO (0.40) and urge (0.68) |
| spending room | Affordability, competing uses of money (Frederick et al.; Plantinga et al.) | Checkout only (baseline assumption; one of several possible paths) |
| agreement tendency | Acquiescence with all-positive keys (Saris et al.) | Every rating item (0.25) |
| loss-concern reactivity | Individual variation in anticipated-loss affect | FOMO (0.72) and urge (0.24) |
| temptation reactivity | Trait impulse-buying tendency (Beatty & Ferrell) | Urge (0.62) |
| baseline trust in deadlines | Prior persuasion knowledge / skepticism (Darke & Ritchie; Friestad & Wright) | Credibility (0.75) and FOMO (0.22) |
| deal appeal | Transaction utility (Thaler) | **Inactive** (weight 0, inherited baseline); kept for sensitivity |
| response-moment variability | Item-level noise, check uniforms, choice uniform | Item ratings, MC1/MC2, checkout |

Readable labels ("higher than average" for z > 0.67 and "lower" for z < −0.67, each about a quarter of profiles in expectation) are summaries of numbers, not personalities. Profiles have no names, demographics, histories or private thoughts. Demographic and screening fields are deliberately **not** simulated, because inventing them would fabricate participant information. Previous experience is represented only through baseline trust in deadlines. This is a documented simplification.

## 4. Assignment

A seeded permutation of the 150 profile IDs: the first 75 go to A (09:00 → 05:00), the remaining 75 to B (01:00 → 05:00). Same product, prices (NT$999 → NT$699), clock times (14:00 / 14:04) and current 05:00 in both arms, as in the archived instrument copied unchanged into `questionnaire.json`.

## 5. Outcome model

The outcome equations are V1's (`12_reproducible_simulation`), proven identical by test A8.1, with one structural change: **B-arm effects are gated components**. Every number is a stipulation.

- Latent FOMO = −0.05 + 0.40·appeal + 0.22·trust + 0.72·loss-reactivity + B shifts.
- Latent urge = −0.28 + 0.68·appeal + 0.24·loss-reactivity + 0.62·temptation + B shifts.
- Latent credibility = 0.20 + 0.75·trust + B shifts.
- Item signal = construct + item offset + 0.25·agreement + 0.8·item noise (+ item shift). Six fixed thresholds (−1.55 … 1.55) map the signal to categories 1–7.
- Checkout: logistic(−0.65 + 0.72·urge + 0.24·credibility + 0.72·spending room + B shift).
- Comparison of the two visits: logistic(0.35 + 1.1·attention). MC1/MC2 follow V1's check model.
- Complete-response mode: omission draws are consumed but never applied. **Zero missingness is an assumption.**

### Primary scenario `kb_mixture` (predeclared; [PREDECLARATION.md](PREDECLARATION.md))

| Component (KB label) | Gate (B only) | Shift | Why |
|---|---|---|---|
| C1 earlier urgency | stronger in less deliberative profiles (1.5 − p) | FOMO +0.2, urge +0.2 | Mere urgency (analogy); restriction cues act on low need-for-cognition people |
| C2/C6 direction of change, contrast | every B profile | FOMO −0.2, urge −0.2 | Rising availability lowers value (Worchel et al. 1975); time gain framing |
| C3 timer anomaly | profiles that compare visits | CR −0.5 | Timer-specific skepticism evidence |
| C4 lapsed deadline | profiles that compare visits | FOMO −0.2, FOMO3 −0.2, CR −0.2, checkout −0.2 | Waiting looks cheap (Coase; strategic consumers) |
| C5 implied history | not encoded | — | Direction ambiguous |

Magnitudes follow a rule fixed before generation: 0.2 for analogy or theory; 0.5 where the construct directly measures the targeted belief and timer-specific evidence exists. Different emotional judgments and decisions can coexist: high urge with leaving, low credibility with continuing, and concern without urge all occur in the data (results §A).

## 6. Analysis

`analysis.py` is V1's frozen plan, verbatim apart from its import line: H2 urge primary, H1 FOMO secondary, H3 exploratory with 5,000 stratified bootstrap draws, Welch CIs and p-values, exact Hedges correction, complete-block scores and alpha. Credibility Welch rows are added as exploratory. MC1 is reported within arm only (its correct answers require different operations in A and B). Matched scenario comparisons, 200-seed replication, H3 teaching runs and the separate historical-51 analysis were all predeclared.

## 7. Reproducing

```bash
cd consumer-behavior-fomo/14_classroom_simulation_v2
```

```bash
python -m pip install -r requirements.txt
```

```bash
python -m unittest -v test_v2
```

```bash
python study_v2.py run --out local_runs/repro
```

```bash
python validate_v2.py local_runs/repro --rerun-dir local_runs/repro2
```

```bash
python build_workbook.py local_runs/repro local_runs/repro.xlsx
```

```bash
python check_workbook.py local_runs/repro local_runs/repro.xlsx
```

Python 3.13 and mpmath 1.3.0 are required. `validate_v2.py` additionally needs pandas, numpy and scipy for the independent recomputation. CSV and JSON outputs are byte-identical across runs. The `.xlsx` embeds a save time, so it is compared cell by cell.

## 8. Limitations

See the workbook sheet `Scientific_Limitations` and [13 · unsupported assumptions](../13_independent_scientific_review/human_behavior_knowledge_base/unsupported_assumptions_and_limitations.md). The key ones:

- No human calibration data exist.
- The treatment bundles six components.
- A is not a neutral control.
- The vignette may attenuate urge.
- Checkout is hypothetical.
- H3 is not mediation.
- Power at 75/arm is 80% only for |d| ≥ 0.46.
- Complete responding is assumed.
