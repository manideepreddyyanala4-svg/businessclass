# Validation report: V2 batch V2B1

Machine-readable results: [`output/validation_results.json`](output/validation_results.json) (38 checks) and [`output/workbook_check.json`](output/workbook_check.json) (16 checks). Acceptance tests: `test_v2.py` (10 tests). **Everything passed.** Python 3.13.18, mpmath 1.3.0; the independent recomputation used pandas 3.0.5, numpy 2.5.3 and scipy 1.18.1.

## 1. Order of operations (integrity)

| Step | Evidence |
|---|---|
| Generator, tests and frozen parameters written; tests run on seed 424242 only | `test_v2.py` |
| `PREDECLARATION.md` committed and pushed **before** generation | Commit `c1b5df6` |
| Single primary run | `output/manifest.json`. Stage hashes: profiles `21338aa5…`, assignment `821325f3…`, records `3abb55f1…` |
| No re-run with different settings | The manifest's source hashes match the committed predeclaration. The two independent reruns used identical settings and produced byte-identical outputs. |

Post-generation fixes touched only reporting code (`validate_v2.py`, `build_workbook.py`, `check_workbook.py`). None changed the generator, parameters or records:

1. A checker bug (NumPy booleans) mislabelled matching statistics as failures.
2. Seeds are now stored as text in Excel.
3. Print layout.
4. The `.xlsx` is marked binary in `.gitattributes`.
5. A covariate-balance check was added.

## 2. Requested audit items

| Requirement | Result |
|---|---|
| Exactly 150 new records | PASS: 150 |
| Exactly 75 per condition | PASS: 75 A, 75 B |
| Zero blank outcome cells | PASS: 0 of 2,100 (14 fields × 150), in the CSV and in all three record sheets |
| Valid response domains | PASS: every value is in the archived option lists; field order fixed |
| Unique synthetic identifiers | PASS: 150 unique record IDs and 150 unique profile IDs |
| No accidental duplicates | PASS: 0 duplicate profile configurations; 0 repeated 14-answer vectors |
| Correct scoring | PASS: complete-block means recomputed for all constructs and rows; workbook score columns equal |
| Statistical accuracy | PASS: Welch diff/CI/p and Hedges g agree with scipy to ≤ 5e-14; alpha agrees exactly; H3 a×b equals OLS (IBU ~ Z + FOMO) to 6e-17 |
| Reproducibility | PASS: two independent reruns gave 11/11 CSV/JSON files byte-identical, including the manifest. Assignment is reproducible from the seed. The workbook rebuild is identical cell for cell. |
| Original 51 and prior research unchanged | PASS: legacy CSV byte-identical to commit `0d265be`; `git status` clean for every folder outside 14 at validation time. Afterwards the project root `README.md` received one index row pointing to folder 14; no research file changed. |
| No fabricated participant information | PASS: no consent, timestamp, demographic, participation-code or exclusion fields exist |
| Synthetic labelling | PASS: `data_status = SYNTHETIC_CLASSROOM_SIMULATION_V2` on every record; red disclosure banner on all 11 sheets |

## 3. Analyzer calibration (false-positive rate under the null)

The 200-seed replication showed a 9.5% null false-positive rate for CR. To test whether the frozen Welch test misbehaves with these discrete scores, 2,000 further null samples (75/75) were run:

| Outcome | Rate of p < .05 | 99% band around .05 |
|---|---|---|
| IBU | 4.35% | 3.74–6.26% |
| FOMO | 4.70% | 3.74–6.26% |
| CR | 5.95% | 3.74–6.26% |

All are calibrated. The 9.5% was chance in 200 draws.

## 4. Randomization balance (descriptive)

Standardized mean differences (B − A) of pre-display profile values:

| attention | product appeal | spending room | agreement | loss reactivity | temptation reactivity | deadline trust |
|---|---|---|---|---|---|---|
| **−0.271** | −0.072 | −0.047 | −0.213 | +0.057 | +0.241 | +0.158 |

This is chance imbalance, as expected in a 75/75 randomization. Re-randomizing after looking would be result-driven, so it was not done. Classroom implications:

- B profiles are on average less attentive, so fewer of them "compare the visits". This weakens the noticed-gated components C3/C4 and strengthens the C1 term, which is gated toward less deliberative profiles.
- B's higher temptation reactivity pushes B urge up; its lower agreement tendency pushes all B ratings down.

Section C of `results.md` shows how far single samples vary for this reason.

## 5. Compliance with the independent scientific review (13 · Codex instructions)

| Requirement | Status |
|---|---|
| A0 V1 package untouched; no Google Forms; nothing chosen after seeing statistics | Met |
| A1 new folder 14, versioned config, predeclaration before run | Met (`c1b5df6`) |
| A2 batch-scoped streams; reserved seeds refused; separate extra stream | Met; test A8.2 |
| A3 gated components; required scenarios | Met. `kb_mixture`, `null`, `carryover_dominant`, `distrust_dominant` and `fomo_only` are included. The review's illustrative `dynamic_scarcity` and `lapsed_deadline` are folded into `kb_mixture` as C2/C6 and C4 rather than run separately (documented deviation). |
| A4 shared-driver switches | Met (`shared_drivers_off` variant) |
| A5 explicit counts, batch IDs | Met |
| A6 legacy completion tool | Not applicable: the user chose not to reuse the 51 |
| A7 mixed-provenance file | Not applicable: no pooling |
| A8 acceptance tests | 8 of 9 apply; all pass (A8.8 not applicable) |
| A9 report contents | Met (`results.md`, workbook) |
| A10 claims checklist | Met (Overview and Limitations sheets) |
