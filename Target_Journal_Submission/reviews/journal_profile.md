# Journal profile: Talanta (Elsevier)

Compiled 2026-12-24 for the internal, AI-assisted review of the AV-OPV manuscript. **These are simulated internal reviews, not the journal's peer review.** Nothing below is a real reviewer comment: Talanta does not publish peer-review reports, and none were found (see §6).

## 1. Sources and access

| Source | What it gave | Access |
|---|---|---|
| `journal_selection/selected_journal.md` | Selection, JCR (Q1, JIF 6.7), turnaround (median 71 d overall, 74 d topic-matched) | Local |
| Elsevier journal page, https://shop.elsevier.com/journals/talanta/0039-9140 | Aims and scope, evaluation criteria, journal sections | Read in full (2026-12-24) |
| Talanta Guide for Authors, https://www.sciencedirect.com/journal/talanta/publish/guide-for-authors | — | **Not readable**: HTTP 403 and captcha for automated clients. Its rules are taken from secondary sources below and must be rechecked by the authors. |
| Elsevier generative-AI policy, https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals | AI-use declaration; no AI-generated images (incl. graphical abstracts) | Search summary |
| Third-party guide, https://manusights.com/blog/talanta-submission-guide | Desk-screen practice, single-anonymised review, 8–15 pages | Read; **unofficial, treat as unverified** |
| Europe PMC and OpenAlex APIs | Metadata, abstracts and OA status of the papers in §3 | Machine-read; raw records in `journal_selection/evidence/comparable_papers_talanta.json` |
| University repositories (CC licensed accepted/published versions) | Full text of 7 papers | Read (PDF → text) |
| Elsevier full-text API | Metadata only without an API key | Not usable for full text |

## 2. What the journal says it wants (official text)

From the journal page: Talanta publishes "original research papers, short communications, and critical reviews in all branches of pure and applied analytical chemistry". Papers are evaluated on "the fundamental nature of the study, scientific novelty, substantial improvement or advantage over existing analytical techniques or methods, and demonstrated analytical applicability". The page points to a "CRITERIA section" of the Guide for Authors, which we could not read.

A 2021 mirror of the guide, quoted in search results and **not verified against the current guide**, says routine chemometric optimisation is not novel in itself, chemometric methods need "a unique and substantial advantage over presently known systems", and applying official validation or robustness studies to a routine method is not novelty in itself.

Format rules held in the project (to be rechecked in the live guide):
- abstract ≤ 250 words, unstructured in 143/147 recent topic papers;
- 3–5 highlights of ≤ 85 characters each;
- a graphical abstract, not made with generative-AI image tools;
- Elsevier numbered references;
- data-availability, competing-interest, CRediT and generative-AI declarations.

## 3. Comparable papers accepted in 2023–2027 volumes (21)

FT = full text read from a CC-licensed repository copy; Abs = abstract only (Europe PMC/PubMed). Paper 17 is by the same author group as the manuscript, and its self-citation must be disclosed.

