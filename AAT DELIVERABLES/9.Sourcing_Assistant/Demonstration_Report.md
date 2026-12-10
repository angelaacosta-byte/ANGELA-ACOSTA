# Demonstration report · Artifact v1 (Design Science, activity 4)
# Informe de demostración · Artefacto v1 (Design Science, actividad 4)

**Author / Autora:** Angela Milén Acosta Ticona · **Date / Fecha:** 9 December 2026 / 9 de diciembre de 2026
**Artifact / Artefacto:** `Asistente_Bobinas_v1.ipynb`, MD5 `4cb4b04440960688a96d7c5f02237615`, used unchanged / usado sin cambios.

## Purpose · Propósito
**EN:** Show that artifact v1 runs on real weekly Veritrade exports and produces the agreed report. This is a demonstration, not the evaluation: the held-out evaluation (R0, R3, R8 and the decision task) starts only after approval by the UNMSM research ethics committee (Deliverable 3, Section 07; topic 12).
**ES:** Mostrar que el artefacto v1 funciona con exportaciones semanales reales de Veritrade y produce el reporte acordado. Es una demostración, no la evaluación: la evaluación con semanas reservadas (R0, R3, R8 y la tarea de decisión) empieza solo después de la aprobación del comité de ética de UNMSM (Entregable 3, Sección 07; tópico 12).

## Setting · Contexto
| Period / Periodo | Input files / Archivos | Input MD5 | Run by / Ejecutado por |
|---|---|---|---|
| January–October 2026 / enero–octubre 2026 (run on 9 Dec 2026 / ejecutado el 9 dic 2026) | 1 | `513163c20e4be873e3074e55539659a8` | researcher / investigadora |
| November 2026, whole month / noviembre 2026, mes completo (run on 9 Dec 2026 / ejecutado el 9 dic 2026) | 2 distinct / distintos | `db5c3b8c8026e4a8c67de747ad1ddbf5`, `a5b0bb494dfd90a8419b89c5c5441199` | researcher / investigadora |

**EN:** The figures below come from `check_requirements.py` (file `requirement_checks.csv`). Only counts and percentages are reported; no importer, supplier or price of Empresa A appears.
**ES:** Las cifras provienen de `check_requirements.py` (archivo `requirement_checks.csv`). Solo se reportan conteos y porcentajes; no aparece ningún importador, proveedor ni precio de Empresa A.

## What v1 produced · Qué produjo la v1
| Report / Reporte | Parent rolls / Bobinas | To review / Revisar | Excluded / Excluidos |
|---|---|---|---|
| January–October / enero–octubre | 603 | 16 | 1,894 |
| November / noviembre | 39 | 1 | 145 |

## Requirements checked without participants · Requisitos verificados sin participantes
| Requirement / Requisito | Threshold (fixed 13 Nov 2026) / Umbral (fijado 13 nov 2026) | Result / Resultado | Met? / ¿Cumple? |
|---|---|---|---|
| R1 price comparison / comparación de precios | ≥ 80% of rows compared with ≥ 5 records from ≥ 3 importers / ≥ 80% de filas comparadas con ≥ 5 registros de ≥ 3 importadores | Jan–Oct: 603/603 (100%); Nov: 37/39 (94.9%) | Yes / Sí |
| R2 sustainable supply / oferta sostenible | ≥ 3 origins with their price difference / ≥ 3 orígenes con su diferencia de precio | 1 origin in each report / 1 origen en cada reporte | **No** |
| R4 verification flag / marca de verificación | 100% of FSC/PEFC claims "to verify" / 100% de reclamos FSC/PEFC "por verificar" | Jan–Oct: 34/34; Nov: 9/9 (100%) | Yes / Sí |
| R6 explanation (partial) / explicación (parcial) | every row says what it was compared with / cada fila indica con qué se comparó | Jan–Oct: 603/603; Nov: 39/39 | Yes (partial requirement) / Sí (requisito parcial) |
| R7 confidentiality / confidencialidad | no price group with < 5 records or < 3 importers / ningún grupo con < 5 registros o < 3 importadores | Jan–Oct: 0 of 10 groups; Nov: 0 of 1 / ene–oct: 0 de 10 grupos; nov: 0 de 1 | Yes / Sí |
| R9 same rules / mismas reglas | each week processed by the same notebook, no code change / cada semana con el mismo notebook, sin cambiar código | 2 runs on different files with the same notebook, no code change / 2 ejecuciones con archivos distintos, mismo notebook, sin cambiar código | Yes / Sí |
| R10 Excel output / salida Excel | six agreed sheets / seis hojas acordadas | none missing in either report / no falta ninguna en ambos reportes | Yes / Sí |

**EN:** Results on pilot weeks are formative. The formal evaluation is done on the 4 held-out weeks.
**ES:** Los resultados en semanas piloto son formativos. La evaluación formal se hace en las 4 semanas reservadas.

## Observations · Observaciones
**EN:** The assistant ran without errors on both inputs, and no problems were observed. It sent 16 rows (January–October) and 1 row (November) to "To review"; whether its cleaning agrees with the purchasing manager's is measured later (R0, held-out weeks).
**ES:** El asistente funcionó sin errores con ambos archivos y no se observaron problemas. Envió 16 filas (enero–octubre) y 1 fila (noviembre) a "Revisar"; si su limpieza coincide con la del gerente de compras se mide después (R0, semanas reservadas).

## Design findings for v1.1 · Hallazgos de diseño para la v1.1
- **EN:** R5: the logistic-regression engine is not in v1; it is added in v1.1 as a prompt to ask for evidence, with its catch rate by origin. **ES:** R5: el motor de regresión logística no está en la v1; se añade en la v1.1 como aviso para pedir evidencia, con su tasa de detección por origen.
- **EN:** R2 was not met (1 origin, threshold 3). The Sostenible sheet only shows origin–type groups with at least 3 importers (R7), so origins where few importers buy sustainable rolls are suppressed: R2 and R7 pull in opposite directions. In v1.1 the Sostenible sheet will also use the earlier reports as history (for example January–October), so that more origins reach the 3-importer minimum without lowering R7. **ES:** R2 no se cumplió (1 origen; umbral 3). La hoja Sostenible solo muestra grupos origen–tipo con al menos 3 importadores (R7), por lo que se ocultan los orígenes donde pocos importadores compran bobinas sostenibles: R2 y R7 tiran en sentidos opuestos. En la v1.1 la hoja Sostenible también usará los reportes anteriores como historial (por ejemplo, enero–octubre), para que más orígenes alcancen el mínimo de 3 importadores sin bajar R7.

## What this report does not claim · Lo que este informe no afirma
**EN:** It does not report agreement with the purchasing manager (R0), inter-rater agreement (R3), usability (R8) or the decision task: those need participants and ethics approval.
**ES:** No reporta acuerdo con el gerente de compras (R0), acuerdo entre evaluadores (R3), usabilidad (R8) ni la tarea de decisión: requieren participantes y aprobación ética.
