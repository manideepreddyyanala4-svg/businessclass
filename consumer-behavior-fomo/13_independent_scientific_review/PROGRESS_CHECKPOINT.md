# Progress checkpoint — independent scientific review (Claude Code session, 16 Dec 2026)

Purpose: let any later model resume without repeating verified work. Update at each stage.

## Stage 1 — recovery and verification (complete)

| Item | Result | How verified in this session |
|---|---|---|
| Repository state | Branch `claude/vibrant-bohr-o3ht47`; latest prior commit `2be6905` (Astra/GPT audit, 17 files, documentation only) on top of simulator `0d265be`. | `git log`, `git show --stat` |
| Astra's work | Committed and readable: audit, simulator review, expansion review, missing-value strategy, methodology, Codex instructions, 9 knowledge-base files. Missing from the requested set: `README.md`, `source_index.csv`, `remaining_unknowns.md`, `recommended_final_methodology.md` (Astra used `final_approved_methodology.md`), `human_behavior_knowledge_base/consumer_perception_and_attention.md`. | File listing and full read |
| Binary originals (V2 workbooks, answer key, stimulus PNGs, manuscript, review PDF) | **Not present** in the repo or this container (git-ignored `legacy/local/`). Astra's and earlier hash/pixel checks are therefore *reported*, not re-verified here. | `find /`, `git log --all -- '*.xlsx' '*.png'` |
| File-name discrepancy | Handover names `FOMO_V2_Customized_Form_A_AI_SIMULATED.xlsx`; the pinned manifest names `AI_SIMULATION_v2_FOMO_Form_A_Responses.xlsx` (+ `..._answer_key_careless_responders.xlsx`). Unresolved which is canonical. | `12_reproducible_simulation/legacy/sources.json` |
| Legacy 51 statistics | All reproduced exactly with independent pandas/scipy code: FOMO A 3.7875 (n20) vs B 3.1400 (n25), p=.0828; IBU 4.1200 vs 4.0933, p=.9479; CR 4.7604 (24) vs 3.6630 (23), p=.0048; H3 a×b = −0.3954 (n45), bootstrap interval spans 0. 13 blank cells in 10 records (A 10/8, B 3/2). Partial-item FOMO p=.0382. Legal full-record bounds match Astra. | scratch script `verify_legacy.py` |
| Planted fixture patterns | Two all-4 straight-liners (A-0024, B-0010); FOMO-incomplete records 6/26 A vs 0/25 B (Fisher p=.023). Consistent with deliberately constructed fixtures (companion "careless responders" key), not a sampling process. | scratch analysis |
| Simulator reproducibility | 14/14 tests pass; batch rerun on Python 3.13.18 + mpmath 1.3.0 gives byte-identical CSV/JSON/TXT outputs; manifest differs only in recorded Python version. | Run in scratch copy, not in repo |
| New code findings | (1) Seed nesting: a 75/arm run with seed 121605 reproduces the archived 25/arm example as its first 25 rows per arm; arm A rows identical across scenarios. (2) FOMO-only shift with zero IBU effect (n=20,000/arm): frozen H3 gives indirect −0.299 and direct +0.305. (3) Earlier-urgency multiplier (0.5+p_notice) correlates 0.99 with attention. (4) Null scenario latent-implied observed corr(FOMO,IBU)=.46, corr(FOMO,CR)=.26. | scratch Monte Carlo |

## Stage 2 — targeted literature on overlooked mechanisms (complete)
Candidates absent from folders 01–13: dynamic scarcity (Worchel et al. 1975; Lynn 1991), deal restrictions as value signal (Inman et al. 1997), strategic waiting / commitment (Coase; Su; Cachon & Swinney), inaction inertia (Tykocinski et al. 1995), accessibility model of emotional self-report (Robinson & Clore 2002), hot–cold empathy gap, hypothetical bias (Murphy et al. 2005), intentions→sales (Morwitz et al. 2007), left-digit pricing, smart-shopper feelings (Schindler 1998), East Asian midpoint responding (Chen, Lee & Stevenson 1995), LLM-simulation validity (Argyle 2023; Gui & Toubia 2023; Hewitt et al. 2024), impulse-buying meta-analyses (Beatty & Ferrell 1998; Amos et al. 2014).

Verified sources are in `source_index.csv` (24 added by Claude). Corrections made during verification: Chen et al. 1995 studied high-school students and found small effects that did not change mean comparisons; the van Putten DOI was corrected; DOIs for Tykocinski 1995, Robinson & Clore 2001 and Schindler 1998 were not confirmed and are cited without links; Amos et al. 2014 effect sizes were not verified.

## Stage 3 — writing (complete)
New: `README.md`, `recommended_final_methodology.md`, `source_index.csv`, `remaining_unknowns.md`, `human_behavior_knowledge_base/consumer_perception_and_attention.md`. Rewritten with Astra's text retained: `codex_implementation_instructions.md` (Part B verbatim). Addenda appended to all other Astra files. `final_approved_methodology.md` marked superseded.

## Stage 4 — verification and commit (see git log)

## If resuming
Nothing in folders 01–12 was modified. The next step belongs to the user: authorise V2 implementation (folder 14) per `codex_implementation_instructions.md`, or present the existing legacy analysis on 17 Dec.
