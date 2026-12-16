# Missing values in the original synthetic fixture

**Primary treatment:** keep every original value and blank, and apply the frozen complete-block rule separately for FOMO, urge and credibility. Other complete blocks and available categorical items remain usable. Treat “Cannot tell” and “Cannot remember” as valid responses. A blank has no recorded answer. No imputation or generation was performed.

| Arm | Blank cells by item | Total blanks / affected records |
|---|---|---|
| A | FOMO1 ×3, FOMO3 ×1, FOMO4 ×2, IBU1 ×1, CR1 ×1, CR2 ×1, MC2 ×1 | 10 / 8 of 26 |
| B | CR2 ×1, CR3 ×1, MC2 ×1 | 3 / 2 of 25 |

## What the original values already determine

For a block with k items and n original records, sum the known ratings, add m×1 or m×7 for its m blank cells, and divide by k×n. This gives the exact attainable extrema of the full-record arm mean while retaining every observed cell. Subtract the upper A bound from the lower B bound for the lower B−A limit; reverse for the upper limit. This is an algebraic sensitivity calculation, with no cells assigned and no sampling assumptions.

| Block | A complete-block mean (n) | B complete-block mean (n) | Full-51 possible A mean | Full-51 possible B mean | Full-51 possible B−A |
|---|---:|---:|---:|---:|---:|
| FOMO | 3.7875 (20) | 3.1400 (25) | 3.6538 to 4.0000 | 3.1400 | −0.8600 to −0.5138 |
| Urge | 4.1200 (25) | 4.0933 (25) | 4.1282 to 4.2051 | 4.0933 | −0.1118 to −0.0349 |
| Credibility | 4.7604 (24) | 3.6630 (23) | 4.6442 to 4.7596 | 3.6400 to 3.7600 | −1.1196 to −0.8842 |

Worked check: A has 104 FOMO item slots, six blank and a known-item sum of 374. Its full-record mean must lie between (374+6)/104 and (374+42)/104. The observed complete-block B−A is −0.6475. The previously reported FOMO Welch p changes from .0828 under the frozen complete-block rule to .0382 with partial-item means. Those methods target different scored cases or scores. Bounds preserve the sign of these **historical synthetic** contrasts but do not bound a human effect, a confidence interval or the result of adding 99 records. [Archived validation figures](../12_reproducible_simulation/validation.md)

## Options for a separate completed teaching copy

| Method | What it assumes or preserves | Decision |
|---|---|---|
| Preserve blanks and show bounds | All observed cells fixed, legal rating options known. No assumption about missingness. | First choice for the audit and primary legacy analysis. |
| Midpoint, group mean, mode, rounding a row mean or setting MC2 to the correct answer | Treats a convenient value or correct answer as the missing response. Can shrink variation, overstate comprehension, create invalid categories or strengthen correlations. | Reject as default. Partial-item means alter the scoring rule instead of completing an observed response. |
| Multiple donor completions constrained to legal options | Other records are plausible donors under specified matching variables. Respects category support; sparse pools, ties and unavailable categories can bias distribution and dependencies. | Practical teaching sensitivity if a complete copy is required. Preserve multiple plausible copies and log donor pool size and fallbacks instead of declaring one truth. |
| Regularized ordinal/categorical multiple imputation | A conditional model predicts missing categories from observed items, arm and relevant auxiliary variables. Standard missing-at-random inference needs conditional assumptions, adequate data, model fit and uncertainty propagation. | Optional comparison. V2 has 51 artificial records, sparse categories and few item-specific omissions. A complex arm-specific model can be unstable or separated. Never fit on generated 99 as if they observed V2's missing mechanism. |
| Pattern-mixture or tipping-point sensitivity | Allows values to be systematically higher/lower than under donor or conditional models. Assumed shifts are unidentifiable. | Pair with domain bounds if substantive results depend on the completion policy. Do not apply numeric shifts to categorical labels. |

