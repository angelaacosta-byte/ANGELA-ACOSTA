# Design of a Sustainable Sourcing Assistant from Customs Import Records
### A Design Science Study in a Peruvian Tissue-Paper Importer

**Author:** Angela Milén Acosta Ticona · Doctoral Program in Deep Tech, AI & Emerging Technologies, UNMSM
**Course:** Research Methods & Scientific Integrity in AI · Dr. Loveleen Gaur · 2026
**Paradigm:** Design Science Research (DSR) · **Status:** in progress: Phases 1–2 complete; Phase 3 artifact v1 built (engine added in v1.1); Phase 4 demonstration done; Phase 5 user evaluation after ethics approval

## Problem
Peruvian converters import tissue parent rolls (*bobinas*) and convert them into toilet paper, towels and napkins.
Importers buy customs data from commercial providers (Veritrade), but the exports mix parent rolls with other products, are cleaned by hand and give no price benchmark or sustainability information.
In the company studied (**Empresa A**, one of the three largest importers out of 73), each summary takes at least one hour (about 65 per year), and none of its 185 import declarations in 2020–2025 carried a recycled-fibre or certification claim, against 4.7% in the rest of the market.

**Research question:** How can an artifact be designed that turns customs import records into decision support for an importer to buy tissue parent rolls at competitive prices and from more sustainable sources?

**The artifact:** a *sustainable sourcing assistant*. The user uploads a Veritrade export and downloads an Excel report that keeps only parent rolls for conversion, reads product type, grammage, recycled fibre and FSC/PEFC from the description, compares each price with similar imports and suggests origins with sustainable supply.

## Design Science phases (Peffers et al., 2007)
| Phase | Status | Where |
|---|---|---|
| 1. Problem identification | ✅ Done: diagnosis of 2,994 real declarations (2020–2025) and of Empresa A | [8.Data_Analysis_Notebook](8.Data_Analysis_Notebook), [3.Research_Protocol](3.Research_Protocol_Angela_Acosta.docx) |
| 2. Objectives | ✅ Done: requirements R0–R10 with thresholds fixed on 13 Nov 2026, before building; R0 and R5 reworded on 28 Nov 2026, before the held-out evaluation (Protocol Amendment 5.2) | [3.Research_Protocol](3.Research_Protocol_Angela_Acosta.docx), Section 05 |
| 3. Design and development | ✅ Artifact v1 built in Google Colab | [9.Sourcing_Assistant](9.Sourcing_Assistant) |
| 4. Demonstration | ✅ Done: v1 run unchanged on real 2026 exports (January–October and November); requirements checkable without participants verified: R1, R4, R6 (partial), R7, R9, R10 met; R2 not met (design finding for v1.1) | [Demonstration report](9.Sourcing_Assistant/Demonstration_Report.md) |
| 5. Evaluation | ⏳ Technical evaluation of the engine done (topics 5, 6 and 11: reproducibility and bias audit); user evaluation (R0, R3, R8, decision task) starts after approval by the UNMSM research ethics committee ([12](12.Ethics_Protocol)) | [5](5.Reproducible_ML_Pipeline), [6](6.Reproducibility_Audit_My_Data), [11](11.Bias_Audit_Report) |
| 6. Communication | ⏳ In progress: presented at the III Congreso Internacional Mundo Económico (UNMSM, 19 Nov 2026) | this repository |

