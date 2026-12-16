"""Costruisce i CSV di data/ a partire dai valori estratti dai bandi (codificati sotto)
e dal foglio di lavoro delle distribuzioni di performance (non pubblicato nel repository).

Uso:  python scripts/00_build_dataset.py percorso/09_dataset_performance_ministeri.xlsx
I CSV in data/ sono la versione di riferimento: per rifare le analisi basta R/analisi.R.
"""
import pandas as pd, numpy as np, sys, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')+os.sep
SRC=sys.argv[1] if len(sys.argv)>1 else '09_dataset_performance_ministeri.xlsx'

# ---------- 1. Procedure PEO Area Funzionari (ultima annualità per ministero) ----------
cols=['ministry_code','ministry_label','ministry_name','reference_year','source_document','source_check',
      'base_ordinaria','perf_max','exp_max','titles_max','other_ordinary_max','other_ordinary_label',
      'seniority_bonus_max','title_main_max','bachelor_pts','master_pts','additional_titles_cap','dedup_note']
P=[
('MEF','Economia','Ministero dell\'economia e delle finanze',2025,'Bando Area Funzionari PEO 2025, prot. 38723 del 10/03/2026','md locale',100,40,30,30,0,'',2.4,23,20,23,7,''),
('GIU','Giustizia','Ministero della giustizia',2023,'Accordo e avviso PEO 2023 (DOG)','dossier + web',90,30,30,30,0,'',0,27,24,27,3,''),
('INT','Interno','Ministero dell\'interno',2025,'Bando progressioni economiche 2025 (PROGR_EC_25)','md locale',120,48,36,36,0,'',3.6,34,31,34,2,'Laurea richiesta per il profilo: triennale 31, magistrale 34'),
('LAV','Lavoro','Ministero del lavoro e delle politiche sociali',2024,'D.D. n. 304 del 17/06/2025 - PEO 2024 Funzionari','md locale',100,40,40,20,0,'',1.8,17,15,17,3,''),
('MIMIT','Imprese e made in Italy','Ministero delle imprese e del made in Italy',2026,'Circolare prot. 2008 del 02/07/2026 - PEO 2026','md locale',100,40,30,30,0,'',3.0,23,20,23,7,''),
('MIT','Infrastrutture e trasporti','Ministero delle infrastrutture e dei trasporti',2025,'Bando PEO 2025','dossier + web',100,40,40,20,0,'',3.0,20,18,20,0,'Nessun titolo ulteriore valutato'),
('MASE','Ambiente','Ministero dell\'ambiente e della sicurezza energetica',2025,'Accordo definitivo PEO 2025 (31/12/2025), Tabella B; bando prot. 55737 del 12/03/2026','md locale',100,40,26,34,0,'',1.8,30,25,30,4,''),
('SAL','Salute','Ministero della salute',2025,'Bando PEO 268 Funzionari','md locale',100,40,30,20,10,'Test finale di autoformazione (10 punti nella base 100)',0,18,16,18,2,''),
('MIM','Istruzione e merito','Ministero dell\'istruzione e del merito',2024,'CCNI progressioni economiche 31/12/2024, Tabella B','md locale',100,40,30,30,0,'',1.8,25,20,25,5,''),
('MUR','Università e ricerca','Ministero dell\'università e della ricerca',2024,'Avviso n. 327 del 26/03/2025 (accordo 30/12/2024)','web (pdf ufficiale)',100,40,37,23,0,'',1.8,19,17,19,6,'Titoli ulteriori entro il massimo complessivo di 23'),
('MIC','Cultura','Ministero della cultura',2025,'Accordo PEO 2025 del 27/11/2025','dossier + web',100,40,40,20,0,'',1.8,17,13,17,3,'Titoli ulteriori entro il massimo complessivo di 20'),
('MASAF','Agricoltura','Ministero dell\'agricoltura, della sovranità alimentare e delle foreste',2025,'Bando PEO 2025 (griglia unica Agricoltura/ICQRF)','web (pdf ufficiale)',100,40,30,30,0,'',3.0,23,20,23,7,'Deduplicato: Agricoltura e ICQRF hanno griglia identica'),
('DIF','Difesa','Ministero della difesa',2025,'Bando sviluppi economici 2025 (Amm. Difesa); identico ad AID 2025','web (pdf ufficiale) + md locale AID',150,60,45,45,0,'',0,44,42,44,1,'Deduplicato: Amministrazione Difesa e Agenzia Industrie Difesa hanno griglia identica'),
('MAECI','Esteri','Ministero degli affari esteri e della cooperazione internazionale',2025,'CCI PEO del 10/11/2025, Allegato A','md locale',100,40,30,30,0,'',0,23,17,23,7,'Capacita culturali e professionali 30 = titolo di studio 23 + ulteriori titoli max 3 + percorsi formativi 2025 max 4 (art. 16 c. 2 lett. d CCNL 2022-2024; ore certificate dal capo ufficio); maggiorazioni gia incluse in merito ed esperienza'),
('TUR','Turismo','Ministero del turismo',2025,'Bando PEO Area Funzionari 2025','md locale',100,40,30,30,0,'',3.0,23,20,23,7,''),
]
proc=pd.DataFrame(P,columns=cols)
assert (proc.perf_max+proc.exp_max+proc.titles_max+proc.other_ordinary_max==proc.base_ordinaria).all()
# punti del blocco titoli sterilizzati oltre la triennale: formazione MAECI (soglia max 30 ore < obbligo di 40 ore/anno, direttiva PA 14/01/2025)
proc['sterilized_extra_pts']=proc.ministry_code.map({'MAECI':4}).fillna(0)
proc['c_peo']=proc.titles_max-proc.bachelor_pts-proc.sterilized_extra_pts
proc.to_csv(OUT+'peo_procedure.csv',index=False)

