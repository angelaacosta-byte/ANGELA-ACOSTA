"""Technical checks of artifact v1 on the reports it produced (Design Science, Phase 4 demonstration).

Reads one or more Excel reports written by Asistente_Bobinas_v1 and checks the requirements that can be
verified from the report itself, without human participants:
    R1  price compared with >= 5 records from >= 3 other importers, in at least 80% of parent-roll rows
    R2  at least 3 origins with sustainable supply, each with its relative price
    R4  100% of FSC/PEFC claims flagged "to verify"
    R6  every parent-roll row says what it was compared with (partial in v1: the engine comes in v1.1)
    R7  every price group in the Precios sheet has >= 5 records from >= 3 importers
    R10 the report holds the six agreed sheets
R0, R3, R8 and the decision task need people and are evaluated only after ethics approval.
R5 needs artifact v1.1. R9 (same rules for every new file) is shown by running the unchanged notebook
on several weeks: this script lists the input files and their MD5 for each report.

Run (Colab or local):  python check_requirements.py report_week1.xlsx report_week2.xlsx ...
Output: requirement_checks.csv and a Markdown table printed on screen. Only counts and percentages are
written; no importer, supplier or price appears in the output.

ES: Verificación técnica del artefacto v1 sobre los reportes que generó (fase 4, demostración). Revisa R1, R2,
R4, R6 (parcial), R7 y R10 sin participantes. R0, R3, R8 y la tarea de decisión requieren participantes y
aprobación ética; R5 requiere la v1.1. El resultado solo contiene conteos y porcentajes: ningún importador,
proveedor ni precio.
Uso:  python check_requirements.py reporte_semana1.xlsx reporte_semana2.xlsx ...
"""
import re
import sys

import pandas as pd

SIX_SHEETS = {'Bobinas': 'Parent rolls', 'Revisar': 'To review', 'Excluidos': 'Excluded with reason',
              'Precios': 'Prices', 'Sostenible': 'Sustainable supply', 'Resumen': 'Summary'}


def check(path):
    xl = pd.ExcelFile(path)
    sheets = set(xl.sheet_names)
    bob = pd.read_excel(xl, 'Bobinas')
    rev = pd.read_excel(xl, 'Revisar') if 'Revisar' in sheets else pd.DataFrame()
    exc = pd.read_excel(xl, 'Excluidos') if 'Excluidos' in sheets else pd.DataFrame()
    pri = pd.read_excel(xl, 'Precios') if 'Precios' in sheets else pd.DataFrame()
    sus = pd.read_excel(xl, 'Sostenible') if 'Sostenible' in sheets else pd.DataFrame()
    fil = pd.read_excel(xl, 'Archivos') if 'Archivos' in sheets else pd.DataFrame()
    n = len(bob)

    # R1: a market median exists only when >= 5 records from >= 3 other importers were found
    compared = bob['Mediana mercado US$/kg'].notna().sum() if n else 0
    r1 = compared / n if n else float('nan')

    # R2: origins with at least one sustainable record and a price difference
    if len(sus):
        s = sus[sus['Sostenibles'] > 0]
        origins = s['Pais de Origen'].nunique()
        with_price = s.dropna(subset=['Diferencia sostenible vs convencional (%)'])['Pais de Origen'].nunique() \
            if 'Diferencia sostenible vs convencional (%)' in s else 0
    else:
        origins = with_price = 0

    # R4: every FSC/PEFC phrase must carry the verification flag
    phrase = bob.get('Frase encontrada', pd.Series('', index=bob.index)).fillna('').astype(str)
    flag = bob.get('Verificacion', pd.Series('', index=bob.index)).fillna('').astype(str)
    claims = phrase.str.contains(r'\bFSC\b|\bPEFC\b', flags=re.I)
    flagged = (claims & flag.str.strip().ne('')).sum()

    # R6 (partial): every row says what it was compared with
    explained = bob.get('Comparado con', pd.Series(dtype=str)).fillna('').astype(str).str.strip().ne('').sum()

    # R7: every published price group meets the minimums
    if len(pri):
        r7_bad = int(((pri['Importadores'] < 3) | (pri['Registros'] < 5)).sum())
    else:
        r7_bad = 0

    missing = [k for k in SIX_SHEETS if k not in sheets]
    return {
        'report': str(path).split('/')[-1],
        'input_files': len(fil),
        'input_md5': '; '.join(fil['MD5'].astype(str)) if 'MD5' in fil else '',
        'parent_rolls': n, 'to_review': len(rev), 'excluded': len(exc),
        'R1_share_compared': round(r1, 3), 'R1_met (>=0.80)': bool(r1 >= 0.80) if n else None,
        'R2_origins_with_sustainable_supply': origins, 'R2_origins_with_price_difference': with_price,
        'R2_met (>=3)': bool(with_price >= 3),
        'R4_fsc_pefc_claims': int(claims.sum()), 'R4_flagged': int(flagged),
        'R4_met (100%)': bool(flagged == claims.sum()),
        'R6_rows_explained': int(explained), 'R6_met_partial (all rows)': bool(explained == n),
        'R7_price_groups': len(pri), 'R7_groups_below_minimum': r7_bad, 'R7_met': bool(r7_bad == 0),
        'R10_missing_sheets': ', '.join(missing), 'R10_met': not missing,
    }


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Usage: python check_requirements.py report1.xlsx [report2.xlsx ...]')
    res = pd.DataFrame([check(p) for p in sys.argv[1:]])
    res.to_csv('requirement_checks.csv', index=False)
    print(res.drop(columns=['input_md5']).T.to_markdown())
