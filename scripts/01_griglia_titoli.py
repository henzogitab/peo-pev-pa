"""Griglia completa dei titoli (come da bando) per le 15 procedure PEO Funzionari.

Uso: python scripts/01_griglia_titoli.py CARTELLA_ESTRAZIONI
La cartella contiene i file 03, 05-08 "dataset_criteri_PEO_*.xlsx" (foglio PEO_Titoli).
Per l'Ambiente l'estrazione e' ambigua: la griglia e' trascritta dalla Tabella B
dell'Accordo definitivo PEO 2025 (31/12/2025).
"""
import sys, glob
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
RECORD = {  # procedura del dataset -> record dell'estrazione
    'MEF': 'MEF-PEO-2025-FUN', 'GIU': 'GIU-PEO-2023-FUN', 'INT': 'INT-PEO-2025-FUN',
    'LAV': 'LAV-PEO-2024-FUN', 'MIMIT': 'MIMIT-PEO-2026-FUN', 'MIT': 'MIT-PEO-2025-FUN',
    'SAL': 'SALUTE-PEO-2025-FUN', 'MIM': 'MIM-PEO-2024-FUN', 'MUR': 'MUR-PEO-2024-FUN',
    'MIC': 'MIC-PEO-2025-FUN', 'MASAF': 'MASAF-PEO-2025-AGRICOLTURA-FUN',
    'DIF': 'DIF-PEO-2025-FUN', 'MAECI': 'MAECI-PEO-2025-FUN', 'TUR': 'TUR-PEO-2025-FUN'}
GRUPPO = {'principal': 'principale', 'additional': 'ulteriore', 'post_lauream': 'post_lauream'}  # + 'formazione' (MAECI)

T = pd.concat(pd.read_excel(f, 'PEO_Titoli', header=2)
              for f in sorted(glob.glob(f'{SRC}/0[35678]_dataset_criteri_PEO*.xlsx')))
T = T[T.peo_record_id.isin(RECORD.values())]
inv = {v: k for k, v in RECORD.items()}
out = pd.DataFrame({
    'ministry_code': T.peo_record_id.map(inv),
    'title_rule_id': T.title_rule_id,
    'gruppo': T.cumulation_group.map(GRUPPO),
    'title_level': T.title_level,
    'titolo': T.title_label_normalized,
    'punti': T.points_each,
    'tetto_gruppo': T.title_group_cap,
    'conteggio': T.counting_mode,
    'riferimento': T.evidence_locator.fillna(''),
    'note': T.notes.fillna('')})

mase = [  # Accordo definitivo PEO 2025, Tabella B, Area Funzionari
    ('principale', 'upper_secondary', 'Diploma di scuola secondaria di II grado o di istruzione professionale', 20, 30, 'best_title'),
    ('principale', 'bachelor', 'Laurea triennale', 25, 30, 'best_title'),
    ('principale', 'master_degree', 'Laurea vecchio ordinamento, specialistica o magistrale', 30, 30, 'best_title'),
    ('ulteriore', 'additional_degree', 'Ulteriore diploma di laurea (per ciascun titolo)', 1.5, 4, 'sum_capped'),
    ('ulteriore', 'master_I', 'Master di I livello o corso di perfezionamento almeno annuale', 0.5, 4, 'sum_capped'),
    ('ulteriore', 'master_II', 'Master di II livello', 1.5, 4, 'sum_capped'),
    ('ulteriore', 'specialization', 'Diploma di specializzazione universitaria', 1.5, 4, 'sum_capped'),
    ('ulteriore', 'doctorate', 'Dottorato di ricerca', 3, 4, 'sum_capped'),
    ('ulteriore', 'professional_license', 'Abilitazione professionale post lauream', 2, 4, 'sum_capped')]
out = pd.concat([out, pd.DataFrame([dict(ministry_code='MASE', title_rule_id=f'MASE-PEO-2025-FUN-TIT-B{i+1}',
        gruppo=g, title_level=l, titolo=t, punti=p, tetto_gruppo=c, conteggio=m,
        riferimento='Accordo definitivo PEO 2025, Tabella B', note='')
        for i, (g, l, t, p, c, m) in enumerate(mase)])])
# Correzione nota (docs/verifica_fonti.md, par. 3): nell'estrazione 05 i titoli
# ulteriori LAV-PEO-2024-FUN hanno i valori degli Assistenti. Valori del
# D.D. n. 304 del 17/06/2025, art. 4, par. C.2 (max 3 punti).
out = out[~((out.ministry_code == 'LAV') & (out.gruppo != 'principale'))]
lav = [('doctorate', 'Dottorato, diploma di specializzazione, master di II livello, abilitazione professionale', 3),
       ('master_degree', 'Ulteriore laurea magistrale, specialistica o vecchio ordinamento', 2),
       ('bachelor', 'Ulteriore laurea triennale', 1.4),
       ('postgraduate_master', 'Master di I livello', 1)]
out = pd.concat([out, pd.DataFrame([dict(ministry_code='LAV', title_rule_id=f'LAV-PEO-2024-FUN-TIT-C2-{i+1}',
        gruppo='ulteriore', title_level=l, titolo=t, punti=p, tetto_gruppo=3, conteggio='sum_capped',
        riferimento='D.D. 304/2025, art. 4, par. C.2', note='corretto rispetto all\'estrazione 05')
        for i, (l, t, p) in enumerate(lav)])])

# Formazione MAECI: nel bando sta dentro il criterio titoli (Allegato A del CCI PEO),
# nell'estrazione nel foglio PEO_AltriCriteri.
maeci = [(15, 2), (22, 3), (30, 4)]
out = pd.concat([out, pd.DataFrame([dict(ministry_code='MAECI', title_rule_id=f'MAECI-PEO-2025-FUN-FORM-{i+1}',
        gruppo='formazione', title_level='training_hours', titolo=f'Ore di formazione 2025 certificate dal capo ufficio: almeno {h}',
        punti=p, tetto_gruppo=4, conteggio='best_band', riferimento='CCI PEO 10/11/2025, Allegato A',
        note='sterilizzata nell\'analisi: soglia massima (30 ore) sotto l\'obbligo annuo di 40 ore')
        for i, (h, p) in enumerate(maeci)])])
# Difesa: l'estrazione riguarda il bando 2025; il bando 2026 (prot. 0078616 del
# 30/11/2026) ha la stessa griglia dei titoli (Allegato C1, sezione B).
out.loc[out.ministry_code == 'DIF', 'riferimento'] = 'Bando 2026 prot. 0078616, Allegato C1, sezione B (identica al bando 2025)'
out.loc[out.ministry_code == 'MASAF', 'riferimento'] = 'Avviso PEO 2025 prot. 0049129, Allegato 1, criterio sub c)'
out.loc[out.ministry_code == 'MIC', 'riferimento'] = 'Bando PEO 2025 rep. 2431, Tabella C, voci c1-c9'
out = out.sort_values(['ministry_code', 'gruppo', 'punti'], ascending=[True, True, True])
out.to_csv('data/peo_titoli_griglia.csv', index=False)
print(out.groupby('ministry_code').size())
