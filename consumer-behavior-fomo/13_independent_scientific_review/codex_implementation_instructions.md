# Codex implementation instructions (V2 classroom simulator)

**Status:** specification only. This review generated no responses. Do not run any generation until the user explicitly authorises it. Read [recommended_final_methodology.md](recommended_final_methodology.md) first. Part B preserves Astra's original acceptance criteria verbatim; where Parts A and B overlap, both apply.

# Part A: precise specification (second independent review, Claude Code)

## A0. Hard rules

- Do **not** modify anything in `12_reproducible_simulation/` or the legacy CSV. V1 stays frozen and reproducible.
- Do not submit anything to Google Forms, or create consent, timestamps, participation codes or exclusions.
- Do not choose a scenario, shift size, seed or completion after looking at a test statistic. Write the predeclaration file **before** running.
- Do not use the historical 51 rows to set parameters, donor pools for new rows, or acceptance bands.

## A1. Location and versioning

Create `consumer-behavior-fomo/14_classroom_simulation_v2/`. Copy `simulate.py`, `analysis.py`, `study.py` and `questionnaire.json` from V1 and modify them there. New config: `parameters_v2.json` with `"version": "classroom-scenarios-2"`. Add `PREDECLARATION.md` (scenario, rationale, evidence class, seeds, counts, completion policy), committed **before** generation.

## A2. Random streams (fixes the seed-nesting defect)

- New derivation: `derived_seed(seed, generator_version, batch_id, "generation", arm)`.
- Any **new** random variable (e.g. a deal-appeal shock) comes from a **separate** stream `derived_seed(seed, generator_version, batch_id, "extra", arm)`, so the V1 draw order is untouched.
- `legacy_compat: true` uses the V1 derivation exactly. It exists only for the regression test.
- Refuse seeds 121605, 121606 and 121607 when `legacy_compat` is false.
- Draw missingness uniforms even in `complete_response_mode`, so pre-mask rows are identical between modes.

## A3. Scenario components with gates (one change that expresses C1–C6)

Replace the scenario `earlier` and `discrepancy` dicts with a list:

```json
"components": [
  {"name": "C1_earlier_urgency", "gate": "attention_increasing_offset",
   "shifts": {"FOMO": 0.6, "IBU": 0.45}, "item_shifts": {},
   "evidence_class": "analogy", "rationale": "Zhu et al. 2018 mere urgency"}
]
```

Gate multipliers, applied only to B and using **existing** V1 draws:

| gate | multiplier | represents |
|---|---|---|
| `all` | 1 | C2/C6 direction-of-change or contrast perceived by every B reader |
| `noticed` | 1 if notice draw true | V1 `discrepancy`; C3/C4 |
| `not_noticed` | 1 − noticed | heuristic urgency in non-comparers |
| `attention_increasing_offset` | 0.5 + p_notice | V1 `earlier` (exact) |
| `attention_decreasing_offset` | 1.5 − p_notice | C1 under the Inman et al. NFC rationale |

`item_shifts` (e.g. `{"FOMO3": -0.3}`) adds to the item signal *in addition to* the construct shift. Use it for C4, a belief about waiting. Required scenarios:

- the six V1 scenarios, re-expressed;
- `fomo_only` (B: FOMO −0.8, gate `all`, no IBU shift);
- `dynamic_scarcity` (C2/C6: FOMO −0.5, IBU −0.2, gate `all`; CR unchanged);
- `lapsed_deadline` (C4: FOMO −0.3, item FOMO3 −0.3, CR −0.6, gate `noticed`).

Numbers are **stipulations**. Mark them `evidence_class: "stipulated size; direction from theory/analogy"`.

## A4. Shared-driver switches

Expose and allow zero for `valuation_fomo`, `valuation_urge`, `shared_fomo_urge`, `deadline_fomo` and `ordinal.style`. Add optional `deal_fomo` (coefficient on a new deal-appeal shock from the extra stream, entering FOMO only; default 0, so V1 is unchanged). Add an optional `checkout.urge` override, including 0.

## A5. Counts, IDs, batches