# ---------- 2. Archi Ministero -> categoria di titolo contendibile ----------
CAT={
 'laurea_magistrale':('Laurea magistrale / VO (differenziale sulla triennale)','accademico'),
 'ulteriore_triennale':('Ulteriore laurea triennale','accademico'),
 'ulteriore_magistrale':('Ulteriore laurea magistrale / VO','accademico'),
 'master_I':('Master di I livello','accademico'),
 'master_II':('Master di II livello','accademico'),
 'specializzazione':('Diploma di specializzazione','accademico'),
 'dottorato':('Dottorato di ricerca','accademico'),
 'corso_perfezionamento':('Corso di perfezionamento (voce autonoma)','accademico'),
 'abilitazione':('Abilitazione professionale (esame di Stato / post lauream)','professionale'),
 'abilitazione_non_univ':('Abilitazione non legata alla laurea','professionale'),
 'qualificazione_senza_esame':('Qualificazione professionale senza esame di Stato','professionale'),
 'formazione_ore':('Percorsi formativi (ore certificate dal capo ufficio)','formazione'),
 'certificazioni':('Certificazioni linguistiche o informatiche','competenze'),
}
E={
'MEF':  dict(ulteriore_triennale=2,ulteriore_magistrale=3,master_I=2,master_II=3,specializzazione=3,dottorato=4,abilitazione=3),
'GIU':  dict(ulteriore_triennale=0.5,ulteriore_magistrale=1,master_I=0.5,master_II=1,dottorato=1.5,abilitazione=1.5),
'INT':  dict(master_I=0.5,master_II=1,specializzazione=1,abilitazione=1,dottorato=1.5),
'LAV':  dict(ulteriore_triennale=1.4,ulteriore_magistrale=2,master_I=1,master_II=3,specializzazione=3,dottorato=3,abilitazione=3),
'MIMIT':dict(ulteriore_triennale=2,ulteriore_magistrale=4,master_I=2,master_II=3,specializzazione=3,dottorato=4,abilitazione=4,abilitazione_non_univ=1),
'MIT':  dict(),
'MASE': dict(ulteriore_triennale=1.5,ulteriore_magistrale=1.5,master_I=0.5,master_II=1.5,specializzazione=1.5,dottorato=3,abilitazione=2),
'SAL':  dict(master_I=1,master_II=1,specializzazione=1,dottorato=1,abilitazione=1),
'MIM':  dict(master_I=0.5,master_II=1,specializzazione=1.5,dottorato=2,abilitazione=2),
'MUR':  dict(ulteriore_triennale=2,ulteriore_magistrale=3,master_I=1,master_II=2,specializzazione=3,dottorato=4,abilitazione=2,qualificazione_senza_esame=1),
'MIC':  dict(ulteriore_triennale=2,ulteriore_magistrale=2,master_I=1,master_II=2,specializzazione=2,dottorato=3,abilitazione=2,abilitazione_non_univ=1),
'MASAF':dict(ulteriore_triennale=2,ulteriore_magistrale=3,corso_perfezionamento=1,master_I=1.5,master_II=2,specializzazione=2.5,dottorato=3,abilitazione=2,certificazioni=0.5),
'DIF':  dict(master_I=0.25,master_II=0.25,specializzazione=0.25,dottorato=0.25,abilitazione=0.25,abilitazione_non_univ=0.25),
'MAECI':dict(ulteriore_triennale=0.5,ulteriore_magistrale=1,master_I=0.5,master_II=1,specializzazione=2,dottorato=3,formazione_ore=4),
'TUR':  dict(ulteriore_triennale=2,ulteriore_magistrale=3,master_I=2,master_II=3,specializzazione=3,dottorato=4,abilitazione=4,qualificazione_senza_esame=2),
}
NOTE={('MUR','qualificazione_senza_esame'):'Iscrizione ad albi o elenchi professionali senza esame di Stato',
      ('TUR','qualificazione_senza_esame'):'Attestazione di associazione professionale ex art. 7 l. 4/2013, in corso di validita e attinente alla famiglia professionale',
      ('MAECI','formazione_ore'):'Soglie 15/22/30 ore svolte nel 2025 -> 2/3/4 punti; ore certificate dal capo ufficio alla chiusura del bando; ore 2024 solo per gli ex aequo. STERILIZZATO: soglia massima 30 ore inferiore all obbligo di 40 ore/anno (direttiva PA 14/01/2025)',
      ('MAECI','ulteriore_magistrale'):'1 per laurea magistrale/specialistica; 1,5 per VO o ciclo unico',
      ('MIMIT','abilitazione'):'Abilitazione con laurea',('MIMIT','abilitazione_non_univ'):'Abilitazione con diploma',
      ('MIC','ulteriore_triennale'):'Voce unica "ulteriore laurea" (2 punti)',('MIC','ulteriore_magistrale'):'Voce unica "ulteriore laurea" (2 punti)',
      ('MIC','master_II'):'Corso o master almeno biennale',('MIC','dottorato'):'Dottorato o specializzazione triennale',
      ('MASE','ulteriore_triennale'):'Voce unica "ulteriore diploma di laurea" (1,5)',('MASE','ulteriore_magistrale'):'Voce unica "ulteriore diploma di laurea" (1,5)',
      ('MASE','master_I'):'Include corso di perfezionamento almeno annuale',('MEF','master_I'):'Include corso di perfezionamento',
      ('INT','abilitazione'):'Stessa voce di master II e specializzazione',('GIU','abilitazione'):'Abilitazione o albo di professione vigilata (stessa voce del dottorato)',
      ('LAV','abilitazione'):'Stessa voce di dottorato, specializzazione, master II',('DIF','master_I'):'Include corso di perfezionamento annuale; gruppo max 0,5',
      ('MASAF','certificazioni'):'Certificazioni riconosciute dal MIM; IFTS (post-diploma) escluso perche inferiore alla laurea'}