| # | Paper (first author, Talanta vol., year) | Link | Read | Type | Data | Comparisons / statistics (as reported) |
|---|---|---|---|---|---|---|
| 0 | Andries, Vander Heyden: calibration set reduction (OPCS) for PLS (266, 2024) | https://doi.org/10.1016/j.talanta.2023.124943 | FT | Chemometric method | 3 real NIR sets, 12 X–y combinations | Kennard–Stone, Duplex, random; RMSEP; **Wilcoxon signed-rank and t-tests**; 4 figs, 4 tables, 23 refs |
| 1 | Jia et al.: NIR-HSI adulteration of ground beef (276, 2024) | https://doi.org/10.1016/j.talanta.2024.126199 | FT | Application + simple index | 1 experimental set, 75:25 split | GA-BPANN vs others; CV; 6 figs, 2 tables, 43 refs |
| 2 | Ezenarro et al.: measurement-error structure of miniaturised NIR (276, 2024) | https://doi.org/10.1016/j.talanta.2024.126271 | FT | Metrology/chemometrics | 3 devices, 1 sample type | Error covariance; preprocessing; test set; 6 figs, 1 table, 41 refs |
| 3 | Adarsh et al.: LIBS-Raman plastic classification (277, 2024) | https://doi.org/10.1016/j.talanta.2024.126393 | Abs | Instrument + chemometrics | 1 set | 4 classifiers; 4-fold CV; sensitivity/specificity |
| 4 | Gariglio et al.: bloodstain age, NIR vs UV-Vis, "a critical comparison" (278, 2024) | https://doi.org/10.1016/j.talanta.2024.126444 | FT | Critical comparison | 1 experimental set, 4 sessions | PLS; RMSEP/RMSECV; **permutation tests**; data fusion; 6 figs, 2 tables, 43 refs |
| 5 | Xiong et al.: Supervised Factor Analysis Transfer (279, 2024) | https://doi.org/10.1016/j.talanta.2024.126595 | Abs | Calibration-transfer method | 3 real datasets | Compared with existing transfer methods |
| 6 | Wan et al.: drift-resistant multi-component spectral modelling (292, 2025) | https://doi.org/10.1016/j.talanta.2025.127943 | Abs | Chemometric method | Spectrophotometric data | Derivative preprocessing baselines |
| 7 | Yang, Xu, Chu: virtual MIR spectra for plastic blends (292, 2025) | https://doi.org/10.1016/j.talanta.2025.128006 | Abs | Method | Real + virtual spectra, 4 designed experiment groups | PLSR, CNN1D, GAF-CNN2D |
| 8 | Pérez-Ràfols et al.: dual sensing vs chemometrics (294, 2025) | https://doi.org/10.1016/j.talanta.2025.128251 | FT | Comparison | 2 chemical systems | Predicted-vs-expected slopes, R²; 4 figs, 2 tables, 19 refs |
| 9 | Jiménez-Carvelo et al.: instrument-agnostic LF-NMR fingerprints, model updating (297, 2026) | https://doi.org/10.1016/j.talanta.2025.128730 | Abs | Standardisation/transfer | 2 spectrometers, 102 oils | PCA before/after; PLS-DA metrics |
| 10 | Huang et al.: SE-PDS cross-instrument NIR transfer (298, 2026) | https://doi.org/10.1016/j.talanta.2025.129005 | Abs | Calibration transfer | 86 jet fuels, 2 instruments, 16 properties | DS, PDS baselines; RF vs PLS |
| 11 | Serranti et al.: HSI vs FTIR for microplastics, 12-month survey (302, 2026) | https://doi.org/10.1016/j.talanta.2026.129361 | FT | Comparison + monitoring protocol | 11,828 particles, 6 stations | Particle-by-particle agreement; 8 figs, 6 tables, 55 refs |
| 12 | Tong et al.: chemometrics-assisted validation, phytohormones (304, 2026) | https://doi.org/10.1016/j.talanta.2026.129541 | Abs | Validated method | Several plant matrices | Linearity, LOD/LOQ, recovery, precision |
| 13 | Rueda et al.: NIR-HSI compost early-warning tool (311, 2027) | https://doi.org/10.1016/j.talanta.2026.130201 | Abs | Process monitoring | 2 campaigns | PLS (RPD 2.4–3.1), PLS-DA |
| 14 | Saleesongsom, Plancherel, Weiss: nonlinear pH-electrode calibration (312, 2027) | https://doi.org/10.1016/j.talanta.2026.130486 | Abs | Calibration statistics | 24 standards | 7 candidate functions by AICc; **Monte Carlo / all-subsets** |
| 15 | Zhou et al.: online NIR biomass monitoring in fermentation (313, 2027) | https://doi.org/10.1016/j.talanta.2026.130648 | Abs | Process monitoring | 1 process | PLSR/PCR/SVR; RMSEP, RPD, SEP |
| 16 | Bettencourt da Silva: spreadsheet for measurement uncertainty (314, 2027) | https://doi.org/10.1016/j.talanta.2026.130826 | Abs | Metrology tool | Worked examples | Eurachem/CITAC guidance |
| 17 | Bhargav Teja, S DM: group-conformal NIR prediction intervals (314, 2027), **same author group** | https://doi.org/10.1016/j.talanta.2026.130941 | Abs | Chemometric method | 146,873 public spectra, 12 shift scenarios | Classical PLS and conformal baselines; group-level significance reported, incl. non-significant results |
| 18 | Zeytoun et al.: substrate-decoupled EMSC (316, 2026) | https://doi.org/10.1016/j.talanta.2026.131030 | Abs | Preprocessing method | 3 sample types | Conventional EMSC variants |
| 19 | Marafante et al.: uncertainty and bias of stability constants (297, 2026) | https://doi.org/10.1016/j.talanta.2025.128513 | FT | Simulation study | Simulated titrations | Several fitting programs; GUM/Eurachem uncertainty; data on Zenodo; 5 figs, 5 tables, 34 refs |
| 20 | Orsolini et al.: "To SIMCA or not to SIMCA", critical comparison (316, 2026) | https://doi.org/10.1016/j.talanta.2026.131139 | Abs | Critical comparison | Benchmark NIR set + experimental HSI set | Soft PLS-DA vs four SIMCA variants |

