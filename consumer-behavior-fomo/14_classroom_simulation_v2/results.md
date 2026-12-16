# Statistical results: 150 new synthetic records (batch V2B1)

> **SYNTHETIC CLASSROOM SIMULATION.** These numbers follow from stipulated assumptions plus sampling noise. They do not describe real consumers or students. Machine-readable source: [`output/statistical_results.json`](output/statistical_results.json).

Predeclared scenario `kb_mixture`; 75 A / 75 B; complete-response mode by assumption; frozen analysis plan; bootstrap 5,000 draws.

## A. Primary analysis

| Outcome | A mean (SD) | B mean (SD) | B − A | 95% Welch CI | p | Hedges g |
|---|---|---|---|---|---|---|
| **H2 primary: impulse-buying urge** | 3.627 (1.406) | 3.631 (1.360) | **+0.004** | −0.442 to 0.451 | .984 | +0.003 |
| H1 secondary: purchase-specific FOMO | 3.967 (1.401) | 3.673 (1.441) | −0.293 | −0.752 to 0.165 | .208 | −0.205 |
| Exploratory: deadline credibility | 4.143 (1.214) | 3.713 (1.266) | −0.430 | −0.830 to −0.030 | .035 | −0.345 |

- **H3 (exploratory):** a = −0.293, b = 0.432, a×b = −0.127, 95% bootstrap −0.333 to 0.078 (n = 150 jointly complete). This is an association only; section D shows how one arises without mediation.
- **Reliability (alpha, A / B):** FOMO .830 / .809; IBU .732 / .702; CR .754 / .771.
- **Within-arm r(FOMO, IBU):** A .51, B .38.
- **Hypothetical checkout (not purchase):** continue A 27/75 (36.0%), B 21/75 (28.0%).
- **MC1 (within arm only; not comparable between arms):** A expected option 39/75, "restart" 7, "cannot tell" 29. B expected option 42/75, "continued" 9, "cannot tell" 24.
- **MC2:** 05:00 chosen by A 54/75 and B 50/75. Earlier-value errors: A chose 09:00 ×4; B chose 01:00 ×8. Never-shown value: A chose 01:00 ×2; B chose 09:00 ×0. "Cannot remember": A 15, B 17.
- **Mixed responses** (urge ≥ 5 but leave): A 8, B 8. Urge ≥ 5 with CR ≤ 3: A 4, B 2.

Against the analytic expectation in [PREDECLARATION.md](PREDECLARATION.md) (latent FOMO −0.13, IBU −0.01, CR −0.40), the realised sample has IBU ≈ 0 as expected. FOMO and CR are more negative than their expected rating-scale values (replication means −0.21 and −0.57; see C), which is within ordinary sampling variation.

## B. Same 150 profiles and assignment under other predeclared scenarios

| Scenario | IBU B−A (p) | FOMO B−A (p) | CR B−A (p) |
|---|---|---|---|
| **kb_mixture (primary)** | +0.004 (.984) | −0.293 (.208) | −0.430 (.035) |
| null | −0.004 (.984) | −0.103 (.658) | +0.153 (.440) |
| carryover_dominant | **+0.769 (.001)** | **+0.613 (.008)** | +0.153 (.440) |
| distrust_dominant | −0.342 (.135) | **−0.480 (.041)** | −0.277 (.173) |
| kb_mixture, shared drivers off | +0.107 (.571) | −0.133 (.522) | not computed |

**Identical profiles produce a significant positive, a significant negative or a null urge contrast, depending only on the assumed mechanism.** The data cannot choose between the mechanisms.

## C. Replication: 200 fresh 75/75 samples per scenario

| Scenario | IBU mean B−A [5th, 95th pct]; share p < .05 | FOMO | CR |
|---|---|---|---|
| kb_mixture | −0.015 [−0.373, 0.396]; 6.0% | −0.210 [−0.597, 0.163]; 13.0% | −0.571 [−0.980, −0.170]; 73.5% |
| null | +0.003 [−0.373, 0.413]; 5.5% | +0.012 [−0.360, 0.360]; 5.0% | +0.006 [−0.413, 0.383]; 9.5% |
| carryover_dominant | +0.692 [0.320, 1.138]; 79.0% | +0.713 [0.353, 1.080]; 88.5% | as null |
| distrust_dominant | −0.375 [−0.751, 0.107]; 36.5% | −0.389 [−0.797, −0.017]; 40.0% | −0.409 [−0.807, −0.010]; 46.0% |

The null CR rate of 9.5% in 200 seeds prompted a 2,000-seed calibration. The false-positive rates were IBU 4.35%, FOMO 4.70% and CR 5.95%, all within the 99% band around 5%. See [validation_report.md](validation_report.md).

## D. H3 teaching demonstration (20,000 synthetic records per arm)

| Scenario | a (FOMO B−A) | b | indirect a×b | total IBU B−A | "direct" |
|---|---|---|---|---|---|
| `fomo_only` (B shifts FOMO only; zero effect on urge) | −1.092 | 0.529 | **−0.578** | −0.015 (SE 0.015) | **+0.563** |
| null with shared drivers off | 0.000 | 0.012 | 0.000 | −0.001 | −0.001 |

A sizeable "indirect effect" appears with **no** FOMO → urge path, offset by an equal and opposite "direct effect". It disappears when the shared drivers are removed.

## E. Historical 51 (separate; not part of the 150; blanks preserved)

| Outcome | A n, mean | B n, mean | B − A | 95% CI | p | g |
|---|---|---|---|---|---|---|
| IBU | 25, 4.120 | 25, 4.093 | −0.027 | −0.843 to 0.789 | .948 | −0.018 |
| FOMO | 20, 3.788 | 25, 3.140 | −0.648 | −1.383 to 0.088 | .083 | −0.530 |
| CR | 24, 4.760 | 23, 3.663 | −1.097 | −1.842 to −0.352 | .005 | −0.854 |

H3 a×b = −0.395, 95% bootstrap −0.925 to 0.024 (V1 seed derivation). The 51 records come from an unrecoverable AI generator, contain planted QA patterns and keep their 13 blanks. **Do not pool them with the 150.**
