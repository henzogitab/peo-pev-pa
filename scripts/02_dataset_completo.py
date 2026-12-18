"""Dataset completo v2.0: tutte le progressioni economiche (PEO) e tra le aree (PEV)
dei Ministeri, per tutte le aree, come scritte nei bandi.

Uso: python scripts/02_dataset_completo.py CARTELLA_ESTRAZIONI
La cartella contiene le estrazioni di lavoro (non pubblicate):
  03, 05-08  dataset_criteri_PEO_*.xlsx  (fogli PEO_*)
  13         dataset_criteri_PEV_ministeri.xlsx (fogli PEV_*)
Lo script:
  1. unisce le estrazioni in tabelle lunghe (schema in docs/schema_dataset_completo.md);
  2. applica le correzioni documentate in docs/verifica_fonti.md;
  3. aggiunge le procedure codificate a mano dal testo integrale degli atti (sezione 3);
  4. scrive i CSV in data/completo/ (senza URL: le fonti sono citate con gli estremi).
Nessun valore e' ricostruito per analogia: le lacune restano vuote e sono segnalate
in extraction_status e notes.
"""
import sys, glob, os
import numpy as np
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'completo')
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------------
# 1. Estrazioni
# ----------------------------------------------------------------------------
peo_files = sorted(glob.glob(f'{SRC}/0[35678]_dataset_criteri_PEO*.xlsx'))
pev_file = glob.glob(f'{SRC}/13_dataset_criteri_PEV*.xlsx')[0]

def load(files, sheet):
    return pd.concat([pd.read_excel(f, sheet, header=2) for f in files], ignore_index=True)

PEO = {k: load(peo_files, f'PEO_{k}') for k in ['Procedure', 'Performance', 'Titoli', 'Esperienza', 'AltriCriteri']}
PEV = {k: load([pev_file], f'PEV_{k}') for k in ['Procedure', 'Accesso', 'Titoli', 'Esperienza', 'Performance', 'Prove', 'AltriCriteri']}
fonti_peo = pd.concat([pd.read_excel(f, [s for s in pd.ExcelFile(f).sheet_names if s.startswith('Fonti')][0], header=2)
                       for f in peo_files], ignore_index=True)
fonti_pev = pd.read_excel(pev_file, 'Sources', header=2)

KEY = {'Performance': 'performance_rule_id', 'Titoli': 'title_rule_id', 'Esperienza': 'experience_rule_id',
       'AltriCriteri': 'other_rule_id', 'Accesso': 'access_path_id', 'Prove': 'test_rule_id'}

def rows(table, sheet, recs):
    """Righe nuove con tutte le colonne del foglio (le mancanti restano vuote)."""
    return pd.DataFrame(recs).reindex(columns=table[sheet].columns)

def add(table, sheet, recs):
    table[sheet] = pd.concat([table[sheet], rows(table, sheet, recs)], ignore_index=True)

def drop_detail(table, rec_col, rec_id, sheets):
    for s in sheets:
        table[s] = table[s][table[s][rec_col] != rec_id]

def clone_peo(src, new, **proc):
    """Copia una procedura PEO e tutte le sue regole cambiando identificativo e campi indicati."""
    p = PEO['Procedure'][PEO['Procedure'].peo_record_id == src].copy()
    assert len(p) == 1, src
    p['peo_record_id'] = new
    for k, v in proc.items():
        p[k] = v
    PEO['Procedure'] = pd.concat([PEO['Procedure'], p], ignore_index=True)
    for s, key in KEY.items():
        if s not in PEO:
            continue
        d = PEO[s][PEO[s].peo_record_id == src].copy()
        d['peo_record_id'] = new
        d[key] = d[key].str.replace(src, new, regex=False)
        PEO[s] = pd.concat([PEO[s], d], ignore_index=True)

# ----------------------------------------------------------------------------
# 2. Correzioni alle estrazioni (docs/verifica_fonti.md)
# ----------------------------------------------------------------------------
# 2a. LAV-PEO-2024-FUN: i titoli ulteriori riportavano i valori degli Assistenti.
#     D.D. n. 304 del 17/06/2025, art. 4, par. C.2 (max 3 punti).
T = PEO['Titoli']
lav_old = T[(T.peo_record_id == 'LAV-PEO-2024-FUN') & (T.points_each < 10)]
src_lav = lav_old.source_id.iloc[0]
PEO['Titoli'] = T.drop(lav_old.index)
add(PEO, 'Titoli', [dict(title_rule_id=f'LAV-PEO-2024-FUN-T-C2-{i+1}', peo_record_id='LAV-PEO-2024-FUN', source_id=src_lav,
    evidence_locator='art. 4, par. C.2', title_group='additional', title_label_normalized=t, title_level=l,
    points_each=p, title_group_cap=3, counting_mode='sum_capped', cumulation_group='additional', value_status='observed',
    notes='corretto rispetto all\'estrazione 05 (valori degli Assistenti)')
    for i, (l, t, p) in enumerate([
        ('doctorate', 'Dottorato, diploma di specializzazione, master di II livello, abilitazione professionale', 3),
        ('master_degree', 'Ulteriore laurea magistrale, specialistica o vecchio ordinamento', 2),
        ('bachelor', 'Ulteriore laurea triennale', 1.4),
        ('postgraduate_master', 'Master di I livello', 1)])])

# 2b. MASE-PEO-2025: regole di dettaglio trascritte dall'Accordo definitivo PEO 2025
#     (Tabella A Assistenti, Tabella B Funzionari), che l'estrazione segnava come ambigue.
mase_perf = [(94.01, 100, 40), (90, 94, 38), (80, 89.99, 35), (70, 79.99, 30), (60, 69.99, 20), (50.01, 59.99, 15), (0, 50, 0)]
mase_esp = [('Servizio nella PA (anzianita complessiva)', 0.30),
            ('Servizio presso il MASE dall\'ultima progressione economica', 4.0),
            ('Servizio presso altra PA dall\'ultima progressione economica', 2.0)]
