# Predeclaration: V2 classroom simulation, batch V2B1

**Committed before any primary outcome was generated.** The manifest of the eventual run records this file's SHA-256. Every number produced is **synthetic**.

## Disclosure of pre-generation activity

- Acceptance tests ran with seed 424242 (batch `TEST`); none used the primary seed for outcomes.
- Test A8.2 (seed isolation) sampled the primary batch's **profile** latent values (seed 20261217, batch `V2B1`) to confirm that they do not overlap V1's streams. No outcome, score or statistic of the primary batch was computed or inspected.
- The expected *latent* shifts below are analytic consequences of the configuration, not sample results.

## Purpose

An explicitly synthetic classroom exercise: 150 new hypothetical profiles (75 A / 75 B) answering the archived instrument under documented assumptions, analysed with the frozen plan. It shows how mechanisms from the knowledge base *could* combine. **It does not estimate how people respond.** The historical 51 are not reused and are analysed separately.

## Approach decision: seeded generator, not direct language-model answers

| Criterion | Direct LLM answers (an AI "answers as" 150 personas) | Revised seeded generator (chosen) |
|---|---|---|
| Reproducible | No; output depends on model version, sampling and prompt | Byte-reproducible from seed and config |
| Assumptions inspectable | No; the treatment effect is whatever the model implies, confounded with unstated covariates (Gui & Toubia) | Every shift, gate and correlation is in `parameters_v2.json` |
| Known distortions | Means can match while variances and regressions are distorted (Bisbee et al. 2024); effect sizes overestimated (Hewitt et al.) | Distortions are the stated assumptions themselves |
| Human accuracy | Not established for this instrument | Not established for this instrument |
| Classroom value | Illustrates AI role-play, not method | Teaches sampling noise, scenario dependence, spurious H3 and observational equivalence |

Neither approach "thinks like a human". The generator is preferred because its assumptions can be audited and varied.

## Frozen design

| Item | Value |
|---|---|
| Generator | `classroom-scenarios-2` (`simulate_v2.py`); outcome arithmetic proven identical to V1 by test A8.1 |
| Seed / batch | 20261217 / `V2B1` (seed = presentation date, fixed before generation) |
| Profiles | 150, one independent SHA-256-derived stream each; written to disk before assignment |
| Assignment | Seeded permutation of the 150 profile IDs; first 75 → A, remaining 75 → B |
| Stimuli | A 09:00 → 05:00; B 01:00 → 05:00; 14:00 → 14:04; NT$999 → NT$699; archived `questionnaire.json` (unchanged copy) |
| Missingness | `complete_response_mode = true`: an explicit assumption that every optional item is answered. Pre-mask draws are still consumed. |
| Measurement model | V1 baseline, thresholds, offsets, checks and checkout unchanged (stipulated, not fitted); `deal_fomo = 0` |
| Primary scenario | `kb_mixture` (below) |
| Bootstrap | 5,000 draws, seed `derived_seed(20261217, VERSION, "V2B1", "bootstrap")` |

## Primary scenario `kb_mixture`

Magnitude rule, set before generation: latent shift **0.2 ("small")** when the direction rests on analogy or theory only; **0.5 ("moderate")** when the construct directly measures the targeted belief *and* timer-specific human evidence supports the direction. Sizes are stipulations.

| Component | Gate (applies to B only) | Shifts | Evidence class |
|---|---|---|---|
| C1 earlier urgency | `attention_decreasing_offset` (1.5 − p_notice) | FOMO +0.2, IBU +0.2 | Analogy (Zhu et al. 2018); gate direction from Inman et al. 1997 |
| C2/C6 direction of change and contrast | `all` | FOMO −0.2, IBU −0.2 | Analogy and theory (Worchel et al. 1975; reference dependence) |
| C3 monotonicity anomaly | `noticed` | CR −0.5 | Timer-specific skepticism (Tiemessen 2022/2023); persuasion knowledge |
| C4 lapsed deadline | `noticed` | FOMO −0.2, CR −0.2, CHECKOUT logit −0.2; item FOMO3 −0.2 | Formal theory (Coase 1972; Cachon & Swinney 2009) |
| C5 implied personal history | not encoded | — | Direction ambiguous |

Expected latent B−A, analytic (E[p_notice] = 0.570, E[1.5 − p] = 0.930): FOMO −0.128 (FOMO3 item a further −0.114), IBU −0.014, CR −0.399, checkout logit −0.114 plus indirect paths. **Rating-scale B−A will differ by sampling noise.** At 75 per arm, 80% power requires |d| ≥ 0.46, so small configured shifts will often be non-significant. This was known and accepted before generation.

## Matched comparisons (same 150 profiles and assignment; all reported)

`null`; `carryover_dominant` (C1 for every B reader, FOMO/IBU +0.5: opposite to the manuscript); `distrust_dominant` (noticed B readers: FOMO, IBU, CR, CHECKOUT −0.5: the manuscript's mechanism); `kb_mixture` with all shared drivers set to 0.

## Additional predeclared outputs

1. **Replication:** 200 derived seeds × {primary + 3 comparisons}, showing the distribution of B−A and the share with p < .05.
2. **H3 teaching:** `fomo_only` and shared-drivers-off null at 20,000 per arm.
3. **Historical 51:** frozen analysis on the unchanged legacy CSV, V1 bootstrap seed, reported separately.

## Analysis (frozen plan, unchanged)

H2 IBU primary; H1 FOMO secondary; H3 exploratory (5,000 stratified bootstrap draws); CR, CHECKOUT, MC1 and MC2 descriptive; Welch 95% CI, two-sided p, Hedges g (exact correction), complete-block scores, alpha. MC1 is reported within arm only.

## Stop and integrity rules

No re-run with a different seed, scenario, magnitude or configuration after seeing results. If a defect is found, fix it, document it, and re-run under the **same** predeclared settings, reporting that a re-run occurred. All results are reported whatever their direction or significance. No submission to Google Forms; no consent, timestamps, real identifiers, demographics or exclusions are generated.
