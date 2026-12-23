# Review round 13 (after round 12): remaining rejection issues and what was done

Simulated reviewers: R1, chemometrics and food/agricultural NIR; R2, sequential statistics; R3, editor (Talanta). They read the round-12 version.

| # | Issue raised | Severity | Action taken | Evidence | Status |
|---|---|---|---|---|---|
| M1 | (R1) Study 2 used only soil and only KSSL source calibrations; the confirmed result may be specific to one library's error structure. | Major | **Third pre-registration** (PREREGISTRATION_3.md, commit fa587d9, pushed before building): 46 soil units with LUCAS vis-NIR and ICRAF-ISRIC MIR source calibrations. | Table 6; tables/table_rep3_*.csv | **Resolved.** 30/33 harmful soil units faster than both comparators, none slower. |
| M2 | (R1, R3) Soil only; Talanta readers work on food, agriculture and pharma. | Major | Mango dry matter (public data, CC BY 4.0): calibration on 2015–2017, 24 season × instrument units (16 instruments, 2018–2020). | Table 6; Fig. 9 | **Resolved within the available public data.** 12/13 harmful mango units faster, none slower. Tablets and corn remain covered by study 1 only. |
| M3 | (R1) The practitioner's method is an ISO 12099 routine check (bias and SEP), not a Bernoulli CUSUM. | Major | B10 implemented (pre-registered definition): t-test of batch bias and F-test of batch SEP every 20 references, no multiplicity correction. | table_rep3_long.csv; S4 | **Resolved.** 92.6 % false alarms over 20,000 in-control samples (CI 92.2–93.1 %); alarm probability 0.69 in benign units. Fast in harmful units (RMD 383), and this is reported. |
| M4 | (R2) Real time order was tested on one library only. | Minor–major | Mango in-domain pool in real scan-date order (S6), with systematic sampling as a variant. | table_rep3_chrono.csv; Fig. 9b | **Resolved, with an honest complication:** mango exceedances cluster by lot and day, so 113/200 windows contain local violations of H0. The e-process monitors alarmed only in those windows (0.0 % in the other 87); bias chart, B10 and label-free monitors alarmed in 26–90 % of the other 87. Stratification added post hoc (D18), disclosed. |
| M5 | (R2) The cluster analysis of study 2 was post hoc. | Minor | Cluster-level tests pre-registered in study 3 (S3). | Table 6 | **Resolved.** 21/21 clusters. |
| M6 | (R2) Is randomised selection really necessary? Labs use fixed schedules. | Minor | Systematic every-20th sampling run in real order (S6). | table_rep3_chrono.csv | **Reported.** No visible harm in this data (24.5 % vs 28.5 % in date order; 1.0 % vs 0.0 % random), but validity is not guaranteed; recommendation keeps randomisation. |
| M7 | (R3) Data reuse conditions for the mango data. | Minor | Licence (CC BY 4.0) and the dataset authors' request not to split replicate spectra are respected (lot-level split); data and article cited and verified. | data_documentation.md; citation_audit.md | **Resolved.** |

## Remaining issues that analysis cannot remove
- All evaluations are retrospective on archival data; a prospective deployment in a working laboratory is outside the scope of what can be done here.
- One fruit data set; pharmaceutical and food matrices beyond tablets, corn and mango are not covered.
- Author items (names, CRediT, funding, self-citation disclosure for Talanta 314 (2027) 130941, repository link, suggested reviewers).
- Journal timing: Talanta median submission-to-acceptance 71 d overall, 74 d topic-matched (47 % within 72 d). Not controllable.

## Editorial check (round 13)
- Table numbering followed first citation incorrectly since round 11 (Table 4 was cited in §4.2 before Table 3 in §4.5). Tables 3 and 4 were swapped: Table 3 is now the review-stage comparison and Table 4 the ablation. References to "Table 3/Table 4" in review_11.md and review_12.md use the old numbering.
- Figures 1–9 and Tables 1–6 are now cited in numerical order (checked by script).
