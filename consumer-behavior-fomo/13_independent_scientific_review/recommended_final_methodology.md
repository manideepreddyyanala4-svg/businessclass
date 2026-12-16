# Recommended final methodology for the offline classroom simulation

Consolidated decision of the two independent reviews: Astra/GPT (`2be6905`) and Claude Code (this review). It supersedes [final_approved_methodology.md](final_approved_methodology.md), which is retained for provenance. "Recommended" is a technical recommendation. No instructor or ethics approval is implied.

## 1. What the exercise may claim

| Claim | Status |
|---|---|
| "Under assumption set S, the frozen analysis of N synthetic records gives these numbers." | **Supported** if the generation is reproducible and the scenario was predeclared. |
| "Different plausible mechanisms can produce the same summary; H3 can be non-zero without mediation; missingness can move contrasts." | **Supported** as properties of the model, demonstrated by matched scenarios. |
| "Students / consumers would respond like this." | **Not supported.** No same-instrument human data exist. |
| "B lowers FOMO because people detect manipulation." | **Not supported**, even for real data: at least four bundled routes predict lower B FOMO without distrust ([perception file](human_behavior_knowledge_base/consumer_perception_and_attention.md)). |
| "Checkout share is a purchase/conversion rate." | **Not supported** (hypothetical bias, no cost). |

## 2. Model choice: retain the seeded ordinal scenario engine, with targeted changes

| Option | Verdict | Reason |
|---|---|---|
| Analytic bounds and contrasts only | Use for the legacy 51 | No rows need generating to show sign stability or missing-data limits. |
| Independent categorical draws | Software tests only | Destroys the joint structure needed for H3 and alpha lessons. |
| **Seeded ordinal latent model (V1, revised to V2)** | **Retain as the generator** | Smallest model that can teach all four non-circular lessons (sampling noise, missingness, spurious H3, observational equivalence). Verified reproducible. |
| Ordinal IRT / Bayesian multilevel model | Reject now | No data to estimate thresholds or loadings. Priors alone add unidentified parameters. |
| LLM personas or LLM-generated rows | Reject for rows and parameters | Unrecoverable covariate assumptions (Gui & Toubia); distorted variance and regressions (Bisbee et al.); inflated effect sizes (Hewitt et al.). Acceptable only for brainstorming hypotheses, kept out of data. |
| Resampling the legacy 51 | Reject | They are a QA fixture with planted patterns. |

More complexity would not increase human validity, because no human data exist against which validity could be measured.

## 3. Required changes before any new generation (summary; full specification in [codex_implementation_instructions.md](codex_implementation_instructions.md))

1. Batch-scoped seeds (seed nesting defect).
2. Per-component **gates** for B shifts, so C1–C6 can be expressed and V1 is preserved exactly.
3. Explicit counts per arm (75/75 or 49/50), batch IDs, and refusal of ID collisions.
4. Switches for shared drivers (valuation split into deal/product, `shared_fomo_urge`, `deadline_fomo`, style), each settable to 0.
5. Named `complete_response_mode`.
6. A `fomo_only` H3 teaching scenario.
7. Manifest fields for scenario rationale and evidence class (theory / analogy / stipulation).

## 4. The 150-record question

| Plan | Verdict |
|---|---|
| **A. Fresh 75 A / 75 B from V2 in one predeclared scenario, plus the same design under the `null` and one opposing scenario, reported side by side. Legacy 51 reported separately with bounds.** | **Recommended.** Coherent single-generator data, and the matched scenarios demonstrate observational equivalence. |
| B. Legacy 51 + 49 A / 50 B new = 150 | **Acceptable only as a labelled mixed-provenance teaching file.** Report within-batch results first, pooled results second with weights. Never describe it as "the dataset" or "the sample". Planted fixture patterns, generator differences and a 2:1 weighting toward a stipulated scenario make pooled inference meaningless. |
| C. 99 new rows alone | Acceptable but pointless compared with A. |
| D. Tune the 99 to resemble the 51 | **Prohibited.** |

**Scenario selection rule.** The showcase scenario must be chosen and recorded in the manifest *before* generation, with its evidence rationale. If no substantive reason exists, use `null`. Never choose a scenario, seed or shift size after seeing p-values. At 75/arm, power is 80% only for \|d\| ≥ 0.46, so "significance" will mirror the configured shift.

## 5. Missing values

- **Legacy primary analysis:** preserve all 13 blanks; use complete-block scoring and the legal bounds.
- **Legacy working copy (if a zero-blank sheet is required):** 20 donor completions with a ledger, display copy m = 1, range always reported ([algorithm](missing_value_strategy.md)).
- **New rows:** `complete_response_mode`, labelled as an assumption.
- Never fill MC2 with the correct answer. Never use midpoints or means.

## 6. Analysis (unchanged frozen plan)

H2 IBU primary; H1 FOMO secondary; H3 exploratory, with the `fomo_only` demonstration shown alongside; CR, CHECKOUT and MC1/MC2 descriptive. Welch CI, two-sided p, Hedges g, complete-block denominators, 5,000 stratified bootstrap draws. **Additions:**

- Item-level FOMO distributions, because FOMO3 is the belief-about-waiting item.
- MC1 reported within arm only, never as a between-arm "attention" comparison.
- Every table captioned as synthetic.

## 7. Wording for the classroom

> "These results come from a reproducible offline simulation. All treatment effects, correlations and response probabilities were specified by us, not estimated from people. The historical 51 records were generated earlier by an AI tool and contain deliberately constructed test patterns. The B display differs from A in several ways at once (earlier urgency, direction of change, an apparently lapsed deadline), so even real data could not show which one matters. A real study would need a no-history control and free-recall probes."

## 8. Readiness

| Activity | Readiness |
|---|---|
| Presenting the verified legacy analysis, bounds and archived scenario examples on 17 Dec | **Ready**, with the disclosure above |
| Implementing the V2 generator changes | **Ready to implement** (specification complete) |
| Producing a new 150-row file | **Conditional**: only after the V2 changes pass the acceptance tests and the scenario and seed are predeclared |
| Any claim about real consumer behaviour | **Not ready**; requires human data |