mase_tit = {
    'ASS': ([('primary_or_lower_secondary', 'Licenza elementare o diploma di scuola secondaria di primo grado', 24),
             ('professional_qualification', 'Diploma di qualifica professionale (triennale)', 26),
             ('upper_secondary', 'Diploma di scuola secondaria di II grado o di istruzione professionale', 28),
             ('bachelor', 'Laurea triennale', 30),
             ('master_degree', 'Laurea vecchio ordinamento, specialistica o magistrale', 32)], 32,
            [1.5, 0.5, 1.5, 1.5, 2, 2], 2, 'Tabella A'),
    'FUN': ([('upper_secondary', 'Diploma di scuola secondaria di II grado o di istruzione professionale', 20),
             ('bachelor', 'Laurea triennale', 25),
             ('master_degree', 'Laurea vecchio ordinamento, specialistica o magistrale', 30)], 30,
            [1.5, 0.5, 1.5, 1.5, 3, 2], 4, 'Tabella B')}
mase_ult = [('additional_degree', 'Ulteriore diploma di laurea (per ciascun titolo)'),
            ('master_I', 'Master di I livello o corso di perfezionamento almeno annuale'),
            ('master_II', 'Master di II livello'),
            ('specialization', 'Diploma di specializzazione universitaria'),
            ('doctorate', 'Dottorato di ricerca'),
            ('professional_license', 'Abilitazione professionale post lauream')]
for a, (base, cap_b, ult_pts, cap_u, tab) in mase_tit.items():
    rid = f'MASE-PEO-2025-{a}'
    drop_detail(PEO, 'peo_record_id', rid, ['Performance', 'Titoli', 'Esperienza'])
    loc = f'Accordo definitivo PEO 2025, {tab}'
    add(PEO, 'Performance', [dict(performance_rule_id=f'{rid}-PERF-{i+1}', peo_record_id=rid, source_id='MASE-PEO-2025-ACC',
        evidence_locator=loc, evaluation_years='2022;2023;2024', years_count=3, aggregation_method='mean',
        raw_scale_min=0, raw_scale_max=100, conversion_type='bands', band_order=i+1, threshold_lower=lo, lower_inclusive=True,
        threshold_upper=hi, upper_inclusive=True, procedure_points=p, performance_score_cap=40, value_status='observed',
        missing_evaluation_rule='non valutati (per motivi diversi da disciplina e scarso rendimento) = 0 punti' if p == 0 else np.nan)
        for i, (lo, hi, p) in enumerate(mase_perf)])
    add(PEO, 'Esperienza', [dict(experience_rule_id=f'{rid}-EXP-{i+1}', peo_record_id=rid, source_id='MASE-PEO-2025-ACC',
        evidence_locator=loc, service_scope=s, time_unit='year', points_per_unit=p, experience_score_cap=26,
        fraction_rule='frazione pari o superiore a 6 mesi = un anno', value_status='observed')
        for i, (s, p) in enumerate(mase_esp)])
    add(PEO, 'Titoli', [dict(title_rule_id=f'{rid}-T-{i+1}', peo_record_id=rid, source_id='MASE-PEO-2025-ACC', evidence_locator=loc,
        title_group='principal', title_label_normalized=t, title_level=l, points_each=p, title_group_cap=cap_b,
        counting_mode='best_title', cumulation_group='principal', value_status='observed') for i, (l, t, p) in enumerate(base)]
        + [dict(title_rule_id=f'{rid}-T-U{i+1}', peo_record_id=rid, source_id='MASE-PEO-2025-ACC', evidence_locator=loc,
        title_group='additional', title_label_normalized=t, title_level=l, points_each=p, title_group_cap=cap_u,
        counting_mode='each', cumulation_group='additional', value_status='observed',
        notes='per ciascun titolo; somma con il titolo di studio entro il massimo di 34')
        for i, ((l, t), p) in enumerate(zip(mase_ult, ult_pts))])
    i = PEO['Procedure'].peo_record_id == rid
    PEO['Procedure'].loc[i, ['extraction_status', 'verification_status']] = ['verified', 'double_check']
    PEO['Procedure'].loc[i, 'notes'] = (f'Criteri trascritti dall\'Accordo definitivo PEO 2025, {tab}. Maggiorazione 2% (6-10 anni) '
                                        'o 3% (oltre 10 anni) di esperienza + capacita culturali, max 1,8; totale massimo 101,8.')

# 2c. Turismo Funzionari: id di fonte gia' presente; nessuna correzione di valori.

# ----------------------------------------------------------------------------
# 3. Procedure aggiunte dal testo integrale degli atti (cartella fonti)
# ----------------------------------------------------------------------------
NEW_SOURCES = []
def fonte(source_id, procedure_id, ministry, year, area, act_type, act_role, act_date, citation, pages='', notes=''):
    NEW_SOURCES.append(dict(source_id=source_id, procedure_id=procedure_id, ministry_code=ministry, reference_year=year,
        area=area, act_type=act_type, act_role=act_role, act_date=act_date, citation_short=citation,
        relevant_pages=pages, verification_status='testo integrale', notes=notes))

# 3a. Turismo, PEO 2025 Assistenti: stessa struttura dei Funzionari (40/30/30),
#     titoli diversi (art. 6 del bando Assistenti).
fonte('TUR-PEO-2025-BAN-ASS', 'TUR-PEO-2025', 'TUR', 2025, 'Assistenti', 'bando', 'attuazione e criteri', '',
      'Ministero del turismo, Bando PEO Area Assistenti 2025', 'artt. 3-6')
