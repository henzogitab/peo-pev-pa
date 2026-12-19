# Codebook

> Questo codebook descrive i file dell'analisi Area Funzionari (`data/*.csv`). Il dataset completo PEO e PEV (`data/completo/`) è descritto in `docs/schema_dataset_completo.md`.

## peo_procedure.csv

| variabile | significato |
|---|---|
| ministry_code, ministry_label, ministry_name | codice, etichetta breve e denominazione del Ministero |
| reference_year | annualità della PEO |
| source_document, source_check | atto usato; tipo di verifica (`md locale` = verificato sul testo estratto nella cartella; `web` = PDF ufficiale; `dossier + web` = dossier e dataset di agosto, coerenti con l'articolo v12) |
| base_ordinaria | punteggio massimo ordinario, senza maggiorazione per anzianità (90, 100, 120 o 150) |
| perf_max, exp_max, titles_max | massimi di performance, esperienza e titoli/capacità culturali |
| other_ordinary_max, other_ordinary_label | altri criteri dentro la base (solo Salute: test finale da 10 punti) |
| other_ordinary_public_bank | `TRUE` se le domande del test sono estratte da banche dati pubblicate in anticipo. Salute: avviso del 7/8/2026, test online asincrono da qualsiasi postazione, finestra di 6 giorni, simulazione ripetibile, nessuna penalità |
| (nota) | **Giustizia 2023** è una PEO del regime previgente (attribuzione della fascia economica superiore, Area III, CCNL 2016-2018 e Accordo 22/3/2023): è l'ultima annualità bandita dal DOG ed è codificata come Area Funzionari |
| seniority_bonus_max | maggiorazione per mancata progressione da oltre 6 anni; **esclusa** dalla base |
| title_main_max | massimo del titolo di studio principale |
| diploma_pts | punti del diploma di scuola secondaria di secondo grado (titolo dei funzionari non laureati in servizio, ad esaurimento) |
| bachelor_pts, master_pts | punti della laurea triennale (titolo d'accesso) e della magistrale |
| additional_titles_cap | tetto dei titoli ulteriori (per MUR e MIC i titoli ulteriori sono compresi nel massimo complessivo) |
| sterilized_extra_pts | altri punti del blocco titoli sterilizzati oltre la triennale: MAECI 4, formazione (vedi sotto) |
| c_peo | punti titolo contendibili = `titles_max − bachelor_pts − sterilized_extra_pts` |

Identità di controllo: `perf_max + exp_max + titles_max + other_ordinary_max = base_ordinaria`.

## peo_titoli_griglia.csv (griglia completa dei titoli)

Tutte le voci titolo di ciascun bando, così come scritte: titolo principale (dalla licenza elementare alla laurea magistrale, dove previsti), titoli ulteriori e post lauream. È il dato grezzo; la scelta di trattare la triennale come titolo d'accesso (= 0) è dell'analisi, non del dataset.

| variabile | significato |
|---|---|
| ministry_code | Ministero |
| title_rule_id | identificativo della voce nell'estrazione di origine |
| gruppo | `principale` (vale solo il titolo più elevato), `ulteriore`, `post_lauream` |
| title_level | livello normalizzato (es. `upper_secondary`, `bachelor`, `master_degree`) |
| titolo | denominazione della voce |
| punti | punti della voce (per i titoli ulteriori: per ciascun titolo) |
| tetto_gruppo | massimo del gruppo di voci |
| conteggio | regola: titolo più elevato, somma con tetto, ecc. |
| riferimento, note | articolo o tabella del bando; annotazioni |

Fonte: estrazioni strutturate dei bandi (fogli `PEO_Titoli`), script `scripts/01_griglia_titoli.py`. Ambiente: Tabella B dell'Accordo definitivo PEO 2025. Interno: la laurea vale di più se richiesta per il profilo; il dataset usa il valore "richiesta" (31).

## salute_graduatoria_funz_2025.csv

Punteggi dei 510 candidati non esclusi della PEO Funzionari 2025 del Ministero della salute (268 differenziali), dall'avviso di pubblicazione della graduatoria finale provvisoria. Una riga per candidato, identificato dal codice anonimo CABN.

| variabile | significato |
|---|---|
| cabn | codice anonimo della domanda |
| performance | media delle ultime tre valutazioni (max 40) |
| esperienza | esperienza professionale (max 30) |
| titoli | capacità culturali e professionali (max 20; diploma 14, triennale 16, magistrale 18, post lauream fino a +2) |
| test | test di autoformazione (max 10) |
| totale | punteggio complessivo |
| codice_duplicato | `TRUE` per il codice 100369, che nell'elenco ufficiale compare due volte con punteggi diversi; l'analisi tiene la prima riga |

Estrazione controllata: per ogni riga la somma delle quattro componenti coincide con il totale.

## peo_titoli_archi.csv (rete bipartita)

Un arco esiste se il bando assegna punti a quella categoria. Restano esclusi i titoli inferiori alla laurea (compreso il corso IFTS del MASAF) e la triennale di accesso, il cui valore è fissato a 0.

| variabile | significato |
|---|---|
| category_code / label / type | categoria canonica; tipo `accademico`, `professionale` o `competenze` |
| points_raw | punti nel bando: per `laurea_magistrale` è il differenziale magistrale − triennale, per gli altri titoli il punteggio unitario |
| weight_norm100 | `points_raw / base_ordinaria × 100`: rende confrontabili le scale 90, 100, 120 e 150 |
| rule, note | regola usata e casi particolari (voci accorpate nel bando, varianti) |

Le voci uniche dei bandi sono state riportate su ogni categoria coperta. Per esempio, la voce «ulteriore laurea» di MASE e MIC genera due archi, uno verso l'ulteriore triennale e uno verso l'ulteriore magistrale. Per i Funzionari la triennale è il titolo d'accesso: sono contendibili tutti i punti dei titoli superiori o ulteriori (`c_peo`). «Titoli» indica l'intero criterio delle capacità culturali e professionali, formazione compresa. I percorsi formativi del MAECI valgono fino a 4 punti, per ore certificate dal capo ufficio. Sono però **sterilizzati**: la soglia massima (30 ore svolte nel 2025) è inferiore all'obbligo di 40 ore annue per dipendente fissato dalla direttiva del Ministro per la PA del 14 gennaio 2025. Restano quindi fuori da `c_peo`; nel file degli archi sono marcati `sterilizzato = TRUE` e lo script li esclude dalla rete.

## perf_sintesi.csv

Il campo `quota_fascia_alta` è la quota di valutati con punteggio pari ad almeno il 90% della scala. Fanno eccezione il MEF, per cui la fascia più alta pubblicata parte da 0,80, e il Lavoro, per cui si usa la «fascia ALTA». `coorte_riferimento = TRUE` indica la coorte usata nel grafico: l'ultimo anno disponibile, preferendo i Funzionari quando i dati sono distinti per area. La copertura è di 11 Ministeri su 15: mancano Giustizia, Istruzione e merito, Cultura e Difesa. Per il MUR i dati riguardano i soli destinatari di premi; per il MASAF il dato è del 2020. Ogni riga di `perf_distribuzioni.csv` conserva le fasce originali.

## Tenure Power Index

- Step 1, peso nominale: `exp_max / base_ordinaria`.
- Step 2, performance azzerata: `exp_max / (base_ordinaria − perf_max)`. È uno scenario limite, giustificato dal fatto che la fascia alta raccoglie dall'88% al 100% del personale.
- TPI: `exp_max / (exp_max + c_peo + altri criteri contendibili)`, dove gli altri criteri sono contendibili solo se `other_ordinary_public_bank` è `FALSE`. Con la banca dati pubblica il test della Salute è trattato come sterilizzato.

Limite da dichiarare: anche l'esperienza ha un massimo che non tutti raggiungono. Il TPI misura quindi il peso relativo dei criteri, non il punteggio dei singoli candidati.

## Incrocio performance × bandi (perf_incrocio_bandi.csv)

Ogni fascia delle distribuzioni pubblicate è tradotta nell'intervallo di punti che il bando assegnerebbe con quel voto. L'intervallo nasce quando la fascia pubblicata è più larga degli scaglioni del bando. Si ipotizza lo stesso voto nei tre anni: la media triennale comprime ulteriormente la distribuzione. Casi particolari:

- **Interno**: dato 2022, corrispondenza esatta giudizio → punti.
- **MIT**: il bando (rep. 84/2025) esprime la media in venticinquesimi, arrotondata all'intero; i dati pubblicati sono su 100, quindi la conversione /4 resta un'ipotesi.
- **MAECI**: misura di produttività; 100 → 38 punti più eventuali maggiorazioni.
- **Lavoro**: fasce FRD non convertibili nella scala del bando.
- **MASAF**: dato 2020.
