# Validation and scientific limits

The simulator passed 14 automated tests, plus independent numerical checks. The archived form/export Python validator passed all five tests on its 38 original examples. The archived Node assignment test also passed using the SHA-matched local builder and mock services. Two runs after the final code changes reproduced all five example outputs byte-for-byte on CPython 3.13.12 with mpmath 1.3.0. A second outcomes-only export of the historical workbooks exactly matched the saved CSV.

## Checks and results

| Area | Result |
| --- | --- |
| Questionnaire and export | Confirmed 27 questionnaire items in published sequence. The 14 optional outcomes and checks round-tripped with exact labels or 1–7 values, and a distinct blank. Out-of-domain strings, invalid provenance, duplicate synthetic IDs, malformed headers and mixed-scenario analysis were rejected. |
| Scoring and comparisons | Complete-block scoring retained other outcomes when a block was incomplete. The main estimate retained complete outcomes regardless of MC1 or MC2. Degenerate samples report unestimable tests. Welch was checked against the df=2 closed form, a tabulated critical value and independent numerical integration for unequal variances and group sizes. Pooled Hedges’ g was checked against a hand-calculated case. |
| Exploratory H3 | Verified hand-derived paths and the within-arm slope against an independent least-squares calculation. Resamples match arm sizes and preserve jointly complete cases. Unestimable replicates are counted, and the interval uses the successful draws when at least two are available. Zero bootstrap failures occurred in the six examples. |
| Within- and between-block dependence | Reported complete-case alpha and corrected item–total correlations, plus pairwise complete score correlations and denominators by arm. For the null example, alpha spans .76–.90 and FOMO–IBU r is .47 in A and .63 in B. These are outcomes of one hypothetical run and reflect the imposed states, common inputs and item noise. |
| Distribution and floors/ceilings | Score histogram counts reconcile to scored denominators, and each item’s category counts plus blanks reconcile to generated N. In the null example, IBU has two floor scores in A and one in B, with no ceiling scores. The diagnostics also include mixed urge and action combinations. |
| Checks and recall | Both arms expect 05:00. Tests exercise correct, mistaken and uncertain outcomes, including earlier-value recall errors. In the null example, MC2 was correct among 15 of 23 available A answers and 19 of 24 available B answers. The model assigns equal conditional recall probabilities and the sample rates still differ. |
| Provenance | Raw originals hash-match the recovered workbook and stimulus files. The synthetic output schema has source-specific labels and no consent, demographics, linkage or timestamps. The command-line analyzer accepts only the offline schema. No live response or genuine participant data was accessed by the simulator. |

V2 contains 26 A and 25 B records. Frozen scoring reproduced the archived H2 p=.9479, with 25 scored per arm, and H1 p=.0828, with 20 A and 25 B complete. An independent partial-item-mean check gave H1 p=.0382. This change within an artificial fixture illustrates the risk of quietly changing the score rule. The V2 generator and prompts remain unavailable. A local metrics export shows imposed ranges for alpha, association, missingness, and timing. The workbook and existing persona fixtures serve as tests of the analysis workflow. [Prior research audit](../11_extended_evidence_audit/final_research_audit.md)

## Scenario and sensitivity findings

All values below are synthetic. Sample columns show B−A in scale points for the fixed 25-per-arm example. Range columns span the 24 profile means, each averaged over eight 25-per-arm trials. They describe the sampled assumptions and finite Monte Carlo runs. The sensitivity CSV includes each input setting, trial denominators, unmasked contrasts and per-profile trial p10 and p90 quantiles for FOMO and IBU. Eight trials give coarse quantiles. Counts and denominators for the fixed samples are in the diagnostics.

| Scenario | Example IBU | Example FOMO | IBU profile range | FOMO profile range |
| --- | ---: | ---: | ---: | ---: |
| Null | −0.03 | +0.03 | −0.34 to +0.15 | −0.26 to +0.20 |
| Earlier urgency | +0.49 | +0.90 | +0.15 to +1.21 | +0.42 to +1.60 |
| Deadline doubt or relief | −0.59 | −0.52 | −1.04 to −0.25 | −1.15 to −0.18 |
| Competing | +0.03 | +0.20 | −0.32 to +0.65 | −0.29 to +0.94 |
| Decoupled | −0.03 | +0.03 | −0.34 to +0.15 | −0.26 to +0.20 |
| Missingness stress | −0.59 | −0.27 | −0.65 to +0.00 | −0.55 to +0.01 |

The competing scenario produced both positive and negative individual simulated urge changes when the same random draws were reused to compare model assumptions. Opposing paths can leave the aggregate close to zero. The fixed decoupled sample has unchanged B urge relative to the null sample, lower B credibility (3.54 versus 4.47) and less B continuation (8/24 versus 11/24). Its B continuation still exceeds A’s 7/25. This illustrates the difference between an intervention in the simulator and the finite-sample B−A estimate.

The stress case preserves the null pre-mask outcomes and reproduces an apparent negative contrast by selective omission. Across profiles, differential urge completion ranged from −20 to −2.5 percentage points. The mean shift from masking in the B−A urge contrast ranged from −0.43 to −0.05 points. This exercise shows how complete-case analysis can move under differential missingness even when its scoring rule is correctly applied. It cannot establish the amount or direction of bias in the actual study. The profile ranges depend on the chosen bounds and were not constructed as confidence intervals. [Scenario assumptions](parameters.json) · [Sensitivity results](example/sensitivity_summary.csv)

## Independent human validation

No permitted independent human dataset using the same countdown-history pair, item wording, order and target recruitment frame was found. The archived Hmurovic data and Schilling–Sergeeva OSF project are leads for checking their own experiments. A targeted follow-up could not retrieve either archive through the available reader. Schilling–Sergeeva’s publisher materials describe different product and dark-pattern comparisons. Tiemessen supplies a distinct shop task and shorter FOMO instrument. Stevens has credibility wording lineage and different stimuli and outcomes. These sources can challenge a universal mechanism and support partial comparisons only where the relevant quantities align. [Detailed archive and access record](../11_extended_evidence_audit/detailed_paper_reviews.md) · [Schilling and Sergeeva](https://www.tandfonline.com/doi/full/10.1080/10447318.2026.2662520) · [Hmurovic and colleagues’ data lead](https://osf.io/pkmfy)

Human calibration is possible in principle with authorized, independently collected data from the exact instrument. Before viewing outcomes, specify intended use, a calibration and holdout design, comparable setting and recruitment, and practical error tolerances with uncertainty for item distributions, completion, floor/ceiling, joint dependence, checks and choice. Check B−A estimates and interval overlap for the bundled display contrast. Use a holdout independent of model selection. A small classroom sample provides limited precision for marginal estimates and still less for subgroup or joint claims. Separate cognitive interviews could test spontaneous interpretation, distinctions between products and deadlines, and the meaning of continuing to checkout. No scenario here can predict the target population’s effect size, validate the scales, identify target psychological pathways or establish an actual purchase response.