clone_peo('TUR-PEO-2025-FUN', 'TUR-PEO-2025-ASS', area='Assistenti', implementing_source_id='TUR-PEO-2025-BAN-ASS',
          beneficiaries_planned=3, ordinary_access_title_area='upper_secondary',
          notes='Bando Area Assistenti 2025: performance (8 fasce, 25-40) ed esperienza (2 / 2,5 / 1,5 punti per anno) '
                'identiche ai Funzionari; maggiorazione 5% di b) + c) per chi non progredisce da oltre 6 anni.')
for s in ['Performance', 'Esperienza']:
    PEO[s].loc[PEO[s].peo_record_id == 'TUR-PEO-2025-ASS', 'source_id'] = 'TUR-PEO-2025-BAN-ASS'
drop_detail(PEO, 'peo_record_id', 'TUR-PEO-2025-ASS', ['Titoli'])
tur_base = [('upper_secondary', 'Diploma di istruzione secondaria di II grado (4 o 5 anni)', 22),
            ('university_diploma', 'Diploma universitario', 23),
            ('bachelor', 'Laurea breve o di primo livello', 24),
            ('master_degree', 'Laurea specialistica, vecchio ordinamento o magistrale', 26)]
tur_agg = [('additional_bachelor', 'Ulteriore laurea breve o di primo livello', 2),
           ('additional_master_degree', 'Ulteriore laurea specialistica, vecchio ordinamento o magistrale', 3),
           ('master_I', 'Master di I livello', 2), ('master_II', 'Master di II livello o diploma di specializzazione', 3),
           ('doctorate', 'Dottorato', 4), ('professional_license', 'Abilitazione professionale', 4),
           ('professional_attestation', 'Attestazione ex art. 7 L. 4/2013', 2)]
add(PEO, 'Titoli', [dict(title_rule_id=f'TUR-PEO-2025-ASS-T-{i+1}', peo_record_id='TUR-PEO-2025-ASS', source_id='TUR-PEO-2025-BAN-ASS',
    evidence_locator='art. 6, tabella Assistenti', title_group='principal', title_label_normalized=t, title_level=l, points_each=p,
    title_group_cap=26, counting_mode='best_title', cumulation_group='principal', value_status='observed')
    for i, (l, t, p) in enumerate(tur_base)]
    + [dict(title_rule_id=f'TUR-PEO-2025-ASS-T-A{i+1}', peo_record_id='TUR-PEO-2025-ASS', source_id='TUR-PEO-2025-BAN-ASS',
    evidence_locator='art. 6, tabella Assistenti', title_group='additional', title_label_normalized=t, title_level=l, points_each=p,
    title_group_cap=4, counting_mode='sum_capped', cumulation_group='additional', value_status='observed')
    for i, (l, t, p) in enumerate(tur_agg)])

# 3b. Difesa, sviluppi economici 2026 (prot. M_D A0582CC REG2026 0078616 del 30/11/2026):
#     Allegati C1-C3 identici al bando 2025; nuovi contingenti.
fonte('DIF-PEO-2026-BAN', 'DIF-PEO-2026', 'DIF', 2026, 'Operatori;Assistenti;Funzionari', 'bando', 'attuazione e criteri', '2026-11-30',
      'Ministero della difesa, Bando sviluppi economici 2026, prot. M_D A0582CC REG2026 0078616 del 30/11/2026', 'art. 1; Allegati C1-C3')
for a, n in [('OPR', 41), ('ASS', 4153), ('FUN', 706)]:
    clone_peo(f'DIF-PEO-2025-{a}', f'DIF-PEO-2026-{a}', procedure_id='DIF-PEO-2026', reference_year=2026,
              implementing_source_id='DIF-PEO-2026-BAN', beneficiaries_planned=n,
              notes='Allegati C1-C3 del bando 2026 identici a quelli del bando 2025 (verificato sul testo integrale).')
    for s in ['Performance', 'Titoli', 'Esperienza', 'AltriCriteri']:
        PEO[s].loc[PEO[s].peo_record_id == f'DIF-PEO-2026-{a}', 'source_id'] = 'DIF-PEO-2026-BAN'

# 3c. Giustizia, Archivi notarili (UCAN), fasce economiche 2023: stessa Tabella A
#     dell'Accordo 22/03/2023 usata dal DOG (30/30/30), piu' criteri di direzione e
#     reggenza dentro il tetto dell'esperienza (art. 4, c. 2, lett. d-h).
fonte('GIU-UCAN-PEO-2023-AVV', 'GIU-UCAN-PEO-2023', 'GIU', 2023, 'Operatori;Assistenti;Funzionari', 'avviso', 'attuazione e criteri',
      '2023-07-06', 'Ministero della giustizia, Ufficio centrale degli archivi notarili, Provvedimento 6 luglio 2023 (Accordo 22/03/2023)',
      'artt. 1, 4', 'Testo OCR parziale nei titoli ulteriori: valori presi dalla Tabella A dell\'Accordo, identica al DOG.')
ucan = [('d', 'Direzione, anche in reggenza, di ufficio dirigenziale dell\'Amministrazione degli archivi notarili (ultimo biennio)', 'year', 4, np.nan),
        ('e', 'Direzione, anche in reggenza, di archivio notarile distrettuale o funzioni vicarie (ultimo biennio)', 'year', 3, np.nan),
        ('f', 'Reggenza aggiuntiva di archivio notarile distrettuale (ultimo biennio)', 'year', 2, np.nan),
        ('g', 'Direzione, anche in reggenza, di archivi notarili sussidiari (ultimo biennio)', 'year', 1.5, np.nan),
        ('h', 'Applicazioni esterne per esigenze di servizio (ultimo biennio)', 'day', 0.05, 2)]