rows=[]
for _,p in proc.iterrows():
    rows.append(dict(ministry_code=p.ministry_code,category_code='laurea_magistrale',points_raw=p.master_pts-p.bachelor_pts,rule='differenziale magistrale - triennale',note=''))
    for k,v in E[p.ministry_code].items():
        rows.append(dict(ministry_code=p.ministry_code,category_code=k,points_raw=v,rule='punteggio unitario del bando',note=NOTE.get((p.ministry_code,k),'')))
edges=pd.DataFrame(rows)
edges['category_label']=edges.category_code.map(lambda c:CAT[c][0]); edges['category_type']=edges.category_code.map(lambda c:CAT[c][1])
edges=edges.merge(proc[['ministry_code','base_ordinaria','additional_titles_cap']],on='ministry_code')
edges['weight_norm100']=(edges.points_raw/edges.base_ordinaria*100).round(3)
edges['sterilizzato']=edges.category_code.eq('formazione_ore')
edges=edges[['ministry_code','category_code','category_label','category_type','points_raw','base_ordinaria','weight_norm100','additional_titles_cap','rule','note','sterilizzato']]
edges.to_csv(OUT+'peo_titoli_archi.csv',index=False)
pd.DataFrame([(k,v[0],v[1]) for k,v in CAT.items()],columns=['category_code','category_label','category_type']).to_csv(OUT+'categorie_titoli.csv',index=False)

