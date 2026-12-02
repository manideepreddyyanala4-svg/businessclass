# SYNTHETIC_TEST_DATA — fictional offline personas

These constructed records exercise the questionnaire and analysis logic. They are unrelated to actual participants and do not estimate frequencies, effect sizes or statistical power. Use only [the offline CSV](synthetic_test_responses.csv).

| ID | Arm | Scenario |
|---|---|---|
| SYN-01 | A | Price-sensitive and wants a backup pair. Trusts the timer and considers checkout immediately. |
| SYN-02 | A | Already owns a good pair. Believes the deadline and leaves without buying urge. |
| SYN-03 | A | Frequent shopper who expects another promotion. Thinks the countdown looks conventional, but does not rely on it. |
| SYN-04 | A | Trusts the offer and wants it but the price exceeds the budget. Leaves despite temptation. |
| SYN-05 | A | Read quickly on a phone. Missed the first value, clicks checkout to see details, and skips a credibility response. |
| SYN-06 | A | Product appeal dominates. Checkout despite little worry about the deadline. |
| SYN-07 | A | Unsure what constitutes a good price in NT$. Uses the midpoint and skips checkout. |
| SYN-08 | A | Uninterested shopper skips one urge rating and final recall. FOMO and credibility remain scorable. |
| SYN-09 | B | Notices the mismatch and treats it as a sales tactic. Leaves. |
| SYN-10 | B | Notices the mismatch and infers a genuine extension. Believes the new deadline and continues. |
| SYN-11 | B | Disbelief coexists with a fear of losing the discount and strong temptation. Leaves to compare. |
| SYN-12 | B | Missed earlier timer, correctly remembers 05:00, wants the product and continues. |
| SYN-13 | B | Thinks a technical glitch explains the mismatch and has no need for earbuds. Misremembers the latest number. |
| SYN-14 | B | Earlier 01:00 makes the second visit feel like another chance. High loss concern; omitted one FOMO response. |
| SYN-15 | B | Trusts the product value but not the deadline. Continues for details even though the deadline seems unreliable. |
| SYN-16 | B | Limited purchase experience and weak price familiarity. Cannot tell what changed, leaves, and has missing credibility. |
| SYN-17 | A | Screening fixture. No enrollment but final gate Yes. Analyst must flag a contradictory screen, even if outcome cells exist in a real export. |
| SYN-18 | B | Screen-out fixture. No recent purchase and final gate No. Physically blank outcome section. |

## CSV contract and known outputs

- The first field is `data_status`. Every record is exactly `SYNTHETIC_TEST_DATA`. `fixture_type` distinguishes personas, contradictory screening and screen-out tests. IDs are local mock IDs, unrelated to study codes.
- `CONSENT`, `E1`–`E4`, and `GATE` use Yes/No. `FOMO1`–`FOMO4`, `IBU1`–`IBU3`, and `CR1`–`CR4` contain 1–7 or blank. `CHECKOUT` uses CONTINUE/LEAVE, `MC1` uses CONTINUED/MORE_TIME/CANNOT_TELL, and `MC2` uses the displayed timer string or CANNOT_REMEMBER. Empty fields represent unanswered fields.
- Confirm that data typed into files or spreadsheets keeps timer strings such as 05:00 as text. Validate exact column names and type/arm domains before scoring. Never join mock IDs to a ledger or append this table to genuine exports.
- With eligible personas only, known complete counts are A 8/B 7 for FOMO, A 7/B 8 for urge, and A 7/B 7 for credibility. The deliberately constructed B responses yield a higher mean urge than A. That exercises support for an effect opposite to H2. The assignment condition never determines an item score in the analysis code.