for a, n in [('OPR', 23), ('ASS', 51), ('FUN', 31)]:
    rid = f'GIU-UCAN-PEO-2023-{a}'
    clone_peo(f'GIU-PEO-2023-{a}', rid, procedure_id='GIU-UCAN-PEO-2023', agreement_source_id='GIU-PEO-2023-ACC-DOG',
              implementing_source_id='GIU-UCAN-PEO-2023-AVV', beneficiaries_planned=n, professional_family='Archivi notarili',
              notes='Posti per profilo e fascia di destinazione nell\'art. 1 dell\'avviso (105 in tutto). Criteri della Tabella A '
                    'dell\'Accordo 22/03/2023; le voci d-h concorrono al tetto di 30 punti dell\'esperienza.')
    for s in ['Performance', 'Titoli', 'Esperienza']:
        PEO[s].loc[PEO[s].peo_record_id == rid, 'source_id'] = 'GIU-UCAN-PEO-2023-AVV'
    add(PEO, 'Esperienza', [dict(experience_rule_id=f'{rid}-EXP-{k.upper()}', peo_record_id=rid, source_id='GIU-UCAN-PEO-2023-AVV',
        evidence_locator=f'art. 4, c. 2, lett. {k})', service_scope=t, time_unit=u, points_per_unit=p,
        experience_score_cap=30, value_status='observed',
        notes=(f'tetto della voce {cap} punti; ' if cap == cap else '') + 'frazione pari o superiore a sei mesi = un anno')
        for k, t, u, p, cap in ucan])

# 3d. PEV MEF 2023 (bandi prot. 95161 e 95163 del 04/08/2023)
def pev_proc(rid, proc, ministry, name, year, src, dst, fam, prof, vac, impl, pub, deadline, maxes, notes, ptype='PEV-transitoria', scope='Nazionale', agr=np.nan):
    acc, add_t, esp, perf, test, oth = maxes
    add(PEV, 'Procedure', [dict(pev_record_id=rid, procedure_id=proc, ministry_code=ministry, ministry_name=name, reference_year=year,
        procedure_type=ptype, source_area=src, destination_area=dst, professional_family=fam, profile=prof, territorial_scope=scope,
        agreement_source_id=agr, implementing_source_id=impl, publication_date=pub, application_deadline=deadline, vacancies=vac,
        total_score_max=100, access_titles_score_max=acc, additional_titles_score_max=add_t, experience_score_max=esp,
        performance_score_max=perf, tests_score_max=test, other_score_max=oth, component_score_sum=sum(maxes),
        score_total_check='OK' if abs(sum(maxes) - 100) < 1e-9 else 'CHECK', extraction_status='complete',
        verification_status='single_check', notes=notes)])

def pev_detail(rid, impl, access, titles, esp, tests=(), others=(), perf=()):
    add(PEV, 'Accesso', [dict(access_path_id=f'{rid}-ACC-{i+1}', pev_record_id=rid, source_id=impl, evidence_locator='Requisiti di ammissione',
        path_order=i+1, path_relation='alternative', required_title_label=t, required_title_level=l, minimum_experience_years=y,
        experience_scope=sc, admission_only=True, also_scored=True, value_status='observed') for i, (t, l, y, sc) in enumerate(access)])
    add(PEV, 'Titoli', [dict(title_rule_id=f'{rid}-TIT-{i+1}', pev_record_id=rid, source_id=impl, evidence_locator=loc,
        title_group=g, title_label_normalized=t, title_level=l, used_in_access_path=(g == 'instruction'),
        additional_to_access_title=(g != 'instruction'), points_each=p, title_group_cap=cap,
        counting_mode='highest_title' if g == 'instruction' else 'cumulative_with_cap', cumulation_allowed=(g != 'instruction'),
        value_status='observed') for i, (g, l, t, p, cap, loc) in enumerate(titles)])
    add(PEV, 'Esperienza', [dict(experience_rule_id=f'{rid}-ESP-{i+1}', pev_record_id=rid, source_id=impl, evidence_locator=loc,
        experience_type=ty, source_area_only=(ty == 'source_area'), time_unit=u, points_per_unit=p, experience_score_cap=cap,
        fraction_rule=fr, value_status='observed', notes=nt) for i, (ty, u, p, cap, fr, loc, nt) in enumerate(esp)])
    add(PEV, 'Prove', [dict(test_rule_id=f'{rid}-PROVA-{i+1}', pev_record_id=rid, source_id=impl, evidence_locator=loc, test_type=ty,
        sequence_order=i+1, topics=top, questions_count=q, duration_minutes=dur, score_min=0, score_max=mx, passing_score=pas,
        weight_in_total=mx, is_eliminatory=pas == pas, score_correct=c, score_blank=b, score_wrong=w, scoring_method=meth,
        value_status='observed', notes=nt) for i, (ty, top, q, dur, mx, pas, c, b, w, meth, loc, nt) in enumerate(tests)])
    add(PEV, 'AltriCriteri', [dict(other_rule_id=f'{rid}-ALT-{i+1}', pev_record_id=rid, source_id=impl, evidence_locator=loc,
        criterion_family=fam, criterion_label_normalized=t, unit=u, points_each=p, criterion_cap=cap, counting_mode=cm,
        value_status='observed', notes=nt) for i, (fam, t, u, p, cap, cm, loc, nt) in enumerate(others)])
    add(PEV, 'Performance', [dict(performance_rule_id=f'{rid}-PERF-{i+1}', pev_record_id=rid, source_id=impl, evidence_locator=loc,
        evaluation_years=yrs, years_count=3, aggregation_method='mean', raw_scale_min=0, raw_scale_max=100, conversion_type='bands',
        band_order=i+1, threshold_lower=lo, threshold_upper=hi, procedure_points=p, performance_score_cap=cap, value_status='observed')
        for i, (lo, hi, p, cap, yrs, loc) in enumerate(perf)])

