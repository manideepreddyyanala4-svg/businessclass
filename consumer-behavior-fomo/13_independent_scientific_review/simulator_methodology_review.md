# Audit of the generator, measurement model and analyzer

Implementation reviewed at `0d265beb7889fc3e37b1cc7c7f403a75be648943`. The version is a reproducible scenario generator; its parameters are documented as hypothetical. The following are consequences of the actual equations. [simulate.py](../12_reproducible_simulation/simulate.py) · [parameters.json](../12_reproducible_simulation/parameters.json) · [study.py](../12_reproducible_simulation/study.py) · [analysis.py](../12_reproducible_simulation/analysis.py)

| Component | Actual behavior | Scientific consequence and recommended action |
|---|---|---|
| Baseline states | Seven independent standard normals are drawn per record: attention, valuation, spending room, common agreement style, FOMO shock, urge shock and credibility shock. Attention is independent of valuation and budget. Budget enters checkout only. | Deliberate simplification. Product interest could redirect attention or affect price knowledge. Preserve the reference case; compare weak/zero shared valuation and an alternative spending-room path. |
| Salience | Notice probability is logistic(0.35 + 1.1 × attention). A Bernoulli draw determines notice. The earlier contribution is B × (0.5 + notice probability) × amplitude; the discrepancy term is B × notice draw × amplitude. | The positive earlier contribution factor is always between 0.5 and 1.5 before amplitude scaling, including when notice is false. It is not a measured first impression. The code couples both pathways through attention. Make the earlier contribution switchable to zero or gated separately. |
| Block dependence | In the null case, FOMO uses 0.40 × valuation + 0.22 × credibility shock + 0.72 × FOMO shock. Urge uses 0.68 × valuation + 0.24 × FOMO shock + 0.62 × urge shock. Credibility uses 0.75 × credibility shock. Intercepts are separate. | Before discretizing, Cov(FOMO, urge) = 0.40×0.68 + 0.72×0.24 = **0.4448**. For an unthresholded FOMO/urge item pair the shared style adds 0.25², giving **0.5073**. These are covariances in arbitrary latent units, not correlations or human estimates. Vary shared drivers jointly; turning style off alone leaves .4448. |
| Rating construction | Each construct has unit loading on every item in its block. Add an item offset, shared style and 0.8 × independent Gaussian item disturbance; six cutpoints −1.55, −0.95, −0.33, 0.33, 0.95, 1.55 produce categories 1–7. Same cutpoints across items/arms; offsets shift all cutpoints for an item together. | Supports feasible values and dependence. It fixes latent scale, imposes equal loadings and excludes item-specific threshold spacing, differential interpretation and local residual dependence. A negative offset for “anxious” builds in lower expected endorsement at equal latent signal. Use common cutpoints as baseline; test one wording-specific alternative. |
| Checkout | Logistic probability uses −0.65 + 0.72 × latent urge + 0.24 × latent credibility + 0.72 × spending room + scenario shift. A separate random draw chooses the binary option. | Permits mixed outcomes but enforces positive **conditional** gradients for urge, credibility and spending room. A conditional gradient for a simulated next step is not a conversion rate. Include a weak/zero link case. |
| Checks | MC1 can be correct after noticing or by chance after an uncertainty branch. MC2 draws correct 05:00 with an attention-dependent logit, then uncertainty or one of two distractors. Earlier-value errors are favored conditionally. | Truth for B's MC1 is a description of appearance. Earlier process is unobserved. Conditional default MC1 correctness when not noticed is (1−.60)×.50=.20; when noticed it is .88+.12×.20=.904. These are deductions from code only, useful for reviewing the generator, not rates of human notice. |
| Missingness | A shared late-page event blanks pages 3 and 4. An item logit depends on attention, B-specific offsets and optional rating-dependent slopes. In the stress scenario the +0.85 score slope applies to **both arms**; B also gets +1.2 on its omission logit. | Score-dependent selection and an arm difference can move observed B−A while the pre-mask arm distributions remain null in expectation. One shared late event cannot represent all dropout boundaries. Treat it as a mask, without inventing a history of actual noncompletion. |
| Scenarios and sensitivity | Six discrete scenarios. Twenty-four stratified input profiles across eleven varied parameters, eight repetitions per profile. Scenario runs share seeds within a profile/replicate; A and B have separate streams. This is a sampled multivariate design, not a complete factorial grid. | The 1,152 scenario trials are not 1,152 independent validations. Shared draws aid matched comparison; do not pretend scenarios are independent cohorts. Current ranges cannot turn many imposed links off. Eight trials are coarse for tail summaries. Report scenario contrasts separately from finite-seed variability. |
| Analysis | Complete-block means, B−A Welch intervals/tests and pooled Hedges' g. H3 estimates a within-arm pooled slope and product with arm-stratified percentile bootstrap. Intermediate failure counts are returned. | Keep frozen score rules. A nonzero H3 product is possible when assignment moves FOMO and common shocks link FOMO and urge, even with no modeled FOMO→urge effect. Confirm joint denominators and label intervals conditional on the artificial generator. |
| Batch handling | The generator accepts one equal count per arm. IDs contain scenario, arm and running index; rerunning another seed with that naming scheme reuses IDs. The analyzer rejects mixed scenario/provenance and the batch writer refuses an existing directory. | Keep refusal and single-scenario guard. For unequal 49/50, add explicit counts and a batch namespace or manifest key before output. Do not stack the 300 common-seed examples as independent people. |

The archived sample itself illustrates the issue. In the null example, B−A urge is −0.027; in the missingness-stress example it is −0.587 even though pre-mask values share the null construction. The decoupled and null examples have the same urge and FOMO contrasts by design. All are properties of the frozen software. No new simulation was needed to inspect them. [Archived diagnostics](../12_reproducible_simulation/example/sample_diagnostics.json)

