# 14 · Classroom simulation V2: 150 new synthetic consumer profiles

> **All 150 records are SYNTHETIC classroom simulation output** from a seeded model with stated assumptions. They are not real consumers or students and do not estimate human responses. The historical 51 records were not reused; they are analysed separately.

**Workbook:** [`FOMO_150_NEW_SYNTHETIC_SIMULATION.xlsx`](FOMO_150_NEW_SYNTHETIC_SIMULATION.xlsx) (11 sheets: Overview, Profiles_150, All_Records_150, Condition_A_75, Condition_B_75, Questionnaire_Dictionary, Assumptions_Provenance, Statistical_Analysis, Historical_51_Separate, Data_Validation, Scientific_Limitations).

## Headline (synthetic, scenario `kb_mixture`, 75 A / 75 B)

| Outcome | B − A | 95% CI | p |
|---|---|---|---|
| H2 urge (primary) | +0.004 | −0.442 to 0.451 | .984 |
| H1 FOMO (secondary) | −0.293 | −0.752 to 0.165 | .208 |
| Credibility (exploratory) | −0.430 | −0.830 to −0.030 | .035 |

The same 150 profiles give urge B − A = +0.77 (p = .001) if earlier urgency is assumed to carry over, and −0.34 if distrust is assumed to dominate. **The result is set by the assumption, not discovered.** Full results: [results.md](results.md).

## Files

| File | Purpose |
|---|---|
| [PREDECLARATION.md](PREDECLARATION.md) | Frozen design, scenario, seeds and rules; committed before generation (`c1b5df6`) |
| [methodology.md](methodology.md) | Approach choice (generator vs LLM), profile model, mechanisms, reproduction steps |
| [results.md](results.md) | All statistical results, comparisons, replication, H3 demonstration, historical 51 |
| [validation_report.md](validation_report.md) | Audit of every requirement, calibration, balance, review compliance |
| `parameters_v2.json`, `questionnaire.json` | Frozen parameters; archived instrument (unchanged copy) |
| `simulate_v2.py`, `analysis.py`, `study_v2.py` | Generator; frozen analysis (V1 verbatim); runner |
| `test_v2.py`, `validate_v2.py`, `build_workbook.py`, `check_workbook.py` | Acceptance tests; independent audit; workbook builder; cell-level workbook audit |
| `output/` | `profiles_full_draws.csv` (150 profiles, every random value), `assignment.csv`, `synthetic_records_150.csv`, `premask_records_150.csv`, `profile_traces.csv`, `comparison_*_records.csv`, `replication_contrasts.csv`, `statistical_results.json`, `manifest.json`, `validation_results.json`, `workbook_check.json` |

## Reproduce

Commands are in [methodology.md §7](methodology.md). Outputs are byte-identical on Python 3.13 with mpmath 1.3.0; the workbook is identical cell for cell.

## Suggested classroom disclosure

> "These results come from a reproducible offline simulation of 150 hypothetical profiles. All treatment effects, correlations and response probabilities were specified by us from published theory and analogies, not estimated from people. The same profiles give opposite conclusions under different assumptions. The historical 51 AI-generated records are shown separately."