**If a fully populated artifact is later required:** restrict to the 13 blank cells of the 14 post-display fields. For ordinal items, assemble donors with that item observed, initially matching arm and similar other answered items in the same block. For MC2, match arm and, when support permits, MC1 category; use a categorical draw from observed legal options, not an assumed correct-answer rule. Predeclare how ties are handled and relax block-distance or MC1 matching before pooling arms. Mark loss of support; if pooling, interpret as a stronger exchangeability assumption and inspect sensitivity. Compare with unconditional arm-only donors. With few donors, use the bounds or explicitly designated stress completions instead of presenting the donor distribution as precise. Never manufacture administrative data.

Freeze a list of completion seeds in advance and retain all copies. For a single display sheet, preselect the first seed and label it illustrative. Keep the originals read-only. For each replacement record original file hash, synthetic ID, arm, item, original blank mask, method/version, replicate, seed, donor or pool rule, selected category and fallback. Assert byte-equivalent original nonblank values and immutable sources. Report raw counts alongside completed contrasts and the spread across completion assumptions. Never pool rows from different completions as extra independent observations. Multiple-imputation comparisons, if used for inference within a declared model, must propagate between-imputation uncertainty. [Sterne et al.](https://doi.org/10.1136/bmj.b2393) · [White et al.](https://doi.org/10.1002/sim.4067)

## Addendum: second independent review (Claude Code, 16 Dec 2026)

**Agreement.** The bounds above are independently reproduced (FOMO B−A full-record range −0.8600 to −0.5138; IBU −0.1118 to −0.0349; CR −1.1196 to −0.8842). Astra's policy is endorsed: keep blanks in the primary analysis; make completions only in a labelled derivative; use multiple donor completions; keep a ledger; never fill MC2 with the correct answer.

**Two specifics Astra did not note**

1. **A blank inside a planted straight-liner.** HIST-V2-A-0024 is all-4 with FOMO1 blank. A donor drawn from other A records will usually *break* the straight-line pattern; a "pattern-consistent" 4 *preserves* a planted careless response. Each choice encodes an assumption about why the fixture was built. Record this cell's completion distribution separately in the ledger.
2. **Asymmetric scope.** 10 of the 13 blanks are in A, including all six FOMO blanks. Any completion therefore moves A more than B. A FOMO contrast in a completed copy is sensitive to the completion rule by construction. Report it next to the legal bounds every time.

### Concrete algorithm for a fully populated *working copy* (later, if authorised)

1. Verify the source CSV SHA-256 against the projection committed at `0d265be`. Abort on mismatch.
2. Mask = exactly the 13 blank cells of the 14 post-display fields. Assert that count.
3. **Ratings:** donor pool = same arm, records with that item observed. Rank donors by L1 distance on the *other* observed items of the same block, take the nearest k = 5, and draw one uniformly with RNG `derived_seed(base, "completion", m, synthetic_id, item)`. If fewer than 3 donors exist, fall back to same-arm unconditional donors and log `fallback = "arm_only"`.
4. **MC2:** donors = same arm with the same MC1 category; fall back to same arm. Draw from observed legal options, including "Cannot remember".
5. Produce M = 20 completions from a predeclared seed list. **Display copy = completion m = 1, chosen before any result is computed.**
6. Report, for every outcome: the original complete-block result, the legal bounds, and the min / median / max of B−A across the 20 completions. Do not pool completions into extra rows. Do not run inferential multiple-imputation pooling on fixture data unless it is labelled as a demonstration.
7. Ledger columns: `source_sha256, synthetic_id, arm, item, original_value(blank), method, version, m, seed, donor_id, donor_pool_size, fallback, imputed_value`.
8. Assert byte equality of all 701 non-blank cells against the source.

### New records

For new generated rows, "zero blanks" is a configuration choice (`missing.item_logit = −∞`, `late_page_probability = 0`). Name it `complete_response_mode` in the manifest and in every table caption: *"Missingness switched off by assumption; real respondents may skip optional items."* It is **not** imputation and needs no ledger.