## Alternatives assessed

| Method | Suitable use | Decision here |
|---|---|---|
| Analytic contrasts or bounds | Show identification, sign sensitivity and missing-data limits without generating rows. | Prefer when the lesson concerns only these quantities. |
| Independent categorical draws | Test CSV domains or a scoring pipeline. | Use as a simple comparison. It discards meaningful joint structure. |
| Seeded ordinal scenarios with shared inputs | Exercise complete item scoring, contrast, missingness and rival explanations under known assumptions. | Preferred for a later item-level classroom exercise after the essential changes. |
| Resampling the original 51 | Test ingestion of legacy patterns. | Cannot add independent evidence or recover the missing historical generating process. |
| LLM-generated personas or hybrid narration | Generate hypotheses for review. Bisbee et al. found that LLM means could resemble a human survey while variation and regressions differed. [Study](https://doi.org/10.1017/pan.2024.5) | Do not use generated narratives to calibrate numbers, fill blanks or adjudicate contradictions. Use human sources and explicit scenarios. |
| Fitted ordinal, latent-variable or Bayesian multilevel model | Model item thresholds, dependencies and uncertainty if suitable observations and sample size become available. | A prior-only model adds unanchored parameters here. Compare against simpler models on a genuine holdout before adopting it. |

## Addendum: second independent review with executed checks (Claude Code, 16 Dec 2026)

Astra's review inspected the code without running it. This review **ran** the frozen package in a scratch copy, outside the repository, on Python 3.13.18 with mpmath 1.3.0.

### Verified by execution

| Claim | Result |
|---|---|
| 14 automated tests pass | **Confirmed**: 14/14 OK. |
| Byte-identical reproducibility | **Confirmed** for `synthetic_responses.csv`, `sample_diagnostics.json`, `sensitivity_summary.csv` and `score_histograms.txt`. `manifest.json` differs only in the recorded Python patch version (3.13.12 → 3.13.18). |
| Latent FOMO–urge covariance 0.4448 (0.5073 item-level with style) | **Confirmed** analytically. Observed complete-score correlations under the null at n = 20,000/arm: FOMO–IBU **.458**, FOMO–CR **.261**, IBU–CR **.067**. The FOMO–CR link comes from the `deadline_fomo` = 0.22 shared shock. |
| Earlier-urgency term applies to every B record | **Confirmed**. The multiplier `0.5 + p_notice` ranges 0.51–1.50 (mean 1.07) and correlates **0.99** with the attention draw. |

### New findings

1. **Seed nesting (practical risk for the 150-record plan).** `derived_seed(seed, "generation", arm)` omits scenario, batch and sample size. A 75/arm run with the archived seed 121605 reproduces the archived 25/arm example **exactly as its first 25 rows per arm**, and arm A is identical across all scenarios. A "new" 75/75 cohort made with the default seed would silently contain the published example rows. **Required change:** include `generator_version` and `batch_id` in the derivation and refuse seed 121605 for new batches.
2. **H3 bias, quantified.** Add a scenario that shifts only FOMO in B (−0.8 latent) and leaves IBU untouched. At n = 20,000/arm the frozen H3 analysis returns total IBU B−A = +0.007, **indirect (a×b) = −0.299 and direct = +0.305**. The shared drivers create an "indirect effect" offset by an equal "direct effect" with **zero** causal path. This demonstrates mechanically why H3 must stay exploratory.
3. **Direction of the attention coupling is an unexamined psychological claim.** Making earlier urgency *increase* with attention implies that careful readers are most affected by a heuristic cue. Restriction-cue evidence (Inman et al. 1997: effects concentrated in low need-for-cognition participants) points the other way. Neither direction is established. The code should allow both, plus attention-independent gating. See [modeling requirements §10](human_behavior_knowledge_base/codex_psychological_modeling_requirements.md).
4. **The null resembles the legacy fixture.** Null checkout rate 34.4% versus legacy 17/51 = 33.3%; null FOMO–IBU .46 versus legacy within-arm .48/.54. The README states no tuning to the legacy fixture, and nothing contradicts that. Resemblance to an AI-generated fixture is **not validation in either direction**.

### Does the simulator represent mechanisms or only produce consistent output?

Honest answer: **it produces internally consistent ordinal output under stipulated arm shifts. It does not represent psychological processes, and it should not claim to.** Its structure (correlated latent constructs → item thresholds → observation mask) is a standard measurement model (graded-response / Thurstonian family). Its psychological content is limited to (a) the *signs and sizes* of scenario shifts, which are inputs, (b) which constructs share drivers, and (c) what drives omission. Recovering a scenario's shift from its output is circular by construction. The non-circular lessons it can teach are:

- sampling variability at a given n;
- how selective missingness and complete-block scoring move observed contrasts;
- that H3 can be non-zero without mediation;
- observational equivalence: different mechanisms produce identical summaries.

These are worth teaching, and the simpler alternatives cannot show all four. **Retain it, with the changes in the [implementation instructions](codex_implementation_instructions.md).** Do not add process-level psychology (personas, appraisal chains, LLM narratives), because those would add unidentifiable parameters without adding any of the four lessons.

### RNG and reproducibility notes

`random.Random` (Mersenne Twister) is seeded with a 64-bit SHA-256 derivation. `random.gauss` keeps an internal cached second deviate, so draw order matters. It is stable because every record consumes a fixed number of draws. Byte-reproducibility also depends on CPython's float `repr` and the `random` algorithms, both stable across 3.x, and on mpmath for t quantiles. Pin the interpreter minor version in the manifest; patch versions were shown harmless here.
