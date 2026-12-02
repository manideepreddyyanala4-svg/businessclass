# Published Google Forms audit

2 December 2026. The two direct responder pages were opened without filling fields. Their embedded published definitions were inspected, including all four sections, routes, choices, anchors and shared confirmation message. The direct URLs, IDs and contact details are omitted from these notes to preserve one-link allocation. The browser session did not submit or exercise the allocation app.

| Element | Verified on A and B | Assessment |
|---|---|---|
| Landing text | Fictional Asia University classroom exercise, voluntary, approximately 5–7 minutes subject to pilot, no payment, optional questions allowed, academic/group use, withdrawal caveat, study contact | Confirm approved account, privacy and identifier wording. The first-page Google prompt offers sign-in to save progress. It did not block opening the direct links. |
| Consent | Required Yes-only item with instructions to close if declining | Differs from reviewed Yes/No format. Closing leaves no submitted response. Confirm the approved consent and data retention wording. |
| Eligibility | Four required individual Yes/No questions, with no per-item routing. A separate required confirmation controls navigation. Its Yes continues and its No finishes via submission route. | **Blocking defect.** An earlier No can contradict final Yes and still reach the stimulus. “End” may submit screen answers. No routing behavior was triggered in this audit. |
| Demographics | Six optional items before stimulus: age, gender, residence, nationality/origin, education and recent online purchase frequency | Departure from review order. Free text for age/residence/origin needs validation in export and can increase identifiability in small cells. |
| Participation code | Required editable text. Blank on the unprefilled direct pages. | Expected for direct URLs. Live generation, code recovery and wrong-arm handling still need isolated verification. |
| Second page | Matched scenario, 2:00 PM / 2:04 PM, clock vs countdown instructions, currency, image entry in each form, four FOMO and three urge items | Source asset OCR and pixel diff confirm the intended image pair. Published definitions have distinct image references with the same dimensions metadata. Prior audit reported visible pictures match. This pass did not render later live pages or verify mobile readability. |
| Response scales | All 11 items have 1–7, with “Strongly disagree” and “Strongly agree” endpoints. All optional. | Matches audited instrument. A missing rating makes its construct score missing under the manuscript rule. |
| Third page | Optional simulated checkout/leave question, then four optional credibility questions | Matches order. Checkout measures hypothetical action. Credibility is about deadline information. |
| Fourth page | Optional timer comparison and current remaining-time recall | Same visible choices and order. MC1 has a different serialization of default option metadata, with no observed wording, requiredness or routing difference. |
| Debrief | Both published definitions have the same confirmation text; explains varied timer histories, fictional offer, unknown change moment and no purchase | Earlier audit reported an A/B difference, which this readback did not reproduce. Content differs from the original review draft. The observed shared confirmation also applies to submission from the screen-out decision. |
| Response destination | Newest named A/B workbooks found and headers read | Exact current backend-to-tab linkage requires an isolated dry run or approved owner-side metadata inspection. |

## Stimulus cross-check

The two locally embedded PNGs are 1,000 × 1,360 pixels. OCR read Brand A wireless earbuds, Bluetooth, USB-C, six hours of playback, NT$999 original price and NT$699 offer price in each. A showed 14:00/09:00, B 14:00/01:00, and both 14:04/05:00. Pixel differences were confined to a box at x=626–663 and y=1014–1062, around the first countdown digit. No raw stimulus files were added to GitHub.

## Change classification

- **Required for release:** Prevent contradictory eligibility from entering the main study, establish acceptable screen-out handling, verify a current anonymous response route and approved consent, and lock a repeatable mapping of both current export schemas.
- **Professor approval:** Pre/post-assignment screening, demographics order, consent/debrief revisions, code linkage and its privacy disclosure, and any sample or construct change. Preserve a log and version dates before collecting or combining data.
- **Optional once those are resolved:** A device readability check, spelling and typography cleanup, and clearer explanations of clock time and pricing if already covered by the approved wording or separately approved.
