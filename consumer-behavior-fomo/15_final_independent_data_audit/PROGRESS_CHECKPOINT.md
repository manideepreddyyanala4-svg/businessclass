# Progress checkpoint — final independent data audit (folder 15)

Audit date: 16 Dec 2026. Branch: `claude/beautiful-thompson-u8kqcs`.

## Completed so far

1. **Repository reconciliation.** `origin/main` = `2be6905`. The five later commits (`d09a6f1`, `da5d9d1`, `4cc4471`, `c1b5df6`, `2588b73`) existed only on `origin/claude/vibrant-bohr-o3ht47`, a linear descendant of `main`. The working branch was fast-forwarded (no rewrite, no force-push). All five reported commit hashes exist.
2. **Missing external sources.** The professor PDFs ("CBR Survey Research Writing Instructions 2026.12.17.pdf", "Final Paper Presentation 2026.12.17.pdf") and the original historical workbooks (`AI_SIMULATION_v2_FOMO_Form_A/B_Responses.xlsx`) are not in the repository or container. The user's only attached computer is a Windows laptop that cannot serve a cloud session. Only the SHA-256-pinned outcomes-only CSV projection of the historical workbooks exists.
3. **Provenance of the 150-record run.** All 7 source files (generator, parameters, analysis, runner, questionnaire, requirements, predeclaration) are byte-identical at predeclaration commit `c1b5df6`, in `output/manifest.json` and in the current tree.
4. **Reproducibility.** A fresh run of `study_v2.py` (Python 3.13.18, mpmath 1.3.0) reproduced all 11 output files byte-for-byte, including the manifest.
5. **Historical counts.** 51 records (26 A, 25 B); 13 blank outcome/check cells in 10 records; 701 nonblank cells. No record has two blanks inside one rating block.
6. **Reporting error located.** `14_classroom_simulation_v2/results.md` §B claims a "significant negative" urge contrast; its own table gives distrust_dominant urge −0.342, p = .135.

## Next

Independent statistics; record-level audit; generator audit; predeclared historical completion; Excel deliverables; reports.

## Update (statistics, audit, completion, sensitivity done)

7. **Independent generator check.** NumPy re-implementation of the documented equations regenerates all 8,400 cells (4 scenarios) from stored draws; traces match to 9e-16.
8. **Independent statistics.** 1,578 reported quantities verified, 0 differences (`outputs/verification_table.csv`). statsmodels agrees. Frozen bootstrap CI replayed exactly; independent PCG64 bootstrap CI [−0.327, 0.073].
9. **Reporting errors in `14/results.md`:** (E1) "significant negative urge contrast" (distrust urge p = .135); (E2) "FOMO and CR are more negative than expected rating-scale values" (CR −0.430 is less negative than −0.571); (E3) CR alpha ".754 / .771" should be ".753 / .767". Also: validation claimed alpha agreement but never checked CR alpha.
10. **Record audit.** Workbook = CSV for all cells; scores rounded to 4 dp in workbook; no duplicates; no straight-liners; assignment random (runs p = .41; Hotelling p = .39). Predictive check: 1 of 39 statistics outside the generator's central 95%.
11. **Simulation claims.** Replication summary reproduced exactly; 120 replicate contrasts regenerated; independent null calibration 4.75% / 5.05% / 5.05%; H3 teaching artifact reproduced.
12. **Historical completion (predeclared, commit e901d2d before running).** 20 donor + 20 arm-only completions; ledger 520 rows; FOMO p < .05 in 17/20 donor completions (display copy m = 1: p = .059); CR significant in all; IBU null in all; H3 CI excludes 0 in 19/20.
13. **Sensitivity S1–S4.** IBU null and FOMO n.s. throughout; CR p = .035 / .083 (S1) / .042 (S2) / .035 (S3) / .009 (S4).

## Next

Excel deliverables, figures, reports, handover, hashes.

## Scope correction (user, 16 Dec 2026) — data only

Final deliverables: `excel/FOMO_150_SYNTHETIC_AUDITED.xlsx`, `excel/FOMO_HISTORICAL_51_COMPLETED_SYNTHETIC.xlsx`, `VALIDATION_LOG.md`. All cells re-opened and verified (`outputs/deliverable_verification.json`, 0 failures). Paper, slides, publication tables, extended reports and professor-requirement files were cancelled; figures committed earlier (`figures/`) are not maintained further.