MEF = 'Ministero dell\'economia e delle finanze'
fonte('MEF-PEV-2023-BAN-AF', 'MEF-PEV-2023-AF', 'MEF', 2023, 'Assistenti→Funzionari', 'decreto', 'attuativo', '2023-08-04',
      'MEF, Dipartimento dell\'amministrazione generale, del personale e dei servizi, prot. 95161 del 04/08/2023', 'artt. 1-7')
fonte('MEF-PEV-2023-BAN-OA', 'MEF-PEV-2023-OA', 'MEF', 2023, 'Operatori→Assistenti', 'decreto', 'attuativo', '2023-08-04',
      'MEF, Dipartimento dell\'amministrazione generale, del personale e dei servizi, prot. 95163 del 04/08/2023', 'artt. 1-7')
mef_ult = [('postgraduate', 'university_diploma', 'Ulteriore diploma universitario', 1), ('postgraduate', 'bachelor', 'Ulteriore laurea triennale', 1),
           ('postgraduate', 'master_degree', 'Ulteriore laurea magistrale, specialistica o vecchio ordinamento', 1.5),
           ('postgraduate', 'master_I', 'Master di I livello', 1), ('postgraduate', 'master_II', 'Master di II livello', 2),
           ('postgraduate', 'specialization', 'Diploma di specializzazione', 2.5), ('postgraduate', 'perfecting_course', 'Corso di perfezionamento con esame finale', 1),
           ('postgraduate', 'doctorate', 'Dottorato di ricerca', 3), ('postgraduate', 'professional_license', 'Abilitazione professionale con esame di Stato', 1)]
mef_esp = lambda area: [('source_area', 'year', 1.6, 40, 'frazione pari o superiore a sei mesi = un anno; anzianita prima del 17/02/1999 non valutata', 'art. 4',
                         f'Servizio nell\'{area} o area equivalente')]
for fam, prof, n in [('Giuridico-amministrativa e di organizzazione', 'Funzionario giuridico-amministrativo e di organizzazione', 355),
                     ('Economico-finanziaria e contabile', 'Funzionario economico-finanziario e contabile', 163),
                     ('Tecnica', 'Funzionario tecnico', 59), ('Dati', 'Funzionario dati', 20),
                     ('Ruolo locale di Bolzano', 'Funzionario (ruolo locale Provincia autonoma di Bolzano)', 3)]:
    rid = f'MEF-PEV-2023-AF-{fam.split()[0].split("-")[0].upper()}'
    pev_proc(rid, 'MEF-PEV-2023-AF', 'MEF', MEF, 2023, 'Assistenti', 'Funzionari', fam, prof, n, 'MEF-PEV-2023-BAN-AF', '2023-08-04', '2023-09-15',
             (25, 5, 40, 0, 30, 0), 'Test finale di autoformazione su banche dati rese disponibili dall\'Amministrazione (art. 7); '
             'si puo concorrere per al massimo due famiglie.' + (' Posti riservati al ruolo locale di Bolzano (art. 1, c. 2).' if n == 3 else ''),
             scope='Provincia autonoma di Bolzano' if n == 3 else 'Nazionale')
    pev_detail(rid, 'MEF-PEV-2023-BAN-AF',
        [('Laurea triennale o magistrale', 'bachelor', 5, 'Area Assistenti o equivalente'), ('Diploma secondario superiore', 'upper_secondary', 10, 'Area Assistenti o equivalente')],
        [('instruction', 'upper_secondary', 'Diploma di scuola secondaria di secondo grado o di istruzione professionale', 15, 25, 'art. 5'),
         ('instruction', 'university_diploma', 'Diploma universitario', 20, 25, 'art. 5'), ('instruction', 'bachelor', 'Laurea triennale', 20, 25, 'art. 5'),
         ('instruction', 'master_degree', 'Laurea magistrale, specialistica o vecchio ordinamento', 25, 25, 'art. 5')]
        + [(g, l, t, p, 5, 'art. 6, c. 2') for g, l, t, p in mef_ult],
        mef_esp('Area seconda (Assistenti)'),
        tests=[('written', 'Materie differenziate per famiglia professionale (art. 7, c. 2)', 30, 60, 30, np.nan, 1, 0, -0.25,
                'Risposta esatta 1, omessa 0, errata -0,25; tre opzioni per quesito', 'artt. 6, c. 3 e 7',
                'Test conclusivo di un percorso di autoformazione individuale su banche dati pubblicate dall\'Amministrazione')])
for fam, prof, n in [('Amministrativo-economica', 'Assistente amministrativo-economico', 244), ('Tecnico-informatica', 'Assistente tecnico-informatico', 29),
                     ('Ruolo locale di Bolzano', 'Assistente (ruolo locale Provincia autonoma di Bolzano)', 1)]:
    rid = f'MEF-PEV-2023-OA-{fam.split()[0].split("-")[0].upper()}'
    pev_proc(rid, 'MEF-PEV-2023-OA', 'MEF', MEF, 2023, 'Operatori', 'Assistenti', fam, prof, n, 'MEF-PEV-2023-BAN-OA', '2023-08-04', '2023-09-15',
             (25, 5, 40, 0, 0, 30), 'Curriculum vitae valutato dalla commissione (art. 7, max 30).' + (' Posto riservato al ruolo locale di Bolzano.' if n == 1 else ''),
             scope='Provincia autonoma di Bolzano' if n == 1 else 'Nazionale')
    pev_detail(rid, 'MEF-PEV-2023-BAN-OA',
        [('Diploma secondario superiore', 'upper_secondary', 5, 'Area Operatori o equivalente'), ('Assolvimento dell\'obbligo scolastico', 'compulsory_schooling', 8, 'Area Operatori o equivalente')],
        [('instruction', 'lower_secondary', 'Diploma di scuola secondaria di primo grado', 15, 25, 'art. 5'),
         ('instruction', 'upper_secondary', 'Diploma di scuola secondaria di secondo grado o di istruzione professionale', 25, 25, 'art. 5')]
        + [(g, l, t.replace('Ulteriore ', '').capitalize(), p, 5, 'art. 6, c. 2') for g, l, t, p in mef_ult],
        mef_esp('Area prima (Operatori)'),
        others=[('curriculum', 'Curriculum vitae (conoscenze linguistiche e informatiche, esperienze lavorative coerenti con la famiglia)', 'evaluation', np.nan, 30,
                 'commission_judgement', 'art. 7', 'Valutazione della commissione su format allegato al bando')])

