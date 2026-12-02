# Offline validation · 2 December 2026

Run `python3 consumer-behavior-fomo/09_form_validation/validate_offline.py` from the repository root. The test reads the two existing fixture CSVs plus the new column dictionary. Every source record must carry SYNTHETIC_TEST_DATA. All code values used for testing are offline-only. Legacy fixtures lack participation codes, so test-only values are derived from their mock IDs. The fixtures use short Yes/No gate values; the test expands these to the exact deployed labels before export.

| Check executed | Observed result |
|---|---|
| CSV position and string handling | All 18 original and 20 deep-research records round-tripped via the appropriate 124- or 43-column layout under two intentionally different mock bindings. All mapped fields matched, including missing entries. |
| Scoring | On SYN-01, FOMO = 6.25 and urge = 19/3. SYN-14 lost only its incomplete FOMO score. Blank block returned missing. Values 0, 8, 2.5, 12 and text triggered errors. |
| Screening | Exhaustive Yes/No/blank combinations for consent, four screens and gate (729 cases) passed. Only the all-affirmative pattern qualified. The two fixture screen failures were detected. |
| Code reconciliation | A unique issued code in the correct arm passed. Wrong-arm, duplicate, missing and unknown codes failed. This is quarantine behavior, not an automatic exclusion decision. |
| Damaged exports | Both schemas rejected reordered headers, shortened rows, absent binding and populated alternate duplicates. The importer requires an explicit complete binding. |
| Offline reservation function | The original November 22 source function ran in Node with isolated mock services and fake slots. Invalid token, closed state, unavailable lock and prefill error did not issue a slot. Same-token retries reused it; a new token could issue another. Capacity reached 50, then a fresh token got “full” while an old token still recovered its slot. |

All five Python test groups passed. The separate Node check exercised the original function with ledger validation and URL generation stubbed. It did not simulate real Google locks, remote write failures, browser navigation or storage permissions. See [assignment audit](random_assignment_audit.md). No production analysis executable was among the 39 baseline files; this validator exercises preparation and scoring. Inferential models were reviewed against the manuscript, not fitted to fixtures. These tests cannot establish which duplicate columns the live backend writes.

To repeat the isolated reservation test with the private source available locally, run `node validate_assignment_offline.cjs /path/to/FOMO_One_Link_A_B_First_Page_INSIDE_FORMS_20261122.gs` from this directory. The inspected source SHA-256 was `1e3cbd33a1be0a1e70f013f38b542484e5f984a2770a618b7b9bf573865b85aa`.