# ---------- 3. Performance: distribuzioni aggregate ----------
C=pd.read_excel(SRC,'PERF_Cohorts',skiprows=2); D=pd.read_excel(SRC,'PERF_Distributions',skiprows=2)
C['ministry_code']=C.ministry_code.replace({'SAL':'SAL'})
keep=['perf_record_id','ministry_code','reference_year','metric_family','area','scale_label','scale_min','scale_max','evaluated_count','comparability_group']
d=D[['perf_record_id','band_order','metric_type','band_label_raw','threshold_lower','threshold_upper','category_code','count']].merge(C[keep],on='perf_record_id')
d=d[d.ministry_code.notna()]
d.to_csv(OUT+'perf_distribuzioni.csv',index=False)
# indicatore armonizzato: quota di valutati nella fascia alta (>= 90% della scala)
out=[]
for rid,g in d.groupby('perf_record_id'):
    ev=g[~g.metric_type.isin(['non_evaluated','non_evaluated_or_negative'])]
    tot=ev['count'].sum()
    c=g.iloc[0]
    if c.metric_family=='qualitative_merit_band':
        hi=ev[ev.category_code=='high']; thr='fascia ALTA'
    else:
        cut=0.9*c.scale_max
        hi=ev[ev.threshold_lower>=cut-1e-9]; thr=f'>= {cut:g}'
        if hi.empty:
            m=ev.threshold_lower.max(); hi=ev[ev.threshold_lower==m]; thr=f'>= {m:g} (fascia piu alta disponibile)'
    out.append(dict(perf_record_id=rid,ministry_code=c.ministry_code,reference_year=c.reference_year,area=c.area,metric_family=c.metric_family,
                    scale=c.scale_label,n_valutati=int(tot),n_fascia_alta=int(hi['count'].sum()),soglia_fascia_alta=thr,
                    quota_fascia_alta=round(hi['count'].sum()/tot,4) if tot else np.nan))
S=pd.DataFrame(out)
# coorte di riferimento per ministero: ultimo anno, Funzionari se disponibile, altrimenti tutto il personale non dirigente
S['pri']=S.area.map({'Funzionari':0}).fillna(1)
S=S[~S.metric_family.isin(['behavior_band'])]
ref=S.sort_values(['ministry_code','reference_year','pri'],ascending=[True,False,True]).groupby('ministry_code').head(1)
S['coorte_riferimento']=S.perf_record_id.isin(ref.perf_record_id)
S.drop(columns='pri').to_csv(OUT+'perf_sintesi.csv',index=False)
print(proc[['ministry_code','base_ordinaria','c_peo']].to_string()); print(edges.groupby('ministry_code').size())
print(S[S.coorte_riferimento].drop(columns='pri').to_string())