CLI: `--n-a`, `--n-b`, `--batch-id`, `--scenario`, `--seed`, `--complete-response-mode`. ID format: `SYN-{batch_id}-{scenario}-{arm}-{index:04}`. Update `validate_rows` for batch-aware prefixes and keep `HIST-V2-` handling. Refuse duplicate IDs across all files being analysed together. Output directory must not exist.

## A6. Legacy completion tool (only if a zero-blank legacy sheet is required)

`complete_legacy.py`, implementing exactly [missing_value_strategy.md, "Concrete algorithm"](missing_value_strategy.md): verify the source hash; mask = 13 cells; same-arm nearest-k = 5 donors on same-block L1 distance; MC2 donors matched on MC1; M = 20; display copy m = 1; ledger with 260 rows; summary of the B−A range across completions next to the legal bounds.

## A7. Mixed-provenance file (Plan B only)

Columns are added after `data_status`: `batch` (`HIST_V2` | `<new batch_id>`), `generator` (`unknown_llm_v2` | `classroom-scenarios-2`), `completion_status` (`original` | `completed_m1` | `complete_by_construction`). New analyzer command `analyze-mixed`, in this order:

1. Per-batch H1/H2/CR tables.
2. Difference between batch contrasts with a Welch-type SE.
3. Pooled results, labelled **secondary**, with the actual weights per outcome.

The normal `analyze` command must keep refusing mixed provenance.

## A8. Acceptance tests (all must pass; add to a V2 test file)

1. **V1 regression:** V2 code with `legacy_compat: true` and the V1 scenarios re-expressed as components reproduces `12_reproducible_simulation/example/synthetic_responses.csv` byte-for-byte. Compat mode must also (a) emit V1 IDs `SYN-{scenario}-{arm}-{index:04}`, (b) evaluate shifts in V1's floating-point order, `urgency * earlier[key] + discrepancy * discrepancy[key]`, with amplitudes folded in identically, and (c) omit the batch and extra streams.
2. **Seed isolation:** a V2 batch with any non-reserved seed shares no row with the V1 example; reserved seeds raise an error.
3. **Gate algebra:** with notice probability forced to 0, `noticed`-gated shifts are exactly 0 and `not_noticed` shifts are fully applied (deterministic unit test).
4. **Shared drivers off:** with all five switches at 0 under `null`, the analytic latent covariance is 0. At n = 20,000/arm, \|corr(FOMO, IBU)\| < 4 × its SE.
5. **H3 teaching scenario:** `fomo_only` at n = 20,000/arm gives \|total IBU B−A\| < 4 SE, and an indirect estimate below 0 by more than 4 bootstrap SE.
6. **Null invariance:** under `null` at n = 20,000/arm, every item's category proportions differ between arms by less than 4 SE (distributions, not just means).
7. **Complete mode:** zero blanks, and pre-mask rows identical to standard-mode pre-mask rows.
8. **Completion tool:** all 701 non-blank legacy cells unchanged; exactly 13 imputed per completion; 260 ledger rows; MC2 never auto-set to 05:00 by rule.
9. Domains, item order, ordered thresholds, manifest SHA-256 of code/config/outputs, Python minor version pinned, repeat run byte-identical.

Monte Carlo tolerances above are 4-SE bounds chosen to give false-failure rates below 1e-4 per check. They are software tolerances, **not** human-frequency bands.

## A9. Report contents

For each released batch: predeclaration hash; scenario components with evidence class; counts; seeds; complete-response status; all frozen-plan statistics; item-level FOMO; MC1 within arm only; the `fomo_only` H3 demonstration; legacy 51 separately with bounds; the classroom disclosure from the methodology file.

## A10. Claims checklist (paste into every report)

- [ ] No claim about real consumers or students.
- [ ] No claim that B readers detected manipulation.
- [ ] CHECKOUT not described as purchase or conversion.
- [ ] H3 described as an association that can arise without mediation.
- [ ] The historical 51 described as an AI-generated QA fixture with planted patterns.

---

# Part B: Astra's original instructions (body retained verbatim from commit `2be6905`; original title line omitted)


