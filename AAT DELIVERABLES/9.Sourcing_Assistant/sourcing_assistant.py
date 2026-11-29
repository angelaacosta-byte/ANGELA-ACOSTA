"""Sustainable Sourcing Assistant, v1 (Design Science artifact).

Input : one or more Veritrade exports (HS 4803.00.90, 4818.20, 4818.90), exactly as downloaded.
Output: one Excel workbook for the purchasing team:
        Como_leer, Bobinas, Revisar, Excluidos, Precios, Sostenible, Resumen.

Requirements covered in v1 (Deliverable 3, v5): R0 cleaning, R1 price comparison, R2 sustainable supply,
R3 claims detector, R4 verification flag, R6 explanations, R7 confidentiality (>= 3 importers per figure),
R9 same rules for every new file, R10 Excel output. R5 (model ranking) is added in v1.1.
"""
import hashlib, re, unicodedata
import numpy as np
import pandas as pd
from limpieza_reglas import classify

DESC = ['Descripcion Comercial'] + [f'Descripcion{i}' for i in range(1, 6)]
DELIVERED = ['Aduana', 'Fecha', 'Importador', 'Kg Neto', 'Und 1', 'U$ FOB Tot', 'U$ CIF Tot',
             'U$ FOB Und 1', 'U$ CIF Und 1', 'Pais de Origen', 'Pais de Compra', 'Descripcion Comercial', 'Canal']
MIN_IMPORTERS = 3          # R7: no figure based on fewer than 3 importers

STRONG = re.compile(r'JUMBO|ROLLO MADRE|CONVERSION|MATERIA PRIMA|PARENT ROLL|BOBINA')
GSM_RE = re.compile(r'\d+(?:[.,]\d+)?\s*(?:G/M2|GSM|GR/M2|GRS?/M2|GRM|GR\b|GRAMOS)|EN KILOGRAMOS')
CONSUMER = re.compile(r'PANUEL|TOALLITA|DEPILA|UNAS|PESTANA|BARBERIA|AIRFLEX|KLEENEX|SCOTT|TORK|CATERPILLAR|KIMWIPE|'
                      r'WYPALL|CONTENEDOR|DISPENSADOR|KIT\b|\bHUMEDAS?\b|DESMAQUILL|CAJA|PAQUETE|BOLSA|BAGS?\b|PCS|HOJAS|'
                      r'SHEETS?\b|INTERFOLIADO|\bMF\b|LIJA|ESCOFINA|AUTOCORTE|AUTO CORTE|\d+X\d+X\d+')
NON_PAPER = re.compile(r'PRODUCTOS SANITARIOS|DISPOSITIVOS? MEDICO|QUIRURG|SIN VALOR COMERCIAL|PROMOCIONAL|PUBLICITARIO|'
                       r'USO MEDICO|COSMETIC|TIRAS OLFATIVAS|PAPEL CREPE|PAPEL CREPADO\s*\d+\s*[*X]|MEDLINE|COBERTOR|SABANA|'
                       r'\d{3,}\s*(?:PCS|HOJAS|SHEETS|UNID)\b|AUTO ?CORTE|WYPALL|DEPILA|PA.?UELO|\d+\s*[X*]\s*\d+\s*CM\b.*\bSHEET')
CONV = re.compile(r'CONVERSION|ROLLO MADRE|MATERIA PRIMA|PARENT ROLL|FABRICACION DE PAPEL')
DOMESTIC = re.compile(r'ROLLOS? (?:DE )?PAPEL PARA USO DOMESTICO')