# 3e. PEV Giustizia DOG 2026 (decreto 26/06/2026, prot. 7862)
fonte('GIU-PEV-2026-BAN-DOG', 'GIU-PEV-2026-DOG', 'GIU', 2026, 'Assistenti→Funzionari', 'decreto', 'attuativo', '2026-06-26',
      'Ministero della giustizia, Dipartimento dell\'organizzazione giudiziaria, Decreto 26 giugno 2026, prot. n. 7862', 'artt. 1-6')
rid = 'GIU-PEV-2026-DOG-FUNZIONARIO-SERVIZI-GIUDIZIARI-1'
pev_proc(rid, 'GIU-PEV-2026-DOG', 'GIU', 'Ministero della giustizia', 2026, 'Assistenti', 'Funzionari', 'Organizzazione giudiziaria',
         'Funzionario dei servizi giudiziari', 1500, 'GIU-PEV-2026-BAN-DOG', '2026-06-26', '2026-07-29', (35, 0, 35, 0, 30, 0),
         'Titoli ulteriori sommati al titolo di accesso entro il massimo di 35. Bonus di 0,50 ai vincitori del concorso '
         'per 2.700 cancellieri esperti (art. 4, c. 5), oltre il massimo di 100. Posti ripartiti sul territorio dopo la rimodulazione delle piante organiche.',
         agr='GIU-PEV-2026-CCNI')
fonte('GIU-PEV-2026-CCNI', 'GIU-PEV-2026-DOG', 'GIU', 2026, 'Assistenti→Funzionari', 'accordo', 'base', '2026-04-29',
      'Ministero della giustizia, CCNI stralcio sulle famiglie professionali e Intesa del 29/04/2026', '', 'citato nel decreto; testo non acquisito')
PEV['Procedure'].loc[PEV['Procedure'].pev_record_id == rid, 'access_titles_score_max'] = 35
pev_detail(rid, 'GIU-PEV-2026-BAN-DOG',
    [('Laurea triennale o magistrale', 'bachelor', 5, 'Area Assistenti o equivalente dell\'Organizzazione giudiziaria'),
     ('Diploma secondario superiore', 'upper_secondary', 10, 'Area Assistenti o equivalente dell\'Organizzazione giudiziaria')],
    [('instruction', 'upper_secondary', 'Diploma di scuola secondaria di secondo grado o di istruzione professionale', 27, 35, 'art. 5, c. 2, lett. a'),
     ('instruction', 'bachelor', 'Laurea triennale', 30, 35, 'art. 5, c. 2, lett. a'),
     ('instruction', 'master_degree', 'Laurea magistrale, specialistica, a ciclo unico o vecchio ordinamento', 33, 35, 'art. 5, c. 2, lett. a'),
     ('postgraduate', 'master_I', 'Master universitario di I livello', 1, 35, 'art. 5, c. 2, lett. b'),
     ('postgraduate', 'master_II', 'Master universitario di II livello o diploma di specializzazione', 1.5, 35, 'art. 5, c. 2, lett. b'),
     ('postgraduate', 'doctorate', 'Dottorato, abilitazioni o iscrizioni ad albi vigilati dal Ministero della giustizia, connessi alla famiglia', 2, 35, 'art. 5, c. 2, lett. b')],
    [('source_area', 'year', 1, 35, 'frazione pari o superiore a sei mesi = un anno', 'art. 4, c. 3, tipologia A', 'Area Assistenti del Ministero della giustizia'),
     ('other_justice_area', 'year', 0.75, 35, 'frazione pari o superiore a sei mesi = un anno', 'art. 4, c. 3, tipologia B', 'Altra area del Ministero della giustizia'),
     ('other_public_administration', 'year', 0.5, 35, 'frazione pari o superiore a sei mesi = un anno', 'art. 4, c. 3, tipologia C', 'Altra PA o altro comparto')],
    tests=[('written', 'Procedura penale, procedura civile, servizi di cancelleria, diritto amministrativo (contratti pubblici, trasparenza, responsabilita)',
            30, 30, 30, 21, 1, 0, 0, 'Risposta esatta 1, omessa o errata 0', 'art. 6', 'Prova superata con 21/30')],
    others=[('bonus', 'Vincitori del concorso per 2.700 cancellieri esperti (G.U. n. 96 dell\'11/12/2020)', 'flag', 0.5, 0.5, 'flag', 'art. 4, c. 5',
             'Punteggio aggiuntivo complessivo')])

# 3f. PEV Cultura Operatori -> Assistenti (D.D. DG-OR rep. 239 del 18/02/2025)
fonte('MIC-PEV-2025-BAN-OA', 'MIC-PEV-2025-OA', 'MIC', 2025, 'Operatori→Assistenti', 'decreto', 'attuativo', '2025-02-18',
      'Ministero della cultura, Decreto DG-OR rep. 239 del 18/02/2025', 'artt. 1-3, 6')
rid = 'MIC-PEV-2025-OA-ASSISTENTI-1'
pev_proc(rid, 'MIC-PEV-2025-OA', 'MIC', 'Ministero della cultura', 2025, 'Operatori', 'Assistenti',
         'Amministrativa e gestionale; Promozione e gestione dei servizi culturali ed educazione al patrimonio', 'Assistente', 197,
         'MIC-PEV-2025-BAN-OA', '2025-02-18', '2025-03-21', (25, 10, 50, 0, 0, 15),
         'Posti non ripartiti tra le due famiglie nel bando; graduatorie regionali per famiglia (art. 6). Esperienza di ruolo e pre-ruolo nel MiC.')
