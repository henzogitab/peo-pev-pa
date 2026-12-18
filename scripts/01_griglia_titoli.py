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
GRUPPO = {'principal': 'principale', 'additional': 'ulteriore', 'post_lauream': 'post_lauream'}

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
out = out.sort_values(['ministry_code', 'gruppo', 'punti'], ascending=[True, True, True])
out.to_csv('data/peo_titoli_griglia.csv', index=False)
print(out.groupby('ministry_code').size())
