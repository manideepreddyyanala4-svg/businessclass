# Remaining unknowns

Ordered by consequence. "Resolvable now" means resolvable without new human data.

| # | Unknown | Why it matters | Resolvable now? | What would resolve it |
|---|---|---|---|---|
| 1 | Sign and size of any human B−A effect on IBU, FOMO or CR for this instrument | Every simulated number is a stipulation | No | Independent, approved human data with the exact instrument |
| 2 | Which bundled component (C1–C6) drives any effect | Interpretation of H1/H2 and the paper's discussion | No, not even with human data from this design | New arms: no-history control; explicit "offer extended" banner on B; free-recall coding |
| 3 | Whether a vignette attenuates visceral urge (IBU) more than beliefs (CR) | Determines how informative a null H2 is | No | Vignette versus live-browsing comparison of the same items |
| 4 | Whether readers spontaneously perceive the direction of change, the monotonicity violation or the lapsed deadline | MC1 is prompted and arm-asymmetric | No | Free recall before any timer question |
| 5 | Direction of the attention gradient for earlier urgency (more or less in careful readers) | Simulator structure; competing scenario | No | Process data (eye tracking or recall) plus an NFC measure |
| 6 | Whether the V2 workbooks named in the handover (`FOMO_V2_Customized_...`) are byte-identical to the pinned `AI_SIMULATION_v2_...` files | Provenance of any completed working copy | **Yes**: hash the user's local files against `legacy/sources.json` | The user's local Downloads |
| 7 | Original prompts, model and generator of the historical 51; intent behind each planted pattern | Interpreting blanks and straight-liners | Only if the user still has the ChatGPT conversation | Export of that conversation, archived as provenance (not as evidence) |
| 8 | Stimulus rendering on phones; image hashes | Readability; Astra's hash claim | **Yes**, with the local PNGs | Hash and render the PNGs at common phone widths |
| 9 | Instructor's acceptance of synthetic data for the course deliverable | Integrity and grading | **Yes**: ask Prof. Moslehpour | Written guidance |
| 10 | Real-recruitment blockers (eligibility routing, consent order, export schema) | Any future human study | Partly | See [recruitment readiness](../09_form_validation/recruitment_readiness.md); these are unchanged by this review |
| 11 | Specific effect sizes in Amos et al. 2014; findings of Morwitz et al. 2007; DOIs for Tykocinski 1995, Robinson & Clore 2001, Schindler 1998 | Citation completeness | Yes, with library access | Full-text retrieval |
| 12 | Whether Astra's unread archives (Hmurovic OSF data, Schilling OSF) contain usable row-level data | Source-study reproduction only; not calibration | Possibly | Access when the archives open |

**Not unknown (settled by this review):** the legacy statistics; the 13-blank mask and its bounds; simulator reproducibility on Python 3.13.18; the seed-nesting defect; mechanical H3 bias; planted fixture patterns; power at 25, 50 and 75 per arm.
