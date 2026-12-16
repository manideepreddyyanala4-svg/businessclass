# Historical batch and the proposed expansion to 150

**Recommendation.** Keep V2 as a historical synthetic benchmark. If one 150-record example is needed, generate one 75/75 cohort later with a single frozen generator and scenario. If keeping the original 51 inside the 150 is the learning objective, treat the result as a deliberately mixed-method fixture. Report 26/25 historical and 49/50 new separately, with any pooled summaries explicitly secondary. This recommendation does not authorize generation in this audit.

## Verifiable information about V2

Both original workbook hashes match the repository manifests. The 14 outcome/check columns in each workbook matched every archived CSV cell and header, including blanks. The archived [historical projection](../12_reproducible_simulation/legacy/synthetic_v2_outcomes.csv) is sufficient to reproduce the following descriptors. Values are synthetic. Means use complete blocks.

| V2 property | A | B |
|---|---:|---:|
| Total records | 26 | 25 |
| Urge complete, mean | 25, 4.120 | 25, 4.093 |
| FOMO complete, mean | 20, 3.788 | 25, 3.140 |
| Credibility complete, mean | 24, 4.760 | 23, 3.663 |
| Jointly complete FOMO and urge | 20 | 25 |
| Continue to simulated checkout | 10/26 | 7/25 |
| MC1 expected option | 20/26 | 15/25 |
| MC2 05:00 among available | 20/25 | 19/24 |
| Records with any missing outcome/check | 8 | 2 |

The source, schemas and observed cells are established. The original prompts, executable version, hidden parameter relationships and exact reason for each omission remain unknown. An archived account mentions diagnostic targeting and demographic edits. It cannot reconstruct the generation law. The 18- and 20-row examples in older folders and the 300 V1 scenario examples have separate origins. [Prior provenance audit](../11_extended_evidence_audit/final_research_audit.md) · [Workbook and asset hashes](../12_reproducible_simulation/legacy/sources.json)

## Why the two batches need separate analysis

For a fully observed outcome the pooled B mean weights the historical and new B means by 25/75 and 50/75. The pooled A mean uses 26/75 and 49/75. With complete-block scoring these weights change again by outcome. For example, if all new records were complete and historical blanks were preserved, historical A would contribute **20/69** to the pooled A FOMO mean, versus **25/75** to B. Making all historical rows complete changes both the values and the weights. The resulting difference is a contrast of stipulated mixtures. Even an additive generator-specific shift common to both arms leaks into the fully observed pooled difference because the batch fractions differ. An arm-by-generator interaction could matter more.

There is no observational bridge showing both generators make the same judgments, apply the same thresholds or omit the same items. Agreement of two artificial means, overlapping intervals, a nonsignificant batch test or matching alpha cannot establish exchangeability. A batch-adjusted regression can describe the fixture but cannot identify an underlying human population. Never tune the 99 to match legacy p-values, marginals or demographics.

| Later option | Primary analysis | Interpretation |
|---|---|---|
| Single new 150, V2 kept separate | One preselected new scenario, 75/75; apply frozen scoring. Historical analysis in its own table. | A coherent demonstration conditional on one declared generator. It still has no human validity. |
| 51+99 as explicitly mixed classroom file | Report A/B denominators, distributions, missingness, within-batch contrasts and differences between contrasts. Show pooled values only with their actual weights; optionally show a common-weight standardized contrast as a sensitivity. | Useful for teaching provenance and batch effects. Keep generator version, batch, raw/imputed status, ID and any completion replicate traceable. |
| 99 new alone | Predeclare 49 A and 50 B and analyze the batch on its own. | An independent software run under the new assumptions. Adding V2 is unnecessary if its inclusion would obscure the lesson. |

If a completely filled table is requested, distinguish a *new complete-response scenario* (omission switched off) from a *completed historical copy* (unknown blanks replaced). Neither establishes that actual shoppers would answer every item. No batch effect magnitude can be audited until a second batch exists; no new batch was created here.

## Addendum: second independent review (Claude Code, 16 Dec 2026)

### Independently re-verified from the archived projection

Using separate pandas/scipy code rather than the project's `analysis.py`, every figure in the table above reproduces: means, denominators, Welch p (FOMO .0828, IBU .9479, CR .0048), Hedges g (−0.530, −0.018, −0.854), alpha (.867, .883, .910), the H3 product (−0.3954, n = 45) with a bootstrap interval spanning zero, checkout 10/26 and 7/25, MC1/MC2 counts, and 13 blanks in 10 records. **Not re-verifiable here:** workbook, answer-key and stimulus hashes. Those binaries are not in Git or this container, so Astra's hash claims are *reported*.

### Findings that weaken the pooling case further

1. **The 51 are a constructed QA fixture, not a cohort.** HIST-V2-A-0024 and HIST-V2-B-0010 answer 4 on every available rating. A companion file is literally named `..._answer_key_careless_responders.xlsx`. All six FOMO-incomplete records are in A (6/26 versus 0/25; Fisher exact p = .023). Together with the documented 48 demographic edits, these patterns were designed to exercise QA code. Pooling them with scenario output mixes **test cases** with **scenario draws**.
2. **File-name discrepancy.** The handover names `FOMO_V2_Customized_Form_{A,B}_AI_SIMULATED.xlsx`; the pinned manifest names `AI_SIMULATION_v2_FOMO_Form_{A,B}_Responses.xlsx`. Whether these are the same bytes is unverified. Resolve it by hashing before any derivative is built.
3. **The generator of the 51 cannot be characterised.** LLM-simulated experiments can confound the manipulated variable with other unstated assumptions the model infers from the prompt ([Gui & Toubia, arXiv:2312.15524](https://arxiv.org/abs/2312.15524)). Without the prompts, it is unknowable what the original model "assumed" differed between A and B.
4. **The pooled contrast is engineered by the choice of scenario.** For a fully observed outcome, pooled B−A = (25/75)·B̄_hist + (50/75)·B̄_new − (26/75)·Ā_hist − (49/75)·Ā_new. Two-thirds of the weight belongs to the new scenario, whose B−A is set by its configured shift. The historical third adds a fixed offset (e.g. CR ≈ −1.10). The pooled p-value is then a function of two stipulations, with no inferential content.
5. **Power.** At 75/arm the design has 80% power for \|d\| ≥ 0.46 (0.57 at 50/arm, 0.81 at 25/arm). Whether a simulated 150-row result is "significant" is determined almost entirely by the shift chosen in `parameters.json`.

### Decision of this review

**The 51 + 99 = 150 plan is not scientifically defensible as one dataset.** It is acceptable only as an explicitly labelled *mixed-provenance teaching file*, with a `batch` column, batch-specific results first, and pooled results shown with their weights as secondary. **Preferred:** a fresh 75/75 from the revised generator in one predeclared scenario, accompanied by the same design under at least the null and one opposing scenario. Report the historical 51 separately as the project's first fixture with its legal bounds. See [recommended_final_methodology.md](recommended_final_methodology.md).

**Timing note.** The classroom presentation is 17 December 2026. A 150-row expansion is **not needed** for it. The verified legacy analysis, its bounds, and the archived six-scenario examples already demonstrate the method. Producing new numbers the night before risks unreviewed results.
