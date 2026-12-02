# Response column dictionary

2 December 2026. Newest private response workbooks, tab “Form responses 1”, row 1. A has 124 nonempty headers and B has 43. Every letter below is an observed exact header match. Multiple letters are historical/current candidates. No active block has been selected. A2:A101, the complete timestamp grid below the header, had zero populated cells in each tab. This count excludes older files and the Forms backend.

| Variable | Exact label | A columns | B columns | Expected type | Blank handling |
|---|---|---|---|---|---|
| timestamp | Timestamp | A | A | Timestamp | Investigate row provenance |
| CONSENT | I agree to participate voluntarily. | B, AC, BD, CT | Q | Yes | Cannot establish eligibility |
| E1 | Are you currently enrolled at a university? | C, AD, BE, CU | R | Yes/No | Cannot establish eligibility |
| E2 | Are you 18 or older? | D, AE, BF, CV | S | Yes/No | Cannot establish eligibility |
| E3 | Can you comfortably understand written English? | E, AF, BG, CW | T | Yes/No | Cannot establish eligibility |
| E4 | Have you made at least one online purchase in the last three months? | F, AG, BH, CX | U | Yes/No | Cannot establish eligibility |
| AGE | What is your age in completed years? | G, AH, BI, CY | V | Text, completed years | Keep missing |
| GENDER | What is your gender? | H, AI, BJ, CZ | W | Categorical choice | Keep missing |
| RESIDENCE | What is your country of current residence? | I, AJ, BK, DA | X | Text | Keep missing |
| ORIGIN | What is your nationality or country of origin? | J, AK, BL, DB | Y | Text | Keep missing |
| EDUCATION | What is your current university education level? | K, AL, BM, DC | Z | Categorical choice | Keep missing |
| PURCHASE_FREQUENCY | How many online purchases have you made in the last three months? | L, AM, BN, DD | AA | Categorical choice | Keep missing |
| CODE | Study participation code — please do not change this prefilled value | M, AN, BO, CE, DE | B, AB | Text | Quarantine linkage |
| GATE | I confirm that I agree to participate and meet ALL four eligibility requirements. | N, AO, BP, DF | AC | Routed choice | Cannot establish eligibility |
| FOMO1 | I worry I might miss this discount if I do not act soon. | O, AP, BQ, CF, DG | C, AD | Integer 1–7 | Missing construct only |
| FOMO2 | I feel uneasy about possibly missing this deal. | P, AQ, BR, CG, DH | D, AE | Integer 1–7 | Missing construct only |
| FOMO3 | I am concerned that waiting could mean losing this offer. | Q, AR, BS, CH, DI | E, AF | Integer 1–7 | Missing construct only |
| FOMO4 | I feel anxious that I might miss the chance to get this deal. | R, AS, BT, CI, DJ | F, AG | Integer 1–7 | Missing construct only |
| IBU1 | Seeing this offer gives me a sudden urge to buy these earbuds. | S, AT, BU, CJ, DK | G, AH | Integer 1–7 | Missing construct only |
| IBU2 | I feel tempted to buy these earbuds even though I had not planned to buy them. | T, AU, BV, CK, DL | H, AI | Integer 1–7 | Missing construct only |
| IBU3 | I feel an immediate, unplanned desire to purchase these earbuds. | U, AV, BW, CL, DM | I, AJ | Integer 1–7 | Missing construct only |
| CHECKOUT | If this were a simulated shopping session, what would you do next? | V, AW, BX, CM, DN | J, AK | Categorical choice | Keep missing |
| CR1 | The information about this offer’s deadline seems realistic. | W, AX, BY, CN, DO | K, AL | Integer 1–7 | Missing construct only |
| CR2 | The information about this offer’s deadline seems truthful. | X, AY, BZ, CO, DP | L, AM | Integer 1–7 | Missing construct only |
| CR3 | The information about this offer’s deadline seems trustworthy. | Y, AZ, CA, CP, DQ | M, AN | Integer 1–7 | Missing construct only |
| CR4 | The information about this offer’s deadline seems believable. | Z, BA, CB, CQ, DR | N, AO | Integer 1–7 | Missing construct only |
| MC1 | Comparing the two visits, the countdown timer: | AA, BB, CC, CR, DS | O, AP | Categorical choice | Keep missing |
| MC2 | At the current visit, how much time remained on the offer? | AB, BC, CD, CS, DT | P, AQ | Categorical choice | Keep missing |

Import each CSV positionally, preserving Unicode and duplicate labels. Match the entire header sequence and confirmed destination and form revision. Before scoring, verify which occurrence each current item writes. Owner-side item-response exports keyed by form ID and item ID are an alternative analysis source if spreadsheet binding remains ambiguous. A copied form has new item IDs and can generate a clean destination: a successful clone alone cannot identify active columns in the original. Keep source rows privately, withhold ambiguous or conflicting records, and never infer assignment from comprehension. Use ledger arm (A=0, B=1) only after a unique issued-code and received-arm match.
