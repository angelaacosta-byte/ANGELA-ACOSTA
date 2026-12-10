# 9 · Sustainable Sourcing Assistant, artifact v1 (Design Science, Phase 3)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/angelaacosta-byte/ANGELA-ACOSTA/blob/main/AAT%20DELIVERABLES/9.Sourcing_Assistant/Asistente_Bobinas_v1.ipynb) — opens the artifact in Google Colab; you upload your own Veritrade exports (the notebook holds no data).

**Student:** Angela Milén Acosta Ticona · **Course:** Research Methods & Scientific Integrity in AI · Dr. Loveleen Gaur · 2026

The artifact of the thesis. It runs in Google Colab: the user uploads Veritrade exports (HS 4803.00.90, 4818.20, 4818.90) and downloads an Excel report that keeps only parent rolls for conversion, reads product type, grammage, recycled fibre and FSC/PEFC from the description, compares each price with similar imports by other importers and shows where sustainable supply exists.

| File | What it is |
|---|---|
| [Asistente_Bobinas_v1.ipynb](Asistente_Bobinas_v1.ipynb) | The artifact v1 (open in Google Colab; the interface is in Spanish, for the purchasing team). It contains **no data** |
| [limpieza_reglas.py](limpieza_reglas.py) | Readable copy of the cleaning rules embedded in the notebook (identical to the embedded code) |
| [sourcing_assistant.py](sourcing_assistant.py) | Readable copy of the report engine embedded in the notebook (identical to the embedded code) |

**Version.** v1, frozen on 17 November 2026 and uploaded to this repository on 28 November 2026 (notebook MD5 `4cb4b04440960688a96d7c5f02237615`). It was used unchanged on real November 2026 exports with manual review (pilot, reported as demonstration; Protocol Amendment 5.2).

**What v1 does not include yet.** The logistic-regression engine of Deliverable 5 is not part of v1; it is added in v1.1. A comment in the v1 code still describes R5 as "model ranking", the wording before Protocol Amendment 5.2. The code is left unchanged so that v1 stays exactly as it was used; v1.1 follows the amended R5, in which the model only prompts a request for evidence.

**What the report contains.** Sheets Como_leer, Resumen, Bobinas, Revisar, Excluidos, Precios, Sostenible, Importadores, Mi_empresa (optional, by tax ID) and Archivos (MD5 of each input file).

**How it maps to the requirements (Deliverable 3, Version 5.2).**

| Requirement | Where in the artifact |
|---|---|
| R0 automatic cleaning, doubtful rows listed | Bobinas, Revisar and Excluidos sheets (written rules + remembered manual decisions) |
| R1 price against similar imports | "Precio vs mercado" column and Precios sheet (at least 5 records from 3 importers, 12-month window) |
| R2 where sustainable supply exists | Sostenible sheet |
| R3–R4 claims shown and flagged "to verify" | "Frase encontrada" and "Verificacion" columns |
| R5 origins with price and declared supply; model only as a prompt | Pending: v1.1 (the engine is not in v1) |
| R6 every result explained | Partly in v1: each price shows the comparison level used, and the Precios sheet shows records and importers; the engine's variables come in v1.1 |
| R7 confidentiality | Price groups need at least 3 importers; nothing is uploaded anywhere but the user's own Colab session |
| R8 usable without programming | Pending: SUS evaluation with the purchasing manager and 3–5 external staff |
| R9–R10 same rules for every new export, Excel output | One notebook, no code changes; .xlsx download |

**Privacy.** The notebook holds code only. Veritrade exports, reports and Empresa A's data are never stored in this repository (data management plan, topic 10).

**Demonstration (done).** [Demonstration_Report.md](Demonstration_Report.md): v1 run unchanged on January–October and November 2026 exports; technical checks in `requirement_checks.csv`, produced by `check_requirements.py` (also as the Colab notebook `Paso2_Verificacion.ipynb`). R2 was not met: a design finding for v1.1.

**Evaluation (pending, after ethics approval).** R0 on 4 held-out weeks against the purchasing manager's independent reference cleaning; R3 with two raters on 200 descriptions; R8 with SUS from the purchasing manager and 3–5 external staff.
