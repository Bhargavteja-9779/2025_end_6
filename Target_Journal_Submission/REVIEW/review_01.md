# Review round 1 — Reviewer A (mathematical statistician, sequential testing)

**Recommendation before revision:** major revision

| # | Comment | Response | Change (location) |
|---|---|---|---|
| A1 | The validity claim "whatever the sampling probabilities" is too loose. State exactly what must be predictable and what must be independent. | Agreed. Validity requires that π_t and κ_t are fixed before y_t is measured and that S_t is randomised independently of y_t. | §2.2: conditions added; filtration defined as everything observed (spectra, decisions, measured references) in §2.1. |
| A2 | Show why W_t is non-negative. | Z_s ≥ 0 and κ_s p₀ ≤ 1 give 1+κ(Z−p₀) ≥ 0. | §2.2 sentence added. |
| A3 | Discounted aGRAPA: are the discounted moments predictable? | Yes, they use only data before t. | §2.2 sentence added. |
| A4 | "1/W_t is an anytime-valid p-value" is wrong; it is 1/max_{s≤t} W_s. | Correct; fixed. | §2.2 and §4.6 step 3. |
| A5 | Wilcoxon with ties/zeros: which convention? Holm over which family? | Zeros dropped (Wilcoxon). Holm within the primary family and within each secondary family; secondary analyses labelled as supporting. | §3.5. |
| A6 | Pre-change false alarms of 0 in Exp-M are uninformative because in-domain rates are far inside H₀. | Agreed; stated explicitly, with validity assessed at the boundary. | §4.1 first paragraph. |
| A7 | The e-CUSUM (detector mode) does not bound the probability of ever alarming. Is this said clearly? | It is stated in §2.4 and repeated in §4.5. | No change needed. |

All comments resolved.
