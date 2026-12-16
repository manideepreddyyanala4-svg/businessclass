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
