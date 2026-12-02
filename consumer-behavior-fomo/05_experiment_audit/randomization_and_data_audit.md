# Randomization and data audit

## Current spreadsheet observations

The newest private ledger header contains slot, arm, form URL, issue status, issuance time, browser retry token, participation code and legacy screening/demographic fields. Reading only arm/URL/status confirmed 25 A and 25 B slots: **0 A and 1 B issued**, with **49 unissued**. The issued slot’s purpose and whether it ever belonged to a participant were not verified. A/B direct form URLs matched the roster for these live definitions. Both newest A/B response tabs had **zero populated timestamps in A2:A101**, the available grid in those tabs. These reads establish sheet status at inspection. Older duplicates, hidden/alternate destinations and the Forms response backend were outside that zero-count statement.

| Sheet, row 1 | Nonempty headers | Pattern observed |
|---|---:|---|
| Most recent Form A response tab | 124 | Several complete versions of the questionnaire and an outcome-only block are appended to one timestamp field. |
| Most recent Form B response tab | 43 | Participation code plus an outcome-only block precedes consent, then a newer full block including duplicated code and outcome labels. |

Header repetition is consistent with rebuilding Form items while retaining a spreadsheet. Builder inspection identifies a plausible path, but sheet history was not reconstructed. Export order and participant-facing order are separate. Never use a simple dataframe rename, bare header or a guessed “rightmost wins” rule. Pin each export to form version, item ID if obtainable, section, column position and exact label. Verify active column blocks in approved isolated Forms/Sheets clones or with version-linked owner metadata. Preserve old columns and quarantine unresolved conflicts; coalesce across versions only after demonstrating they represent the same item and verifying the relevant block per row.

## Local assignment logic inspected

1. Setup prebuilds 25 A and 25 B positions and shuffles them. The private allocation order should remain concealed.
2. The entry page asks the assignment routine for the next unissued slot. A script lock protects the reservation and retry lookup. If the same stored browser token returns, the code attempts to reuse its issued slot.
3. It creates a study code and constructs a prefilled response URL without submitting. It then marks the slot issued. The A/B Forms collect consent, screening and optional demographic data afterward.
4. The code and Forms header establish pseudonymous linkage as implemented in this source, despite the manuscript describing unlinked anonymous records. The latest source leaves legacy screening columns unused during reservation. This does not establish whether they are populated by older versions.
5. A renewed browser token can lead to another issue. Forwarding a form link can share a code. Editing the visible code can cause an unmatched or wrong-arm record. A 25/25 issued total gives no guarantee of equal submitted, eligible or scorable outcomes.

| Check | State or rule |
|---|---|
| Actual deployed Apps Script revision, open state, prefill and request retry | Unverified. Source inspection and one prior issuance are insufficient. No slot used by this audit. |
| Form A and B current destinations | Plausible newest matching workbooks; live linkage unproven. |
| Duplicate/unmatched or wrong-arm records | Freeze a rule based on validated codes and original assignment. Review duplicates by protocol rule, not score or condition performance. Log outcomes and preserve original rows privately. |
| Denominators | Distinguish issued, submitted, consented, eligible, matched and complete for each outcome. Preserve group counts without private identifiers. |
| Screening before randomization | Audited protocol places screening first. Code issues slots earlier. Resolve before release. |
| Privacy and retention | Keep workbook exports, form URLs, retry tokens and participation-code joins in approved restricted storage. Strip joined identifiers from the analysis copy. |

No participant-level responses, tokens or assignment codes were copied into this repository.