def _norm(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().upper()


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def load_exports(paths):
    """Read Veritrade files as downloaded (title rows on top), stack them and drop exact duplicates."""
    frames, log = [], []
    for p in paths:
        raw = pd.read_excel(p, header=None, nrows=15)
        hdr = next((i for i in range(len(raw)) if str(raw.iat[i, 0]).strip() == 'Partida Aduanera'), None)
        if hdr is None:
            raise ValueError(f'{p}: no encuentro la fila de titulos "Partida Aduanera". Es un Excel de Veritrade?')
        d = pd.read_excel(p, header=hdr)
        d = d[d['Partida Aduanera'].notna()].copy()
        d['Archivo'] = str(p).split('/')[-1]
        frames.append(d)
        log.append({'Archivo': d['Archivo'].iat[0] if len(d) else str(p), 'Filas': len(d), 'MD5': md5(p)})
    df = pd.concat(frames, ignore_index=True)
    for col in DESC:
        if col not in df:
            df[col] = ''
    dup = df.drop(columns='Archivo').astype(str).duplicated()
    df = df[~dup].reset_index(drop=True)
    return df, pd.DataFrame(log), int(dup.sum())


def load_memory(paths):
    """Expert decisions kept from earlier runs: a CSV (DUA / DAM, Partida Aduanera, Decision) or a previous report,
    whose sheet Revisar has the column 'Tu decision (BOBINA / NO)' filled in."""
    out = []
    for p in paths or []:
        if str(p).lower().endswith('.csv'):
            m = pd.read_csv(p, sep=None, engine='python', encoding='utf-8-sig')
        else:
            r = pd.read_excel(p, sheet_name='Revisar')
            col = 'Tu decision (BOBINA / NO)'
            if col not in r:
                continue
            r = r[r[col].notna()]
            m = pd.DataFrame({'DUA / DAM': r['DUA / DAM'], 'Partida Aduanera': r['Partida Aduanera'],
                              'Decision': r[col].astype(str).str.strip().str.upper().map({'BOBINA': 'SI', 'SI': 'SI', 'NO': 'NO'})})
        out.append(m[['DUA / DAM', 'Partida Aduanera', 'Decision']].dropna())
    return pd.concat(out).drop_duplicates(['DUA / DAM', 'Partida Aduanera'], keep='last') if out else None


def clean(df, manual=None):
    """R0: CONSERVAR / ELIMINAR / REVISAR with the reason for each row."""
    txt = df[DESC].fillna('').astype(str).agg(' | '.join, axis=1).map(_norm)
    kg = df['Kg Neto'].astype(float)
    uv = df['U$ FOB Tot'].astype(float) / kg.replace(0, np.nan)
    dec, why, dia, anc = [], [], [], []
    for t, k, u in zip(txt, kg, uv):
        d, m, di, an = classify(t)
        dia.append(di); anc.append(an)
        strong, gsm, cons, nonp = bool(STRONG.search(t)), bool(GSM_RE.search(t)), bool(CONSUMER.search(t)), bool(NON_PAPER.search(t))
        measured = m.startswith(('diametro de rollo', 'ancho de rollo', 'medida de bobina'))
        conv = bool(CONV.search(t))
        if nonp and not conv:
            d, m = 'REMOVE', f'no es bobina para conversion: "{NON_PAPER.search(t).group(0).strip()}"'
        elif u > 20 and not conv and not re.search(r'BOBINA', t):
            d, m = 'REMOVE', f'precio de producto terminado ({u:.0f} US$/kg) sin senal de conversion'
        elif DOMESTIC.search(t) and not conv:
            d, m = 'REVIEW', 'rollos "para uso domestico": confirmar si son bobinas'
        elif d == 'KEEP':
            weak = m.startswith('senal de bobina') and not strong and not gsm
            if weak and (u > 2.2 or k < 500 or cons):
                d, m = 'REMOVE', f'senal debil de bobina con formato o precio de producto terminado ({m})'
            elif cons and not strong and not measured:
                d, m = 'REMOVE', 'formato de producto terminado (caja, hojas, paquete, marca de consumo)'
        elif d == 'REVIEW':
            if cons and not strong:
                d, m = 'REMOVE', 'formato de producto terminado (caja, hojas, paquete, marca de consumo)'
            elif u > 2.2 or k < 300:
                d, m = 'REMOVE', f'precio o volumen de producto terminado ({u:.2f} US$/kg, {k:.0f} kg)'
        dec.append(d); why.append(m)
    out = df.copy()
    out['Decision'] = pd.Series(dec, index=df.index).map({'KEEP': 'CONSERVAR', 'REMOVE': 'ELIMINAR', 'REVIEW': 'REVISAR'})
    out['Motivo'] = why
    out['Diametro (cm)'] = dia
    out['Ancho (cm)'] = anc
    if manual is not None and len(manual):
        k = out['DUA / DAM'].astype(str) + '|' + out['Partida Aduanera'].astype(str).str[:10]
        mk = dict(zip(manual['DUA / DAM'].astype(str) + '|' + manual['Partida Aduanera'].astype(str).str[:10],
                      manual['Decision'].astype(str).str.upper()))
        for i, key in k.items():
            if key in mk:
                out.at[i, 'Decision'] = 'CONSERVAR' if mk[key] in ('SI', 'BOBINA') else 'ELIMINAR'
                out.at[i, 'Motivo'] = 'decision manual de la experta'
    return out


def read_features(df):
    """R3/R4: product type, grammage, sustainability claim and the phrase that shows it."""
    txt = df[DESC].fillna('').astype(str).agg(' '.join, axis=1).map(_norm)

    def gsm(t):
        m = re.search(r'(?:GSM|G/M2|GRAMAJE|SUB(?:STANCE)?)\s*[:=]?\s*(\d{2}(?:[.,]\d+)?)', t) or \
            re.search(r'(\d{2}(?:[.,]\d+)?)\s*(?:GSM|G/M2|GRS?\b|GRAMOS|G\b)', t)
        v = float(m.group(1).replace(',', '.')) if m else np.nan
        return v if 10 <= v <= 60 else np.nan

    out = df.copy()
    out['Tipo'] = np.select([txt.str.contains(r'TOALLA|TOWEL'), txt.str.contains(r'HIGIENICO|TOILET|BATH'),
                             txt.str.contains(r'SERVILLETA|NAPKIN')], ['Toalla', 'Higienico', 'Servilleta'], 'Otro / no indica')
    out['Gramaje (g/m2)'] = txt.map(gsm)
    rec = txt.str.extract(r'((?:\d+\s*%\s*)?(?:CELULOSA |PULPA |FIBRA )?(?:RECICLAD[OA]S?|RECYCLED))', expand=False)
    cert = txt.str.extract(r'(\bFSC\b[^|,;]{0,12}|\bPEFC\b|ISO\s*14001|ECO.?LABEL)', expand=False)
    out['Sostenible'] = np.where(rec.notna() | cert.notna(), 'SI', 'NO')
    out['Atributo'] = np.select([rec.notna() & cert.notna(), rec.notna(), cert.notna()],
                                ['Reciclado + certificacion', 'Fibra reciclada', 'Certificacion'], '')
    out['Frase encontrada'] = (rec.fillna('') + ' ' + cert.fillna('')).str.strip()
    out['Verificacion'] = np.where(cert.notna(), 'POR VERIFICAR en registro FSC/PEFC', '')
    out['FOB US$/kg'] = (out['U$ FOB Tot'] / out['Kg Neto'].replace(0, np.nan)).round(3)
    out['Anio'] = pd.to_datetime(out['Fecha'], errors='coerce').dt.year
    out['Banda gramaje'] = pd.cut(out['Gramaje (g/m2)'], [0, 18, 22, 30, 60], labels=['<=18', '18-22', '22-30', '>30'])
    return out


LEVELS = [(['Tipo', 'Banda gramaje', 'Pais de Origen'], 'mismo tipo, gramaje y origen'),
          (['Tipo', 'Banda gramaje'], 'mismo tipo y gramaje, cualquier origen'),
          (['Tipo'], 'mismo tipo, cualquier gramaje y origen')]
MIN_PEERS, WINDOW_DAYS = 5, 365


def compare_prices(b, history=None):
    """R1 + R7: each roll against similar rolls bought by OTHER importers within 12 months
    (from the current file and, if given, earlier reports). Needs >= 5 records from >= 3 importers;
    if the narrowest group is too small it widens step by step and says which group it used."""
    ref = pd.concat([b, history]) if history is not None and len(history) else b
    ref = ref.drop_duplicates(['DUA / DAM', 'Partida Aduanera', 'Kg Neto'])
    ref = ref[ref['FOB US$/kg'].between(0.2, 5)]                 # typing errors out of the benchmark
    rdate = pd.to_datetime(ref['Fecha'], errors='coerce').values
    med, n, ni, how = [], [], [], []
    for _, r in b.iterrows():
        d = pd.to_datetime(r['Fecha'], errors='coerce')
        base = (ref['Importador'] != r['Importador']).values & (np.abs((rdate - np.datetime64(d)) / np.timedelta64(1, 'D')) <= WINDOW_DAYS)
        res = (np.nan, 0, 0, 'sin comparables suficientes (menos de 5 registros de 3 importadores)')
        for cols, label in LEVELS:
            if any(pd.isna(r[c]) for c in cols):        # unknown grammage/origin: that level cannot be used
                continue
            m = base.copy()
            for c in cols:
                m &= (ref[c].astype(object) == r[c]).fillna(False).values.astype(bool)
            if m.sum() >= MIN_PEERS and ref['Importador'].values[m].size and pd.Series(ref['Importador'].values[m]).nunique() >= MIN_IMPORTERS:
                p = ref['FOB US$/kg'].values[m]
                res = (np.median(p), int(m.sum()), pd.Series(ref['Importador'].values[m]).nunique(), label)
                break
        med.append(res[0]); n.append(res[1]); ni.append(res[2]); how.append(res[3])
    b = b.copy()
    b['Mediana mercado US$/kg'] = np.round(med, 3)
    b['Precio vs mercado (%)'] = ((b['FOB US$/kg'] / b['Mediana mercado US$/kg'] - 1) * 100).round(1)
    b['Comparado con'] = [f'{k} registros de {j} importadores ({h}, 12 meses)' if k else h for k, j, h in zip(n, ni, how)]
    g = ref.groupby(['Tipo', 'Banda gramaje', 'Pais de Origen', 'Anio'], observed=True)
    tab = g.agg(Registros=('FOB US$/kg', 'size'), Importadores=('Importador', 'nunique'),
                Mediana=('FOB US$/kg', 'median'), P25=('FOB US$/kg', lambda s: s.quantile(.25)),
                P75=('FOB US$/kg', lambda s: s.quantile(.75))).reset_index()
    tab = tab[(tab.Importadores >= MIN_IMPORTERS) & (tab.Registros >= MIN_PEERS)].round(3)
    tab = tab.rename(columns={'Mediana': 'Mediana US$/kg', 'P25': 'P25 US$/kg', 'P75': 'P75 US$/kg'})
    return b, tab


def load_history(paths):
    """Bobinas sheet of earlier reports: used as price history so a weekly file can still be compared."""
    out = []
    for p in paths or []:
        if str(p).lower().endswith(('.xlsx', '.xls')):
            try:
                h = pd.read_excel(p, sheet_name='Bobinas')
            except ValueError:
                continue
            need = ['DUA / DAM', 'Partida Aduanera', 'Kg Neto', 'Importador', 'Fecha', 'Tipo', 'Gramaje (g/m2)', 'Pais de Origen', 'FOB US$/kg']
            if all(c in h for c in need):
                h['Banda gramaje'] = pd.cut(h['Gramaje (g/m2)'], [0, 18, 22, 30, 60], labels=['<=18', '18-22', '22-30', '>30'])
                h['Anio'] = pd.to_datetime(h['Fecha'], errors='coerce').dt.year
                out.append(h[need + ['Banda gramaje', 'Anio']])
    return pd.concat(out) if out else None


def sustainable_supply(b):
    """R2 + R7: where sustainable supply exists and its relative price."""
    rows = []
    for (o, t), g in b.groupby(['Pais de Origen', 'Tipo']):
        s, c = g[g.Sostenible == 'SI'], g[g.Sostenible == 'NO']
        if g.Importador.nunique() < MIN_IMPORTERS:
            continue
        rows.append({'Pais de Origen': o, 'Tipo': t, 'Registros': len(g), 'Sostenibles': len(s),
                     '% sostenible': round(100 * len(s) / len(g), 1),
                     'Mediana US$/kg sostenible': round(s['FOB US$/kg'].median(), 3) if len(s) else np.nan,
                     'Mediana US$/kg convencional': round(c['FOB US$/kg'].median(), 3) if len(c) else np.nan})
    t = pd.DataFrame(rows)
    if len(t):
        t['Diferencia sostenible vs convencional (%)'] = ((t['Mediana US$/kg sostenible'] / t['Mediana US$/kg convencional'] - 1) * 100).round(1)
        t = t.sort_values(['Sostenibles', '% sostenible'], ascending=False)
    return t


def importers(b):
    """Market map: every importer of parent rolls for conversion found in the files, detected automatically."""
    def top(s, n=3):
        s = s.dropna().astype(str).str.replace(r'\s+', ' ', regex=True).str.strip(' ,.')
        s = s[~s.str.upper().isin(['', 'NAN', 'NO DISPONIBLE', 'NO IDENTIFICADO'])]
        vc = s.value_counts()
        return ', '.join(vc.index[:n]) if len(vc) else ''
    g = b.groupby('Cod. Tributario' if 'Cod. Tributario' in b else 'Importador')
    t = g.agg(Importador=('Importador', lambda s: s.dropna().mode().iat[0] if s.notna().any() else '(sin nombre)'), Declaraciones=('Kg Neto', 'size'),
              Toneladas=('Kg Neto', lambda s: s.sum() / 1000), FOB=('U$ FOB Tot', 'sum'),
              Primera=('Fecha', 'min'), Ultima=('Fecha', 'max'),
              Sostenibles=('Sostenible', lambda s: int((s == 'SI').sum())),
              Precio_vs=('Precio vs mercado (%)', 'median'))
    t['US$/kg FOB'] = t.FOB / (t.Toneladas * 1000)
    t['Origenes principales'] = g['Pais de Origen'].agg(top)
    t['Tipos'] = g['Tipo'].agg(lambda s: top(s[s != 'Otro / no indica']))
    if 'Embarcador / Exportador' in b:
        t['Proveedores principales'] = g['Embarcador / Exportador'].agg(top)
    t = t.reset_index().rename(columns={'Cod. Tributario': 'RUC', 'FOB': 'FOB US$', 'Primera': 'Primera compra',
                                        'Ultima': 'Ultima compra', 'Precio_vs': 'Precio vs mercado (mediana %)'})
    t['% del volumen'] = 100 * t.Toneladas / t.Toneladas.sum()
    t['Primera compra'] = pd.to_datetime(t['Primera compra'], errors='coerce').dt.date
    t['Ultima compra'] = pd.to_datetime(t['Ultima compra'], errors='coerce').dt.date
    t = t.sort_values('Toneladas', ascending=False)
    t.insert(0, 'Puesto', range(1, len(t) + 1))
    cols = ['Puesto', 'RUC', 'Importador', 'Declaraciones', 'Toneladas', '% del volumen', 'FOB US$', 'US$/kg FOB',
            'Precio vs mercado (mediana %)', 'Origenes principales', 'Tipos', 'Proveedores principales',
            'Sostenibles', 'Primera compra', 'Ultima compra']
    return t[[c for c in cols if c in t]].round(3)


def summary(b, company=None):
    def by(col, top=None):
        t = b.groupby(col).agg(Registros=('Kg Neto', 'size'), Toneladas=('Kg Neto', lambda s: s.sum() / 1000),
                               FOB=('U$ FOB Tot', 'sum'), Sostenibles=('Sostenible', lambda s: int((s == 'SI').sum())))
        t['US$/kg FOB'] = t.FOB / (t.Toneladas * 1000)
        t['% sostenible'] = 100 * t.Sostenibles / t.Registros
        t = t.sort_values('Toneladas', ascending=False).reset_index().rename(columns={'FOB': 'FOB US$'})
        return t.head(top) if top else t
    out = {'Por origen': by('Pais de Origen'), 'Por tipo': by('Tipo'), 'Principales importadores (top 15)': by('Importador', 15)}
    if company:
        ruc = re.sub(r'\D', '', str(company))
        if len(ruc) == 11 and 'Cod. Tributario' in b:          # RUC: exact match on the tax ID
            codes = b['Cod. Tributario'].astype(str).str.replace(r'\D', '', regex=True)
            out['Mi empresa'] = b[codes == ruc]
        else:                                                     # otherwise: whole words of the name
            words = r'\b' + r'\s+'.join(re.escape(w) for w in _norm(company).split()) + r'\b'
            out['Mi empresa'] = b[b.Importador.fillna('').map(_norm).str.contains(words, regex=True)]
    return out


def run(paths, out_xlsx, company=None, previous=None):
    """paths: Veritrade exports. previous: optional earlier reports (.xlsx) and/or decisions file (.csv):
    they give remembered expert decisions and price history."""
    df, files, n_dup = load_exports(paths)
    memory = load_memory(previous)
    c = clean(df, memory)
    feats = read_features(c[c.Decision == 'CONSERVAR'])
    b, prices = compare_prices(feats, load_history(previous))
    sust = sustainable_supply(b)
    summ = summary(b, company)
    stats = {'filas': len(df), 'bobinas': len(b), 'revisar': int((c.Decision == 'REVISAR').sum()),
             'eliminados': int((c.Decision == 'ELIMINAR').sum()), 'duplicados': n_dup,
             'memoria': 0 if memory is None else len(memory)}
    write_excel(out_xlsx, b, c, prices, sust, summ, files, stats, company)
    return stats


NAVY, MINT, RED, GREEN, GREY = '14324A', 'E4F0EC', 'FBE3D6', 'DDEFD9', 'F2F2F2'


def write_excel(path, b, c, prices, sust, summ, files, stats, company):
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.formatting.rule import CellIsRule, FormulaRule
    fill = lambda col: PatternFill('solid', fgColor=col)
    new_cols = ['Tipo', 'Gramaje (g/m2)', 'Ancho (cm)', 'Diametro (cm)', 'FOB US$/kg', 'Mediana mercado US$/kg',
                'Precio vs mercado (%)', 'Comparado con', 'Sostenible', 'Atributo', 'Frase encontrada', 'Verificacion']
    bob = b[[x for x in DELIVERED if x in b.columns] + new_cols + ['Partida Aduanera', 'DUA / DAM', 'Cod. Tributario']].copy()
    bob['Fecha'] = pd.to_datetime(bob['Fecha'], errors='coerce').dt.date
    keep_cols = [x for x in DELIVERED if x in c.columns] + ['Partida Aduanera', 'DUA / DAM', 'Motivo']
    rev = c[c.Decision == 'REVISAR'][keep_cols].assign(**{'Tu decision (BOBINA / NO)': ''})
    exc = c[c.Decision == 'ELIMINAR'][keep_cols]
    for t in (rev, exc):
        t['Fecha'] = pd.to_datetime(t['Fecha'], errors='coerce').dt.date
    sheets = [('Bobinas', 'Solo bobinas para conversion: tus 13 columnas de siempre y, a la derecha, tipo, gramaje, medidas, '
                          'precio frente al mercado y sostenibilidad. Verde = mas barato que el mercado; rojo = mas caro (mas de 5%).'),
              ('Revisar', 'Filas que la herramienta no pudo decidir. Escribe BOBINA o NO en la ultima columna; la proxima vez sube '
                          'este Excel como "reporte anterior" y la herramienta recordara tu decision.'),
              ('Excluidos', 'Filas quitadas y el motivo de cada una (respaldo para auditoria).'),
              ('Precios', 'Precio de mercado (mediana y rango P25-P75) por tipo, gramaje, origen y anio. Solo grupos con 5 o mas '
                          'registros de 3 o mas importadores.'),
              ('Sostenible', 'Donde hay oferta con fibra reciclada o certificacion, y su precio frente a la convencional.'),
              ('Importadores', 'Todos los importadores de bobinas para conversion detectados automaticamente: cuanto compran, '
                               'de donde, a quien, a que precio y si compran sostenible. No necesita RUC.'),
              ('Resumen', 'Indicadores principales, totales por origen y tipo' + (', y tus compras frente al mercado.' if company else '.')),
              ('Archivos', 'Archivos procesados con su huella MD5 (para saber exactamente que datos se usaron).')]
    if company:
        sheets.insert(6, ('Mi_empresa', 'Solo las compras de tu empresa, con su precio frente al de otros importadores.'))
    guide = pd.DataFrame(sheets, columns=['Hoja', 'Que contiene'])
    notes = pd.DataFrame({'Hoja': ['', 'Importante'], 'Que contiene': [
        '', 'FSC/PEFC dicho en la descripcion no es prueba: verificar el codigo en el registro publico (info.fsc.org / pefc.org) '
            'antes de usarlo. "Precio vs mercado" compara con OTROS importadores en una ventana de 12 meses.']})
    with pd.ExcelWriter(path, engine='openpyxl') as w:
        pd.concat([guide, notes]).to_excel(w, sheet_name='Como_leer', index=False)
        bob.to_excel(w, sheet_name='Bobinas', index=False)
        rev.to_excel(w, sheet_name='Revisar', index=False)
        exc.to_excel(w, sheet_name='Excluidos', index=False)
        prices.to_excel(w, sheet_name='Precios', index=False)
        sust.to_excel(w, sheet_name='Sostenible', index=False)
        importers(b).to_excel(w, sheet_name='Importadores', index=False)
        own = summ.get('Mi empresa')
        if own is not None:
            own_tab = bob.loc[own.index.intersection(bob.index)] if len(own) else bob.iloc[:0]
            own_tab.to_excel(w, sheet_name='Mi_empresa', index=False)
        files.to_excel(w, sheet_name='Archivos', index=False)
        wb = w.book

        # --- Resumen: indicators first, then the tables
        ws = wb.create_sheet('Resumen', 1)
        ton = b['Kg Neto'].sum() / 1000
        rows = [('Resumen del reporte', None), ('Generado', pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')),
                ('Filas leidas de Veritrade', stats['filas']), ('Bobinas para conversion', stats['bobinas']),
                ('Por revisar (hoja Revisar)', stats['revisar']), ('Excluidas', stats['eliminados']),
                ('Duplicadas quitadas', stats['duplicados']), ('Toneladas de bobinas', round(ton, 1)),
                ('Precio promedio US$/kg FOB', round(b['U$ FOB Tot'].sum() / max(b['Kg Neto'].sum(), 1), 3)),
                ('% con fibra reciclada o certificacion', round(100 * (b.Sostenible == 'SI').mean(), 1) if len(b) else 0)]
        if own is not None:
            pv = own['Precio vs mercado (%)'].dropna()
            rows += [(None, None), ('Mi empresa', None), ('Declaraciones', len(own)),
                     ('Toneladas', round(own['Kg Neto'].sum() / 1000, 1)),
                     ('Precio promedio US$/kg FOB', round(own['U$ FOB Tot'].sum() / max(own['Kg Neto'].sum(), 1), 3) if len(own) else None),
                     ('Diferencia tipica frente al mercado (mediana, %)', round(pv.median(), 1) if len(pv) else None),
                     ('% de compras mas caras que el mercado', round(100 * (pv > 0).mean(), 1) if len(pv) else None),
                     ('Compras sostenibles', int((own.Sostenible == 'SI').sum()))]
        for i, (k, v) in enumerate(rows, 1):
            ws.cell(i, 1, k); ws.cell(i, 2, v)
            if k in ('Resumen del reporte', 'Mi empresa'):
                ws.cell(i, 1).font = Font(bold=True, size=13, color=NAVY)
        r = len(rows) + 2
        for name, t in summ.items():
            if name == 'Mi empresa':
                continue
            ws.cell(r, 1, name).font = Font(bold=True, size=12, color=NAVY)
            for j, col in enumerate(t.columns, 1):
                h = ws.cell(r + 1, j, col); h.font = Font(bold=True, color='FFFFFF'); h.fill = fill(NAVY)
            for i, row in enumerate(t.itertuples(index=False), r + 2):
                for j, v in enumerate(row, 1):
                    cell = ws.cell(i, j, None if pd.isna(v) else v)
                    if isinstance(v, float):
                        cell.number_format = '#,##0.000' if t.columns[j - 1] == 'US$/kg FOB' else '#,##0.0'
            r += len(t) + 4
        ws.column_dimensions['A'].width = 48
        for col in 'BCDEFG':
            ws.column_dimensions[col].width = 15

        # --- formatting of the data sheets
        for ws in wb.worksheets:
            if ws.title == 'Resumen':
                continue
            for cell in ws[1]:
                cell.font = Font(bold=True, color='FFFFFF'); cell.fill = fill(NAVY)
                cell.alignment = Alignment(wrap_text=True, vertical='center')
            for col in ws.columns:
                vals = [len(str(x.value)) for x in col[1:300] if x.value is not None]
                width = max([len(str(col[0].value or ''))] + [min(v, 70) for v in vals])
                ws.column_dimensions[col[0].column_letter].width = min(max(9, width + 2), 72 if ws.title == 'Como_leer' else 55)
            ws.freeze_panes = 'A2'
            if ws.max_row > 1:
                ws.auto_filter.ref = ws.dimensions
            head = {cell.value: cell.column_letter for cell in ws[1]}
            last = ws.max_row
            if 'Precio vs mercado (%)' in head and last > 1:
                L = head['Precio vs mercado (%)']; rng = f'{L}2:{L}{last}'
                ws.conditional_formatting.add(rng, FormulaRule(formula=[f'AND(ISNUMBER({L}2),{L}2>5)'], fill=fill(RED)))
                ws.conditional_formatting.add(rng, FormulaRule(formula=[f'AND(ISNUMBER({L}2),{L}2<-5)'], fill=fill(GREEN)))
            if 'Sostenible' in head and last > 1:
                L = head['Sostenible']
                ws.conditional_formatting.add(f'{L}2:{L}{last}', CellIsRule(operator='equal', formula=['"SI"'], fill=fill(MINT)))
            if 'Tu decision (BOBINA / NO)' in head:
                L = head['Tu decision (BOBINA / NO)']
                for i in range(2, last + 1):
                    ws[f'{L}{i}'].fill = fill('FFF2CC')
            for name, fmt in [('Kg Neto', '#,##0.00'), ('U$ FOB Tot', '#,##0.00'), ('U$ CIF Tot', '#,##0.00'),
                              ('FOB US$/kg', '0.000'), ('Mediana mercado US$/kg', '0.000'), ('US$/kg FOB', '0.000'),
                              ('Toneladas', '#,##0.0'), ('FOB US$', '#,##0'), ('% del volumen', '0.0')]:
                if name in head:
                    for cell in ws[head[name]][1:]:
                        cell.number_format = fmt
        wb['Como_leer'].column_dimensions['B'].width = 110
        for row in wb['Como_leer'].iter_rows(min_row=2):
            row[1].alignment = Alignment(wrap_text=True, vertical='top')