This review changes documentation only. Do not interpret these instructions as an instruction to start generation now. Read the [modeling contract](human_behavior_knowledge_base/codex_psychological_modeling_requirements.md), [code audit](simulator_methodology_review.md) and [method decision](final_approved_methodology.md) before changing the generator.

## Essential changes and acceptance criteria

1. **Version and preserve the baseline.** Keep the pinned V1 package, examples, original V2 CSV/workbooks and stimulus hashes reproducible. Put new settings and outputs under distinct versioned names. Add the exercise purpose, fixed scenario, batch ID, arm counts, seed plan, completion policy and source hashes to a manifest. Preserve old CLI entry points, ID validation and protections against accidental overwrites.
2. **Support the intended cohort explicitly.** Implement 75/75 for the preferred new cohort. If the exercise specifies 51+99, support 49/50 as explicit counts and validate counts per batch. Use batch-scoped IDs and random streams so V1's scenario/arm/index naming and repeated seeds cannot accidentally duplicate cases. Refuse collisions. Freeze the showcase seed and selection rule before seeing any test statistic.
3. **Expose assumptions.** Add named controls for earlier carryover (including zero), attention/comparison linkage, shared valuation and residual coupling (including zero), and strength of urge's influence on choice. Include an item-threshold perturbation that maintains cutpoint ordering. Stress shared agreement separately from substantive covariance. A small configurable comparison is sufficient. Record which switches differ from V1 and which numerical settings are hypothetical. Do not attach probabilities to seller explanations, assign personalities or use demographic fields as a generator.
4. **Preserve the observation process.** Keep pre-mask model values separate from available responses and simulated missingness. Specify complete-response mode explicitly, without reconstructing dropout events or filling historical data. Keep legal category domains, uncertainty options and blanks. Use the original four-page item sequence for interpretation; export only the 14 permitted post-display outcomes/checks plus synthetic metadata. Do not invent consent, timestamps, codes or exclusions.
5. **Handle historical blanks in a separate workflow.** Primary legacy analysis uses immutable values, complete blocks and the unmodified mask. If completed copies are authorized, enforce a mask of exactly the 13 original outcome/check blanks, record every generated replacement and preserve all other cells byte-for-byte in the canonical projection. Do not silently change the scoring rule or combine imputation replicas. Follow the [donor and sensitivity specification](missing_value_strategy.md).
6. **Keep statistical defaults.** Retain the frozen contrasts, effect direction, H3 bootstrap and per-variable denominators. Use the explicit separate-batch reporting path for mixed files; keep the normal analyzer's single-scenario/provenance guard. Put sensitivity results and any optional pooled result in separate tables. Include the weights and counts for each outcome. No retuning, exclusions or repeat runs based on p-values.
7. **Verify the release under the later generation authorization.** Check exact output paths, hashes, labels, counts, IDs, item ordering, option domains, legal and ordered thresholds, missingness scope and score denominators. Verify that setting all shared drivers to zero removes their analytic covariance under the null; a finite sample can still have nonzero sample correlation. Under matched draws, check that changing only the observation mask preserves pre-mask values, and changing only checkout coupling leaves upstream ratings intact. Test that the null has arm-invariant *distributions*, not identical sample means. Use deterministic unit checks or Monte Carlo tolerances justified from replication error. Require repeated identical outputs at fixed environment/config/seed. No calibrated human-frequency acceptance bands.
8. **Write the report so the exercise can be reproduced.** State what was assigned, generated, selected, imputed and scored. In each report show scenario and generator version, whether data were complete by construction, and uncertainty due to sampling a seed versus choosing a model. Provide code/config/output hashes, model dependencies, independent review results and unresolved empirical limits. Every table and plot of generated outcomes must identify its synthetic origin.

**Stop conditions for the later run.** Resolve hash mismatches, raw-cell changes, ID collisions, missing provenance, unhandled sparse donor pools, unregistered parameter changes or analysis that merges batches silently. If the intended question changes from teaching about assumptions to predicting human responses, consult the [human-validation requirements](empirical_validation_requirements.md). No amount of simulation substitutes for that evidence.