pev_detail(rid, 'MIC-PEV-2025-BAN-OA',
    [('Diploma secondario superiore', 'upper_secondary', 5, 'Area Operatori o equivalente'), ('Assolvimento dell\'obbligo scolastico', 'compulsory_schooling', 8, 'Area Operatori o equivalente')],
    [('instruction', 'lower_secondary', 'Diploma di scuola secondaria di primo grado', 15, 25, 'art. 3, c. 5'),
     ('instruction', 'upper_secondary', 'Diploma di scuola secondaria di secondo grado o di istruzione professionale (3, 4 o 5 anni)', 25, 25, 'art. 3, c. 5')]
    + [('postgraduate', l, t, p, 10, 'art. 3, c. 6, lett. a') for l, t, p in [
        ('bachelor', 'Laurea triennale, di primo livello o diploma universitario', 3), ('master_degree', 'Laurea magistrale o specialistica', 2),
        ('single_cycle_degree', 'Laurea vecchio ordinamento o a ciclo unico', 5), ('master_I', 'Master di I livello', 2), ('master_II', 'Master di II livello', 3),
        ('specialization', 'Diploma di specializzazione', 3.5), ('perfecting_course', 'Corso di perfezionamento con esame finale', 2),
        ('doctorate', 'Dottorato di ricerca', 4), ('professional_license', 'Abilitazione professionale con esame di Stato', 1)]],
    [('source_area', 'year', 5, 50, 'frazione superiore a sei mesi e un giorno = un anno; frazione fino a sei mesi = 2,5 punti', 'art. 3, c. 3',
      'Ruolo e pre-ruolo nel MiC')],
    others=[('curriculum', 'Curriculum vitae (competenze linguistiche e informatiche certificate, esperienze coerenti con la famiglia)', 'evaluation', np.nan, 15,
             'commission_judgement', 'art. 3, c. 6, lett. b', 'Valutazione della commissione su format allegato al bando')])

# 3g. PEV Cultura a regime (rep. 956): testo integrale ora disponibile, Allegato 2 no.
i = PEV['Procedure'].procedure_id == 'MIC-PEV-2025-REG'
PEV['Procedure'].loc[i, 'extraction_status'] = 'complete_annex_missing'
PEV['Procedure'].loc[i, 'verification_status'] = 'single_check'
PEV['Procedure'].loc[i, 'notes'] = ('Massimi verificati sul testo integrale del D.D. rep. 956 del 26/06/2025 (esperienza 30, competenze 35, '
    'performance 10, prova 25). Il dettaglio delle competenze per posizione (Allegato 2) non e\' nel testo acquisito.')

# ----------------------------------------------------------------------------
# 4. Fonti: aggiornamenti dalle verifiche sul testo integrale e uscita
# ----------------------------------------------------------------------------
fonti = pd.concat([fonti_peo.assign(ministry_code=fonti_peo.source_id.str.split('-').str[0]), fonti_pev], ignore_index=True)
# Stato di verifica: testo integrale se il file della fonte e' nella cartella (sources/documenti_cartella.txt)
import re
norm = lambda x: re.sub(r'[^a-z0-9]', '', re.sub(r'(\(\d\))|(\.pdf|\.docx|\.sign|\.md)', '', str(x).lower()))
here = {norm(l) for l in open(os.path.join(os.path.dirname(OUT), '..', 'sources', 'documenti_cartella.txt'), encoding='utf-8')
        if not l.startswith('#')}
in_folder = fonti.file_name_canonical.map(lambda f: any(len(norm(f)) > 8 and (norm(f) in h or h in norm(f)) for h in here))
vmap = {'verificato-file;verificato-web': 'testo integrale', 'verificato-web;da-acquisire': 'web; file non acquisito',
        'verificato-web': 'web'}
fonti['verification_status'] = fonti.verification_status.map(vmap).fillna(fonti.verification_status)
fonti.loc[in_folder, 'verification_status'] = 'testo integrale'
# file presenti nella cartella con un nome diverso da quello registrato nell'estrazione
fonti.loc[fonti.source_id.isin(['MASAF-PEO-2024-BAN', 'MASE-PEO-2025-BAN', 'MIC-PEO-2023-BAN', 'MIC-PEV-2025-BAN-REG']),
          'verification_status'] = 'testo integrale'
fonti['verification_status'] = fonti.verification_status.fillna('web (file non nella cartella)')
fonti = fonti.drop(columns=['source_url', 'file_name_canonical'], errors='ignore')
upd = {
    'MIT-PEO-2025-BAN': ('Ministero delle infrastrutture e dei trasporti, D.D. rep. 84 del 22/10/2025', 'testo integrale'),
    'MIC-PEO-2025-ACC': ('Ministero della cultura, Accordo progressioni economiche all\'interno delle aree del 27/11/2025', 'citato; criteri letti nel bando'),
    'DIF-PEO-2025-BAN': ('Ministero della difesa, Bando sviluppi economici 2025', 'testo integrale'),
    'MASAF-PEO-2025-BAN': ('Ministero dell\'agricoltura, avviso PEO 2025, prot. 0049129 del 02/02/2026', 'testo integrale'),
    'GIU-PEO-2023-AVV-DOG': ('Ministero della giustizia, DOG, Avviso 21 settembre 2023 (Accordo 22/03/2023)', 'testo integrale'),
    'MASE-PEO-2025-ACC': ('Ministero dell\'ambiente, Accordo definitivo PEO 2025, Tabelle A e B', 'testo integrale')}
for sid, (cit, ver) in upd.items():
    fonti.loc[fonti.source_id == sid, ['citation_short', 'verification_status']] = [cit, ver]