# ---------- 4. Incrocio distribuzioni reali x scaglioni dei bandi ----------
# Ogni fascia osservata e' tradotta nell'intervallo di punti [pmin, pmax] che il bando
# assegnerebbe a un dipendente con quel voto (stesso voto in tutti e tre gli anni della media).
I=[
# ministero, anno dati, misura, fascia osservata, n, pmin, pmax, perf_max, nota
('MEF',2024,'Indice finale normalizzato (Funzionari)','>= 0,80',5452,39,40,40,'Bando: >=90 -> 40; 80-90 -> 39. La fonte non separa 0,80-0,90 da 0,90-1'),
('MEF',2024,'Indice finale normalizzato (Funzionari)','0,60-0,80',57,34,38,40,''),
('INT',2022,'Giudizio annuale (tutto il personale)','Eccellente',14392,48,48,48,'Corrispondenza esatta: Eccellente -> 48 (dato 2022, primo anno della media 2022-2024)'),
('INT',2022,'Giudizio annuale (tutto il personale)','Ottima',702,46.5,46.5,48,''),
('INT',2022,'Giudizio annuale (tutto il personale)','Adeguata',189,45,45,48,''),
('INT',2022,'Giudizio annuale (tutto il personale)','Non adeguata',14,0,0,48,'Giudizio non previsto tra quelli che danno punti'),
('MIMIT',2024,'Punteggio su 100 (personale non dirigente)','90-100',1723,36,40,40,'Bando 2026: conversione lineare media/25 x 40'),
('MIMIT',2024,'Punteggio su 100 (personale non dirigente)','60-89',6,24,35.6,40,''),
('MIMIT',2024,'Punteggio su 100 (personale non dirigente)','< 60',1,0,24,40,''),
('MIT',2024,'Punteggio su 100 (percettori premio)','92-100',5673,40,40,40,'Bando: media 23-25 su 25 -> 40; raccordo 100/25 ipotizzato (divisione per 4), da documentare'),
('MIT',2024,'Punteggio su 100 (percettori premio)','80-91',118,30,30,40,''),
('MASE',2024,'Punteggio finale (personale non dirigente)','90-100',599,38,40,40,'Bando: 94,01-100 -> 40; 90-94 -> 38'),
('MASE',2024,'Punteggio finale (personale non dirigente)','60-89',74,20,35,40,''),
('MASE',2024,'Punteggio finale (personale non dirigente)','< 60',5,0,15,40,''),
('SAL',2024,'Punteggio finale (personale non dirigente)','90-100',1616,34,40,40,'Bando: >=95 -> 40; 93-95 -> 38; 91-93 -> 36; 89-91 -> 34'),
('SAL',2024,'Punteggio finale (personale non dirigente)','60-89',14,2,34,40,''),
('MUR',2023,'Punteggio individuale (percettori premio)','91-100',219,32,40,40,'Bando: 97-100 -> 40; 94-97 -> 36; 90-94 -> 32'),
('MUR',2023,'Punteggio individuale (percettori premio)','81-90',5,28,32,40,''),
('MUR',2023,'Punteggio individuale (percettori premio)','71-80',1,20,28,40,''),
('MASAF',2020,'Punteggio finale (personale non dirigente)','100',256,40,40,40,'Dato 2020: ultimo disponibile. Bando 2025: >=99 -> 40; 97-99 -> 39; 95-97 -> 38'),
('MASAF',2020,'Punteggio finale (personale non dirigente)','95-99,99',891,38,40,40,''),
('MASAF',2020,'Punteggio finale (personale non dirigente)','85-94,99',73,33,37,40,''),
('MASAF',2020,'Punteggio finale (personale non dirigente)','< 85',27,0,33,40,''),
('MAECI',2024,'Punteggio produttivita (percettori)','100',853,38,38,38,'Bando: 100 -> 38 (massimo da voto; +1 per ogni maggiorazione individuale, max 40). Misura di produttivita, non scheda dei comportamenti'),
('MAECI',2024,'Punteggio produttivita (percettori)','97-99,99',630,30,37,38,''),
('MAECI',2024,'Punteggio produttivita (percettori)','94-96,99',111,24,30,38,''),
('MAECI',2024,'Punteggio produttivita (percettori)','91-93,99',31,24,24,38,''),
('MAECI',2024,'Punteggio produttivita (percettori)','< 91',38,0,24,38,''),
('TUR',2024,'Punteggio complessivo (personale non dirigente)','96-100',48,40,40,40,'Bando: >=90 -> 40'),
('LAV',2024,'Fascia di merito FRD (Funzionari)','ALTA',483,None,None,40,'Fasce FRD non convertibili nella scala 1-8 del bando'),
('LAV',2024,'Fascia di merito FRD (Funzionari)','MEDIA',20,None,None,40,''),
('LAV',2024,'Fascia di merito FRD (Funzionari)','BASSA',2,None,None,40,''),
]
inc=pd.DataFrame(I,columns=['ministry_code','anno_dati','misura','fascia_osservata','n','punti_bando_min','punti_bando_max','perf_max_voto','nota'])
inc['ordine_fascia']=inc.groupby('ministry_code').cumcount()+1
inc.to_csv(OUT+'perf_incrocio_bandi.csv',index=False)
print(inc.groupby('ministry_code').apply(lambda g: pd.Series({'top_share':round(g.n.iloc[0]/g.n.sum()*100,1),'pmin_top':g.punti_bando_min.iloc[0],'max':g.perf_max_voto.iloc[0],
   'media_min_pct':round((g.n*g.punti_bando_min).sum()/g.n.sum()/g.perf_max_voto.iloc[0]*100,1) if g.punti_bando_min.notna().all() else None})))
