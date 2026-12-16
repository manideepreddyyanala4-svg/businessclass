# Independent scientific audit of the countdown-history classroom simulation

**Decision, 16 December 2026.** The seeded ordinal model is suitable for teaching how assumptions affect simulated outcomes. Retain its scoring and provenance controls. Before a 150-row release, specify the generation batch, completion policy and counter-scenarios. Prefer a single versioned 75 A / 75 B scenario with the historical 51 kept as a separate benchmark. A combined 51+99 file can serve a lesson about mixing generators if its batches remain visible. No version supports an estimate about genuine shoppers.

## What was independently checked

| Artifact | Check on this audit | Result or boundary |
|---|---|---|
| Original offer | Visually inspected the two original PNGs and computed SHA-256 for each. Compared with the [pinned hashes](../12_reproducible_simulation/legacy/sources.json). | Matched. Brand A wireless earbuds, NT$999 and NT$699, earlier 14:00 / 09:00 in A or 01:00 in B, current 14:04 / 05:00 in both. A single static image shows both visits. Current rendering on a participant's phone was not established. |
| Original synthetic records | Hash-matched both V2 workbooks and the companion answer key. Compared the 14 ordered outcome/check headers and every corresponding workbook value with the Git CSV for each arm. | 26 A and 25 B; 714 cells compared with zero differences. Thirteen blank cells across ten synthetic records. Raw workbooks remain distinct from the outcome projection. No historical generator or exact prompts available. |
| Prior research | Compared the scope of folders 01–10 with the extended source register, paper reviews, statistical extract and video log in folder 11. Parsed the CSVs and checked their unit of counting. | 25 evidence entries, 32 result rows. Includes related studies, reviews and methodological work. Multiple rows can use the same participants. Three creator videos have archived timestamped transcript reviews. This pass verified the records, without retranscribing the videos. |
| Generator and analyzer | Inspected the pinned schema, parameters, generation code, analysis, recovery code, tests, manifest, diagnostics, sensitivity CSV and sample rows. | 300 **existing** example rows, 50 in each of six scenarios. 144 sensitivity summaries, 24 profiles × 6 scenarios, each covering eight trials, giving 1,152 scenario trials. Seeds are shared across scenarios for comparisons. The aggregate files cannot independently certify each raw trial. |
| Test claims | Inspected test cases and archived validation notes. Recomputed the legacy denominators, point estimates and missing-cell bounds from existing rows. | Fourteen tests and byte-identical reruns are reported in the existing validation record. This audit did not run generation, including tests that generate answers. No live form actions, replacement values or new questionnaire records. |

Baseline reviewed: simulator commit `0d265beb7889fc3e37b1cc7c7f403a75be648943`; its input manifest identifies evidence commit `135e1aee56869a501aebadcfa1af173114e8718a`. [Archived examples and validation](../12_reproducible_simulation/validation.md) · [Questionnaire definitions](../12_reproducible_simulation/questionnaire.json)

## Findings that change the decision

1. The timing manipulation bundles an earlier short deadline with arithmetic inconsistency. A correct prompted comparison can arise on the survey page. First attention, seller intent and within-person reappraisal are unidentified.
2. V1 makes lingering urgency positive for **every B record** whenever its scenario coefficient is positive, even without a notice draw. Its shared valuation, residual and response-style assumptions build positive FOMO–urge dependence into the baseline. H3 can produce an indirect product in the absence of any causal FOMO-to-urge path.
3. The arm imbalance in historical missingness matters. All six missing FOMO cells are in A. Without assigning an answer, the full-51 FOMO B−A mean difference is bounded between −0.860 and −0.514 scale points. The sign of this particular synthetic difference survives every allowable completion, although the significance label changes under previously tried scoring conventions.
4. Related human experiments support competing interpretations. They do not calibrate particular percentages. A publicly listed human trust/annoyance replication package is useful for comparing instruments; it lacks evidence of the same earbud experiment. The strongest immediate improvements are in measurement assumptions, provenance and sensitivity rather than a more elaborate model.
5. A conditional yes for an offline teaching exercise does not change the project's prior human-recruitment decision or establish instructor acceptance of synthetic results as a substitute for participant evidence. [Prior deployment decisions](../10_recruitment_preparation/approved_versus_pending.md)

## Reading order

| Question | File |
|---|---|
| What overlooked mechanisms matter? | [Findings beyond the earlier review](overlooked_mechanisms_and_assumptions.md) and [human-thinking knowledge base](human_behavior_knowledge_base/human_thinking_mechanisms.md) |
| What does the code actually assume? | [Simulator methodology review](simulator_methodology_review.md) |
| Can the 51 and 99 be combined? | [Historical data and expansion](historical_data_and_expansion_review.md) |
| Can a completed working copy be justified? | [Missing-value strategy](missing_value_strategy.md) |
| What would establish human validity? | [Empirical validation requirements](empirical_validation_requirements.md) |
| Which approach should Codex implement later? | [Recommended methodology](final_approved_methodology.md) and [implementation requirements](codex_implementation_instructions.md) |

## Second independent review (Claude Code, 16 Dec 2026)

**Overall decision.** Agree with Astra's core conclusions, with five corrections or strengthenings:

1. **Verification depth.** Astra *inspected* code and reported binary hash checks. This review **executed** the code (14/14 tests; byte-identical outputs on Python 3.13.18) and independently recomputed every legacy statistic. Binary originals are absent from this environment, so their hashes remain *reported*, not re-verified.
2. **The treatment bundles six components, not two** ([perception file](human_behavior_knowledge_base/consumer_perception_and_attention.md)). Four predict lower B outcomes without distrust, and A is an active scarcity history. Results language must never claim deception detection, and a future human study needs a no-history control.
3. **The historical 51 are a QA fixture with planted patterns** (straight-liners, careless-responder key, A-only FOMO blanks, p = .023). This hardens the recommendation against pooling.
4. **Concrete code defects:** seed nesting (a new 75/75 with the default seed contains the published example rows); H3 bias quantified (indirect −0.30 / direct +0.31 with zero true effect); earlier-urgency gating has an evidence-contested direction.
5. **Interpretive asymmetry:** the primary endpoint (IBU) is plausibly the construct most attenuated by a hypothetical vignette; CR the least. MC1 accuracy is not comparable between arms.

**Readiness:** see [recommended_final_methodology.md §8](recommended_final_methodology.md). Present the verified legacy analysis with disclosure: **ready**. Implement V2 changes: **ready**. Generate the 150-row file: **conditional** on V2 acceptance tests and predeclaration. Human claims: **not supported**.