fonte('MIC-PEO-2025-BAN', 'MIC-PEO-2025', 'MIC', 2025, 'Operatori;Assistenti;Funzionari', 'decreto', 'attuazione e criteri', '2026-08-10',
      'Ministero della cultura, D.D. DG-RUO rep. 2431 del 10/08/2026 (Tabelle A, B, C)', 'art. 4; Tabelle A-C',
      'Sostituito dal D.D. rep. 2507 del 21/08/2026 (non acquisito), che secondo la circolare n. 176/2026 mantiene criteri e Tabelle A, B, C')
fonte('MIC-PEO-2025-CIR', 'MIC-PEO-2025', 'MIC', 2025, 'Operatori;Assistenti;Funzionari', 'circolare', 'interpretativo', '2026-08-21',
      'Ministero della cultura, Circolare DG-RUO n. 176 del 21/08/2026, prot. 0027177-P', 'par. 3')
fonti.loc[fonti.source_id == 'MIC-PEV-2025-BAN-REG', 'notes'] = 'Allegati 1 e 2 non acquisiti'
p = PEO['Procedure']
p.loc[p.peo_record_id.str.startswith('MIC-PEO-2025'), 'implementing_source_id'] = 'MIC-PEO-2025-BAN'
p.loc[p.peo_record_id.str.startswith('MIC-PEO-2025'), 'additional_source_ids'] = 'MIC-PEO-2025-CIR'
fonti = pd.concat([fonti, pd.DataFrame(NEW_SOURCES)], ignore_index=True).drop_duplicates('source_id', keep='last')

# Sigla unica per la Salute (le estrazioni PEO usano SALUTE, quelle PEV SAL)
PEO['Procedure']['ministry_code'] = PEO['Procedure'].ministry_code.replace('SALUTE', 'SAL')
fonti['ministry_code'] = fonti.ministry_code.replace('SALUTE', 'SAL')

# Controlli di integrita'
for T, rec in [(PEO, 'peo_record_id'), (PEV, 'pev_record_id')]:
    ids = set(T['Procedure'][rec])
    assert T['Procedure'][rec].is_unique, 'record duplicati'
    for s, d in T.items():
        if s == 'Procedure':
            continue
        assert d[rec].isin(ids).all(), f'{s}: record orfani'
        assert d[KEY[s]].is_unique, f'{s}: chiavi duplicate'
used = set(pd.concat([T[s]['source_id'] for T in (PEO, PEV) for s in T if s != 'Procedure']).dropna())
used |= set(pd.concat([PEO['Procedure'][c] for c in ['agreement_source_id', 'implementing_source_id']] +
                      [PEV['Procedure'][c] for c in ['agreement_source_id', 'implementing_source_id']]).dropna())
missing = sorted(used - set(fonti.source_id))
if missing:
    print('ATTENZIONE fonti non registrate:', missing)

names = {'Procedure': 'procedure', 'Performance': 'performance', 'Titoli': 'titoli', 'Esperienza': 'esperienza',
         'AltriCriteri': 'altri_criteri', 'Accesso': 'accesso', 'Prove': 'prove'}
for pref, T, rec in [('peo', PEO, 'peo_record_id'), ('pev', PEV, 'pev_record_id')]:
    for s, d in T.items():
        d = d.sort_values([rec] + ([KEY[s]] if s in KEY else [])).reset_index(drop=True)
        d.to_csv(os.path.join(OUT, f'{pref}_{names[s]}.csv'), index=False)
cols = ['source_id', 'ministry_code', 'procedure_id', 'reference_year', 'area', 'act_type', 'act_role', 'act_date',
        'citation_short', 'relevant_pages', 'verification_status', 'notes']
fonti[cols].sort_values(['ministry_code', 'procedure_id', 'source_id']).to_csv(os.path.join(OUT, 'fonti_atti.csv'), index=False)
print('PEO:', len(PEO['Procedure']), 'record,', PEO['Procedure'].procedure_id.nunique(), 'procedure,',
      PEO['Procedure'].ministry_code.nunique(), 'amministrazioni')
print('PEV:', len(PEV['Procedure']), 'record,', PEV['Procedure'].procedure_id.nunique(), 'procedure,',
      PEV['Procedure'].ministry_code.nunique(), 'amministrazioni')
print('Fonti:', len(fonti))

# Copertura: una riga per procedura
ab = {'Operatori': 'OPR', 'Assistenti': 'ASS', 'Funzionari': 'FUN', 'Elevate professionalità': 'EP'}
cp = PEO['Procedure'].assign(tipo='PEO', aree=PEO['Procedure'].area.map(ab)).groupby(['ministry_code', 'procedure_id', 'reference_year', 'tipo']).agg(
    aree=('aree', lambda x: ';'.join(sorted(set(x), key=['OPR', 'ASS', 'FUN', 'EP'].index))),
    record=('peo_record_id', 'size'), posti=('beneficiaries_planned', 'sum'),
    stato=('extraction_status', lambda x: ';'.join(sorted(set(x))))).reset_index()
pv = PEV['Procedure'].assign(tipo='PEV', aree=PEV['Procedure'].source_area.map(ab) + '>' + PEV['Procedure'].destination_area.map(ab))
cv = pv.groupby(['ministry_code', 'procedure_id', 'reference_year', 'tipo']).agg(
    aree=('aree', lambda x: ';'.join(sorted(set(x)))), record=('pev_record_id', 'size'), posti=('vacancies', 'sum'),
    stato=('extraction_status', lambda x: ';'.join(sorted(set(x))))).reset_index()
cop = pd.concat([cp, cv]).sort_values(['ministry_code', 'tipo', 'reference_year', 'procedure_id'])
cop['posti'] = cop.posti.replace(0, np.nan)
cop.to_csv(os.path.join(OUT, 'copertura.csv'), index=False)
