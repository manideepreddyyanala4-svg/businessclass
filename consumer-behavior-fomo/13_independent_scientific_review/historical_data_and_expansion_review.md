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