Full-text repository copies used: [0](https://biblio.vub.ac.be/vubirfiles/97814157/1_s2.0_S003991402300694X_main.pdf), [1](https://pureadmin.qub.ac.uk/ws/files/588443646/1-s2.0-S0039914024005782-main.pdf), [2](https://irinsubria.uninsubria.it/bitstream/11383/2172636/1/2024_almonds%20error.pdf), [4](https://iris.unito.it/bitstream/2318/2054371/1/1-s2.0-S0039914024008233-main%20-%20open%20access.pdf), [8](https://hdl.handle.net/2445/225967), [11](https://iris.uniroma1.it/bitstream/11573/1767310/1/Serranti_Comparison-of-hyperspectral_2026.pdf), [19](https://iris.unito.it/bitstream/2318/2140164/1/2026_Uncertainty%20and%20biases%20on%20the%20determination%20of%20stability%20constants_Talanta.pdf).

## 4. Norms observed in the comparable papers

These are observations from the papers above, not journal rules.

- **Contribution size.** One method or one comparison, shown on real analytical data. Methods papers (0, 5, 6, 10, 18) propose one algorithm and compare it with 2–4 established alternatives. "Critical comparison" papers (4, 8, 11, 20) are accepted without a new algorithm when the comparison is careful and practically relevant.
- **Datasets.** Usually 1–3 real datasets, often one instrument and one matrix. Three or more datasets is above the norm (0: 3 sets/12 combinations; 5: 3 sets; 17: 4 domains, 12 scenarios). Simulation-only work appears when the question is metrological (19).
- **Baselines.** 2–5, almost always the established methods of the field (Kennard–Stone/Duplex; DS/PDS; SIMCA variants; classical EMSC).
- **Statistics.** Most papers report point metrics (RMSEP, R², RPD, accuracy) without significance tests. When tests are used they are paired non-parametric tests (Wilcoxon in 0), permutation tests (4) or Monte Carlo resampling (14). Repeated seeds, multiplicity correction and pre-registration were not seen in any of the 21. Paper 17 reports group-level significance including non-significant results.
- **Ablations.** Rare as a named section; components are usually compared as preprocessing or variable-selection alternatives.
- **Structure.** Introduction → Materials and methods (or Theory) → Results and discussion (combined) → Conclusions. Then CRediT, competing interests, data availability, acknowledgements, references. Supplementary material is common.
- **Length and display items** (7 full texts). About 5,500–11,500 words of extracted text including references and captions, i.e. 9–15 journal pages. 4–8 figures (median 6), 1–6 tables (median 2), 19–55 references (median 41).
- **Data and code.** 6 of 7 full texts say "Data will be made available on request"; one (19) deposits data on Zenodo. Public code was not seen. Open data and code would be above the norm.
- **Analytical framing.** Every paper states an analytical task (authentication, quantification, process monitoring, transfer) and reports figures of merit in analytical units.

## 5. Likely reviewer and editor concerns (inferred, not real comments)

Inferred from the official criteria (§2), the unofficial desk-screen description (§1) and the papers in §3:

1. **Analytical relevance.** Is it analytical chemistry or general statistics? The contribution must be framed as a fit-for-purpose decision in analytical units (λ, reference-analysis cost).
2. **Substantial advantage over existing methods.** The comparison must include the methods analysts actually use (ISO 12099-type checks, control charts, model-maintenance practice), and the advantage must be stated honestly, including where the method is slower.
3. **Validation on real samples.** Public secondary data are acceptable (17, 0 use public or historical sets), but no prospective deployment is a likely criticism.
4. **Length and focus.** The manuscript is far beyond the typical size (3 studies, 131 units, ~12 baselines, 6 tables, 9 figures, 59 refs, ≈ 8,500 words of main text vs 9–15 pages typical). Editors may ask for a shorter paper.
5. **Accessibility.** Talanta readers are analytical chemists; e-processes, Ville's inequality and betting need a plain explanation and a worked example.
6. **Overlap with the authors' earlier Talanta paper (17).** It must be cited and the difference stated: prediction intervals vs sequential verification.
7. **Statistics.** Reviewers in this field accept RMSEP-type reporting; the manuscript's heavier statistics must be explained, not just stated.

## 6. Peer-review reports

No published peer-review reports were found for Talanta: no transparent-peer-review files are linked in the Europe PMC or OpenAlex records of the 21 papers, and the journal page does not mention them. The unofficial source says Talanta uses single-anonymised review. No reviewer comments are quoted or paraphrased anywhere in this project's review files.

## 7. How the internal reviewers must use this profile

Each reviewer compares the manuscript with named papers above by number and DOI. Examples: statistics with 0, 4, 14 and 17; calibration transfer with 5, 9 and 10; monitoring with 13 and 15; critical comparisons with 4 and 20. Reviewers should not penalise the manuscript for exceeding the norms in §4 unless the excess hurts clarity or focus.
