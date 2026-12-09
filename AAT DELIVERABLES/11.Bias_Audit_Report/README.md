# 11 · Bias Audit Report (Session 12)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/angelaacosta-byte/ANGELA-ACOSTA/blob/main/AAT%20DELIVERABLES/11.Bias_Audit_Report/Deliverable12_Bias_Audit_Sourcing_Engine_Angela_Acosta.ipynb) — runs top to bottom in Colab: it downloads the pseudonymized table from this repository and checks its MD5.

**Course:** Research Methods & Scientific Integrity in AI (Session 12, Algorithmic Bias) · **Instructor:** Dr. Loveleen Gaur
**Student:** Angela Milén Acosta Ticona · **Date:** 27 November 2026

Bias audit of **my own sourcing engine** (the Deliverable 5 logistic regression that flags parent-roll imports declaring recycled fibre or FSC/PEFC), on my real thesis data (2,994 SUNAT declarations, 2020–2025, pseudonymized), with **IBM AIF360** and **Microsoft Fairlearn**. The records describe companies, not people, so the group audited is the **origin of supply**: neighbouring Latin American mills (Bolivia and Brazil) versus all other origins. Favorable outcome = flagged as sustainable supply (label 1).

| File | What it is |
|---|---|
| [Bias_Audit_Report_Sourcing_Engine_Angela_Acosta.docx](Bias_Audit_Report_Sourcing_Engine_Angela_Acosta.docx) | The report: before and after metrics, mitigation and why, trade-off, 20 seeds and bootstrap, recommendation, limitations |
| [Deliverable12_Bias_Audit_Sourcing_Engine_Angela_Acosta.ipynb](Deliverable12_Bias_Audit_Sourcing_Engine_Angela_Acosta.ipynb) | The audit notebook; runs top to bottom in Google Colab, outputs included |
| [own_bias_audit_before_after.png](own_bias_audit_before_after.png) | Figure 1: fairness gaps by origin before and after mitigation |

## Results at a glance (out-of-fold predictions, seed 42)

| Metric | Before | After | Change |
|---|---|---|---|
| Balanced accuracy | 0.805 | 0.784 | −0.021 |
| Disparate impact | 1.443 | 4.150 | +2.707 |
| Statistical parity difference | +0.064 | +0.317 | +0.254 |
| Equal opportunity difference | −0.205 | −0.074 | +0.131 |
| Average odds difference | −0.059 | +0.135 | +0.194 |

**Mitigation:** Fairlearn `ThresholdOptimizer` with `true_positive_rate_parity` (post-processing), targeting **equal opportunity**: sustainable imports should be caught at the same rate whatever their origin.

## Key findings

1. **Disparate impact points the wrong way.** Latin American imports are flagged *more* often (DI 1.44), but the extra flags are false alarms; the harm appears only in error rates (catch rate 57% vs 78%).
2. **The gap is aggregation, not origin.** The engine catches all 58 sustainable Vietnamese imports and about half everywhere else (Latin America 57%, other origins without Vietnam 54%).
3. **The gap is not statistically certain.** Latin America has only 21 sustainable imports; the bootstrap 95% interval of the gap, [−0.438, +0.019], includes zero.
4. **The fix is not worth deploying.** It catches 2 more Latin American sustainable imports at the cost of 167 more false alarms. The recommendation is to change how the assistant uses the flag (declared label + FSC/PEFC registry check; per-origin rates), not the thresholds.

Data: `../5.Reproducible_ML_Pipeline/data/bobinas_model_data.csv`, MD5 `bb033998c58693e41dba8b8f8046aded`. Libraries: AIF360 0.6.1, Fairlearn 0.15.0, scikit-learn 1.9.1, pandas 2.3.3. Source of the records: Veritrade (SUNAT).
