# Journal comparison (internal; ≥10 candidates)

## Method
The user's binding constraint was *final acceptance* in under 72 days. Publisher "first decision" figures cannot be used for that, because they include desk rejections and are a different quantity. I therefore measured **submission→acceptance from article-level history dates**:
* PubMed `<History>` received/accepted dates (`evidence/pubmed_turnaround.py`), research articles published 2025-07-01 → 2026-12-31, up to 400 most recent per journal;
* Crossref `assertion` received/accepted for Springer titles (`evidence/crossref_turnaround.py`). Elsevier does not deposit these fields in Crossref, and ScienceDirect blocks automated access, so Elsevier titles that are not in PubMed (e.g., Knowledge-Based Systems, Expert Systems with Applications, Information Fusion, Computers and Electronics in Agriculture, Chemometrics and Intelligent Laboratory Systems) **could not be verified** and were not selected.

Caveat: only accepted papers carry acceptance dates, so these figures describe how long *accepted* papers took. They say nothing about acceptance probability.

Full table: `evidence/turnaround_table.md` (81 journals). JCR 2025 figures for Chemistry, Analytical: `evidence/JCR2025_ChemistryAnalytical_UCM.pdf`, a university's export of the Clarivate JCR table. Clarivate itself requires a login.

## Short-listed candidates
| Candidate | Publisher | JCR 2025 | Median subm.→acc. (all) | Topic-matched median | Fit | Decision |
|---|---|---|---|---|---|---|
| **Talanta** | Elsevier | Q1, JIF 6.7 | 71 d (50.7 % ≤72) | 74 d (46.9 % ≤72) | High: publishes NIR/chemometric reliability work, incl. recent conformal NIR intervals | **Selected** |
| Analytica Chimica Acta | Elsevier | Q1, JIF 6.1 | 64.5 d (62.3 % ≤72) | 86 d (37.7 % ≤72) | High | Runner-up: slower for topic-matched papers and lower JIF |
| Analytical Chemistry | ACS | Q1, JIF 7.3 | 108.5 d | – | High | Rejected: too slow |
| Anal. Bioanal. Chem. | Springer | Q2, JIF 4.1 | 67–70 d | – | High | Rejected: not Q1 |
| Chemometr. Intell. Lab. Syst. | Elsevier | Q2, JIF 3.8 | not verifiable | – | Very high | Rejected: not Q1 |
| Spectrochim. Acta A | Elsevier | not verified | 76 d | – | Medium | Rejected: slower; quartile unverified |
| J. Am. Med. Inform. Assoc. | OUP | not verified | 118 d | – | Low | Rejected: slow, scope |
| Bioinformatics / Brief. Bioinform. / GigaScience | OUP | not verified | 157.5 / 130 / 197.5 d | – | Low | Rejected: slow, scope |
| Computers in Biology and Medicine | Elsevier | not verified | 123 d | – | Low | Rejected: slow |
| Artificial Intelligence Review / Machine Learning / DMKD | Springer | not verified | 189 / 202 / 258 d | – | Medium | Rejected: slow |
| Complex & Intelligent Systems / J. Big Data | Springer | not verified | 143 / 230.5 d | – | Medium | Rejected: slow |
| Water Research | Elsevier | not verified | 90 d | – | Low | Rejected: scope, >72 d |
| Scientific Reports | Springer Nature | not verified | 142 d | – | Medium | Rejected: slow |
| Frontiers in Public Health | Frontiers | not verified | 68 d | – | None | Rejected: scope; publisher excluded by user preference |

JIF is listed only where it was verified from the JCR table. Rows marked "not verified" were eliminated on turnaround or scope before JIF verification mattered.
