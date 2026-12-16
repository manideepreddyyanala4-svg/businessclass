# Offline FOMO classroom simulation

This package generates labeled classroom fixtures for the Asia University earbuds questionnaire. The six scenarios describe what the frozen analysis can produce under different assumptions. The model was neither fitted to people nor tuned to the archived 51 synthetic records. Human calibration is currently unavailable.

Both static histories show Brand A wireless earbuds at NT$699, down from NT$999. At 14:00, A shows 09:00 remaining and B shows 01:00. At 14:04, both show 05:00. Only the earlier countdown digit differs in the archived images. The first time cue and the consistency of the displayed history therefore vary together.

## Run offline

Use Python 3.13.12 and mpmath 1.3.0 to reproduce the published bytes. The sole Python dependency is pinned in `requirements.txt`. If it is missing in a disconnected environment, install its wheel from a local wheelhouse with `python -m pip install --no-index --find-links /path/to/wheels -r requirements.txt`. The simulator and analysis run without network access. Run from this directory.

```text
python -m unittest -v
python study.py batch --out local_runs/reproduction
python study.py analyze legacy/synthetic_v2_outcomes.csv
```

The batch requires a new directory. The [manifest](example/manifest.json) records the source and output SHA-256 hashes, configuration, versions and seeds. A repeat on the pinned runtime should reproduce all five output files byte-for-byte. Edit `parameters.json` for a new hypothetical run and keep the manifest with its outputs.

## Files

| File | Use |
| --- | --- |
| [Methodology](methodology.md) | Design comparison, instrument, evidence, assumptions and conditions that would change the model choice |
| [Validation and limitations](validation.md) | Software results, sensitivity findings and criteria for future human validation |
| [Questionnaire](questionnaire.json) and [parameters](parameters.json) | Published item order and domains, model settings, bounds and seeds |
| [Simulation](simulate.py), [analysis](analysis.py) and [batch runner](study.py) | Generate ordinal responses, apply the frozen plan and run sensitivity trials |
| [Automated tests](test_simulation.py) | Verify domains, scoring, statistics, scenario behavior and provenance |
| [Example responses](example/synthetic_responses.csv), [diagnostics](example/sample_diagnostics.json), [score histograms](example/score_histograms.txt) and [sensitivity table](example/sensitivity_summary.csv) | 300 sample rows, detailed summaries and 1,152 trial summaries aggregated into 144 scenario-profile rows |
| [Historical V2 projection](legacy/synthetic_v2_outcomes.csv), [source hashes](legacy/sources.json) and [projection script](recover_legacy.py) | All 51 outcome rows, published option text, original row order within arm and original blanks |

The original V2 workbooks and companion key were copied byte-for-byte into the local, Git-ignored `legacy/local/` directory with the stimuli and source materials. The originals also remain in Downloads. The repository carries the outcomes-only V2 projection so classroom analysis can be reproduced without copying historical timestamp fields, demographics, consent, eligibility records or linkage codes into Git. To reproduce the projection when the pinned workbooks are available, run `python recover_legacy.py legacy/local local_runs/v2_projection.csv` after creating `local_runs`.

Use the CSVs only in offline teaching and workflow tests. All rows are synthetic and labeled. Keep them out of the real-analysis intake, surveys and recruitment records.

Suggested classroom disclosure

> Results come from seeded offline simulations of hypothetical responses to the Asia University earbuds vignette. All response probabilities and treatment effects were specified for illustration. No human responses were used for calibration, and these results do not estimate how consumers or students would respond.
