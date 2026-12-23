# Review round 4 — Reviewer D (machine-learning monitoring; novelty check)

**Recommendation before revision:** major revision (novelty)

| # | Comment | Response | Change |
|---|---|---|---|
| D1 | The e-process, IPW increments and active labelling are known (Podkopaev & Ramdas 2022; Xu, Karampatziakis & Mineiro 2024). What is new? | We do not claim new statistical building blocks. New are the formulation of OPV as an anytime-valid total-error test with a reference budget, its chemometric instantiation with PLS diagnostics, and the pre-registered real-data benchmark with long-horizon and specificity findings. | §1 now has an explicit paragraph on how risk tracking, active RCPS and conformal martingales differ from OPV. The novelty map is in supplementary/literature/literature_matrix.md. |
| D2 | Why not include Podkopaev–Ramdas risk tracking as a baseline? | Their method tracks the target risk with confidence sequences from labels on all or a fixed fraction of samples and compares it with a source-risk bound plus a tolerance. With a fixed limit p₀ and uniformly sampled labels, the closest analogue in our framework is AV-U (a betting test on label-observed exceedances). AV-U is reported throughout; a separate re-implementation was not added. This is noted as a residual risk. | §1 differentiation paragraph. |
| D3 | The literature matrix attributes the NeurIPS 2024 active RCPS paper to the wrong authors. | Verified against OpenAlex: authors are Xu, Karampatziakis & Mineiro. Corrected (the bibliography was always generated from the verified record). | literature_matrix.md row 2. |
| D4 | Claims of "first" need hedging. | Text says "to our knowledge"; the search log is supplied. | No change. |