## Contents by topic
| # | Topic | File / link |
|---|---|---|
| 1 | Research paradigm (Design Science Research) | [1.Research_Paradigm_Angela_Acosta.docx](1.Research_Paradigm_Angela_Acosta.docx) |
| 2 | Method selection (method-fit matrix: DSR 94/100) | [2.Method_Fit_Matrix_Angela_Acosta.docx](2.Method_Fit_Matrix_Angela_Acosta.docx) |
| 3 | Research protocol (Version 5.3, DSR; requirements R0–R10) | [3.Research_Protocol_Angela_Acosta.docx](3.Research_Protocol_Angela_Acosta.docx) |
| 4 | Systematic review and PRISMA 2020 (319 records → 37 studies) | [4.Systematic_Review_Angela_Acosta.docx](4.Systematic_Review_Angela_Acosta.docx) · every excluded record with its reason: [D4_Excluded_studies.xlsx](D4_Excluded_studies.xlsx) |
| 5 | Reproducible ML pipeline: the assistant's analytical engine (automated check, 20 seeds) | [5.Reproducible_ML_Pipeline](5.Reproducible_ML_Pipeline) · live check: https://github.com/angelaacosta-byte/repro-lab-roll-paper |
| 6 | Reproducibility audit: DATE paper and my own data | [6.Reproducibility_Audit_My_Data](6.Reproducibility_Audit_My_Data) · DATE audit: https://github.com/angelaacosta-byte/date-repro-audit |
| 7 | Model card and datasheet | [7.Model_card.md](7.Model_card.md) · [7.Datasheet.md](7.Datasheet.md) |
| 9 | Sustainable sourcing assistant, artifact v1 (Google Colab notebook, no data) | [9.Sourcing_Assistant](9.Sourcing_Assistant) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/angelaacosta-byte/ANGELA-ACOSTA/blob/main/AAT%20DELIVERABLES/9.Sourcing_Assistant/Asistente_Bobinas_v1.ipynb) |
| 10 | Data management plan and legal compliance checklist (FAIR, k-anonymity, Ley 29733) | [10.Data_Management_Plan](10.Data_Management_Plan) |
| 11 | Bias audit of my sourcing engine by origin of supply (AIF360, Fairlearn; equal opportunity) | [11.Bias_Audit_Report](11.Bias_Audit_Report) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/angelaacosta-byte/ANGELA-ACOSTA/blob/main/AAT%20DELIVERABLES/11.Bias_Audit_Report/Deliverable12_Bias_Audit_Sourcing_Engine_Angela_Acosta.ipynb) |
| 12 | Ethics protocol (Session 9) and informed consent form | [12.Ethics_Protocol](12.Ethics_Protocol) |
| 13 | Personal AI Use Policy (Session 13), signed | [13.AI_Use_Policy](13.AI_Use_Policy) |

**Supporting material:** [8.Data_Analysis_Notebook](8.Data_Analysis_Notebook) — Phase 1 (problem diagnosis): the full positivist analysis of the market data, which also provides the assistant's components.

## Phase 1 results (diagnosis)
* Only **4.4%** of parent-roll declarations state recycled fibre or a certification; no significant trend 2020–2025 (odds ratio 0.95 per year, p = 0.34). Recycled-fibre claims alone fall slightly (odds ratio 0.88 per year, p = 0.02), but the result is not robust: p = 0.07 without anomalies and p = 0.14 without 2020–2021.
* Recycled-fibre parent rolls cost about **13–15% less per kg** than virgin ones.
* Structured customs fields predict the sustainability label about 10 times better than chance: PR-AUC 0.47 ± 0.02 (mean ± SD of the 20 seed means, which range from 0.42 to 0.52; single folds vary much more, SD 0.23), against a base rate of 0.04. On the 2025 temporal hold-out, the expected level for use on new exports, the logistic regression reaches PR-AUC 0.386 (base rate 0.042). XGBoost and logistic regression do not differ significantly (corrected resampled t-test, p = 0.55 in topic 5 and p = 0.56 in topic 8), so the simpler logistic regression is the engine.
* None of the 37 studies included in the systematic review uses the customs declaration as unit of analysis or offers a tool that turns customs records into sourcing decisions (the search did not include decision-support terms, so this holds within its scope).

## Transparency note
The project started with an explanatory sequential mixed-methods design and, after the mid-term feedback, a positivist design. After identifying a practical problem in the company where the researcher works as import assistant, it was reoriented to Design Science Research. The positivist study is kept as Phase 1, and the design requirements were fixed before the artifact was built. The researcher's dual role is declared as a conflict of interest and mitigated (Deliverable 3, Section 07). The company is called "Empresa A"; its own data and the raw Veritrade files are never published. **Protocol amendment (19 Nov 2026):** the synthetic demonstration dataset planned in the protocol (Deliverable 3) was dropped; all analyses use the real records, as set out in the data management plan (topic 10).

## Pending
* Evaluate artifact v1 (requirements R0–R10) on 4 held-out weeks, with the purchasing manager's independent reference cleaning.
* Two-rater validation of the sustainability detector (Cohen's kappa) on 200 descriptions.
* Approval of the user evaluation by the UNMSM research ethics committee, before any participant takes part.

Changes made after each review are listed in [CHANGELOG.md](CHANGELOG.md).
