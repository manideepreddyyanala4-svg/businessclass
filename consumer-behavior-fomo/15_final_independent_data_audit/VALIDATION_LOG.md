# Validation log: final Excel datasets (16 Dec 2026)

All records are **synthetic** (150) or **AI-generated** (historical 51). None are real participants.

## Deliverables

| File | Contents | SHA-256 |
|---|---|---|
| [`excel/FOMO_150_SYNTHETIC_AUDITED.xlsx`](excel/FOMO_150_SYNTHETIC_AUDITED.xlsx) | 150 records (75 A / 75 B), values identical to `14_classroom_simulation_v2/output/synthetic_records_150.csv`; dictionary, provenance, validation, errata | `c21635f4839bdb62501d37ff24c20998e1c506376fa24430416c781ca50a16ec` |
| [`excel/FOMO_HISTORICAL_51_COMPLETED_SYNTHETIC.xlsx`](excel/FOMO_HISTORICAL_51_COMPLETED_SYNTHETIC.xlsx) | Working copy of the historical 51 with the 13 blanks completed (display copy m = 1), origin flags, 20 replicates, spread, ledger | `0d8f05c360e7c8146da51d4ce2f44b9dee19d1d27ac2ec93fb5beaa5603acaff` |

Originals are unchanged: folder 14 (frozen run and its workbook) and `12_reproducible_simulation/legacy/synthetic_v2_outcomes.csv` (SHA-256 `a17e567c…4c26`, equal to commit `0d265be`).

## 150 synthetic records

| Check | Result |
|---|---|
| Provenance | All 5 generator/parameter/analysis sources equal at predeclaration `c1b5df6`, in the manifest and now; full rerun byte-identical (11/11 files) |
| Generator | Independent re-implementation of the documented equations reproduced all 8,400 cells (4 scenarios) from stored draws |
| Counts, IDs | 150 records, 75 A / 75 B, 150 unique IDs, batch V2B1, scenario kb_mixture |
| Questionnaire cells | 2,100 / 2,100 outcome cells equal the source; all in the archived option lists; 0 blanks |
| Patterns | No duplicate answer vectors; no straight-liners; assignment random (runs p = .41; Hotelling p = .39); 38 of 39 sample statistics inside the generator's central 95% |
| Statistics | 1,578 reported values recomputed independently: 0 differences. Excel-formula recomputation agrees to 4×10⁻¹⁴ |
| **Data corrections** | **None.** No record-level error exists, and regenerating valid responses would break the predeclaration. Only cosmetic fix: the audited workbook computes scores with formulas instead of the original's 4-decimal rounded values |
| Page-1 fields | Consent, eligibility, demographics, timestamp, code and gate are labelled "Not applicable - synthetic simulation"; nothing was invented |

**Reporting errors in `14_classroom_simulation_v2/results.md` (text only; data unaffected; documented in the workbook sheet `Errata_Folder14`):**

1. §B says identical profiles give "a significant negative" urge contrast. Distrust-dominant urge is −0.342, **p = .135**. The significant negative is FOMO (−0.480, p = .041).
2. §A says FOMO **and CR** are more negative than their replication means. CR −0.430 is *less* negative than −0.571.
3. §A gives CR alpha ".754 / .771". Correct: **.753 / .767**. The original validation never checked CR alpha.

**Data-quality limitations (not errors):** human validity is not established, because no same-instrument human data exist. Every effect size is stipulated. The generator has no careless responders and assumes complete responding. CR p = .035 becomes .083 if optional items can be skipped. Simulated CR alpha (.75–.77) is below the closest human benchmark in the project register (.93).

## Historical 51 completed copy

| Check | Result |
|---|---|
| Source and counts | 51 records (26 A / 25 B); 13 blank cells in 10 records, all verified |
| Method | `13_independent_scientific_review/missing_value_strategy.md`; open choices fixed in [`PREDECLARATION_15.md`](PREDECLARATION_15.md), committed in `e901d2d` before any completion |
| Donors | Same arm. Ratings: nearest 5 by L1 on the other answered block items, ties included. MC2: same MC1 category, never the correct answer by rule. No fallback was needed |
| Replicates | 20 seeded completions (plus 20 arm-only sensitivity); m = 1 preselected as the display copy |
| Integrity | 701 / 701 original cells byte-equal in all 40 copies; exactly 13 generated cells, all legal, highlighted orange and commented with donor and seed; 0 blanks |
| Ledger | 260 rows in sheet `Imputation_Ledger` (full 520 in `outputs/historical_completion/imputation_ledger.csv`) |

**Results depend on the completion rule:**

| Contrast | Complete-case B−A | Spread over 20 completions | Note |
|---|---|---|---|
| FOMO | −0.648 (p = .083) | −0.716 to −0.620 | p < .05 in 17 of 20 completions; m = 1 gives p = .059 |
| CR | — | — | p < .05 in all 20 |
| Urge | — | — | null in all 20 |

The generated values are replacements, not recovered answers. Keep the historical records separate from the 150, and never pool them.

## Reproduce

From `15_final_independent_data_audit/code`:

```bash
python historical_completion.py
```

```bash
python build_data_workbooks.py
```

Then recalculate each workbook with LibreOffice and run:

```bash
python verify_deliverables.py
```

Results are written to `outputs/deliverable_verification.json`.
