# Predeclaration for audit folder 15 (written and committed before the computations it governs)

**Date:** 16 Dec 2026. **Governs:** (1) the historical 51-record completion, (2) four sensitivity scenarios on the 150 synthetic records. **Already run before this file** (verification only, no new data): the independent regeneration of the committed 150-record outputs, the independent statistics, the record audit and the predictive check. Those only reproduce or describe existing records.

Nothing here alters `14_classroom_simulation_v2/` or `12_reproducible_simulation/legacy/`. Every output below is **synthetic** and is written to folder 15 only.

## 1. Historical 51: donor completion of the 13 blank cells

Authority: [`13_independent_scientific_review/missing_value_strategy.md`](../13_independent_scientific_review/missing_value_strategy.md), "Concrete algorithm". This section fixes the details that document leaves open.

| Item | Fixed choice |
|---|---|
| Source | `12_reproducible_simulation/legacy/synthetic_v2_outcomes.csv`. Abort unless its SHA-256 equals `a17e567c82cf2e016c649aef17913f84d0ae55b1bfac289373e6d22e22024c26` and it is byte-identical to commit `0d265be`. |
| Mask | Exactly the 13 blank cells of the 14 post-display fields. Abort if the count differs. Only these cells may change. |
| Method version | `hist51-donor-completion-1.0` |
| Base seed | `20261216` |
| Cell seed | `derived_seed(20261216, "completion", m, synthetic_id, item)`; `derived_seed` = first 8 bytes (big-endian) of SHA-256 of the compact JSON list `[seed, *parts]` (project convention). RNG: Python `random.Random(cell seed)`; one call `randrange(len(candidates))`. |
| Replicates | m = 1, 2, …, 20. All 260 cell seeds are listed in [`completion_seed_list.csv`](completion_seed_list.csv), committed with this file. |
| **Display copy** | **m = 1**, chosen now, before any completion exists. Labelled "illustrative". |
| Rating donors | Same arm; the target item observed; **and every other item of the same block that the recipient answered also observed** (so every distance uses the same items). |
| Distance | L1 distance over the recipient's other answered items of the same block. Only originally observed values are used, never another completion. |
| Nearest k and ties | Sort donors by (distance, donor `synthetic_id`). The candidate set is every donor whose distance is ≤ the 5th-smallest distance, so ties at the boundary are **included** rather than broken by ID. One candidate is drawn uniformly. |
| Fallback | If fewer than 3 eligible donors exist, use every same-arm record with the item observed, `fallback = "arm_only"`. Never pool arms. |
| MC2 donors | Same arm, same MC1 category, MC2 observed. If fewer than 3, all same-arm records with MC2 observed, `fallback = "arm_only"`. Draw one donor uniformly and copy its MC2 option ("Cannot remember" included). **Never** fill with the correct answer by rule. |
| Comparison method | A second set of 20 completions with unconditional same-arm donors for every cell, seeds `derived_seed(20261216, "completion_arm_only", m, synthetic_id, item)`, labelled sensitivity. |
| Integrity assertions | All 701 nonblank cells byte-equal to the source in every completed copy; every completed value is a legal option; source files unchanged afterwards. |
| Straight-liner | `HIST-V2-A-0024` (all available ratings 4, FOMO1 blank). Its 20 completed FOMO1 values are reported separately. |
| Reporting | For IBU, FOMO and CR: the complete-case result, the legal bounds, and min / median / max across the 20 completions of B−A, p and g. Checkout and MC2 rates likewise. Completions are never stacked into extra rows. No multiple-imputation pooling. All results are reported whatever they show. |

## 2. Sensitivity scenarios on the 150 synthetic records

Each uses the **same 150 profiles, the same assignment and the same predeclared `kb_mixture` scenario** as the frozen run; only the named assumption changes. Results are reported side by side with the primary analysis, never instead of it, and are not claims of greater human realism.

| ID | Assumption changed | Exact rule | Evidence status |
|---|---|---|---|
| S1 | Optional items can be skipped | `complete_response_mode = false`; the frozen omission layer in `parameters_v2.json` (`missing`) applied to the **stored** `late_u` and `missing_u` draws | Stipulated V1 parameters; no human calibration |
| S2 | Careless responders present | Python `random.Random(derived_seed(20261216, "sensitivity", "S2_careless", "V2B1"))`; profiles in index order 1–150; a record is careless if `random() < 0.10`; a careless record answers each of the 14 items, in questionnaire order, with `choice()` over that item's legal options | 10% is a round stress value. One frequently cited undergraduate estimate is about 11% "extremely inattentive" on a long online personality survey (Meade & Craig 2012, *Psychological Methods* 17:437–455, as reported by a secondary source). The rate for a 14-item classroom vignette is unknown. |
| S3 | Default-schema guessing on MC1 | A non-noticing respondent who reaches the guessing branch picks "Continued counting down…" with probability 0.75 in **both** arms (frozen rule: the arm's expected option with 0.5). Uses the stored `check_u` draws. Affects MC1 only. | Direction from response-order primacy in visual formats (Krosnick & Alwin 1987, *Public Opinion Quarterly* 51:201–219) and the default expectation that a countdown decreases. 0.75 is a stipulation. |
| S4 | Higher item-level consistency | `ordinal.item_noise` 0.8 → 0.5 for all 11 ratings; stored item-noise draws | Closest human benchmark in the project register: deadline-information credibility α = .93 (Stevens et al. 2026, Study 3, as recorded in `11_extended_evidence_audit/published_statistical_results.csv`; not re-verified here). The model's expected CR α is about .78–.81. |

**Analysis for S1–S4:** the frozen plan (complete-block scores; Welch B−A for IBU, FOMO, CR; Hedges g; H3 point with 5,000 arm-stratified bootstrap draws, NumPy PCG64 seed 20261216), Cronbach α per arm, Fisher exact test for checkout, and MC1/MC2 tables within arm.

## 3. Rules

1. No seed, rule, threshold or scenario in this file changes after its results are seen. If a defect is found, it is documented and the computation is re-run under these same settings, reporting the re-run.
2. The primary 150-record file and its statistics remain the reference. Sensitivity results never replace them.
3. Historical (51) and new (150) records are never pooled.
4. Generated replacements are never presented as recovered original answers.
