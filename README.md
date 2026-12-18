# Progressioni economiche e tra le aree nei Ministeri italiani

[![DOI](https://zenodo.org/badge/github/1499523294.svg)](https://doi.org/10.5281/zenodo.25304387)

Dataset dei **criteri di punteggio** delle progressioni del personale non dirigente di **15 Ministeri** italiani, come scritti negli accordi e nei bandi:

- **PEO**: progressioni economiche all'interno delle aree (differenziali stipendiali e fasce economiche), aree Operatori, Assistenti e Funzionari, annualità 2021-2026;
- **PEV**: progressioni tra le aree (Operatori → Assistenti, Assistenti → Funzionari, Funzionari → Elevate professionalità), 2023-2026.

Il repository contiene anche un'analisi sull'**Area Funzionari**: il peso reale dell'anzianità di servizio nelle PEO (*Tenure Power Index*), con codice R.

> **English summary.** A dataset of the scoring rules of career progressions for non-managerial staff in 15 Italian ministries, as written in collective agreements and calls: within-grade pay progressions (PEO; Operators, Assistants and Officers grades, 2021-2026; 106 records, 35 procedures) and between-grade progressions (PEV; 119 profiles, 32 procedures, 2023-2026). Each rule (performance bands, seniority, qualifications, tests, other criteria) is linked to the act, article and page it comes from. The repository also includes an analysis of the *Funzionari* (Officers) grade. Performance appraisals cluster at the top, and much of the education score is absorbed by the entry-level degree. As a result, the effective weight of seniority (*Tenure Power Index*) rises from 26-40% on paper to 74-95%. A real ranking (Ministry of Health, 510 candidates) confirms it. Data in `data/` (CSV, UTF-8), schema in `docs/schema_dataset_completo.md`. Data: CC BY 4.0; code: MIT.

## Copertura

| Ministero | PEO (annualità) | PEV (anno, aree) |
|---|---|---|
| Economia e finanze | 2021, 2022, 2024, 2025 | 2023 A→F; 2023 O→A; 2025 F→EP |
| Giustizia (DOG e Archivi notarili) | 2023 | 2026 A→F |
| Interno | 2023, 2024, 2025 | 2024 A→F; 2024 O→A; 2026 A→F; 2026 O→A |
| Lavoro | 2023, 2024 | 2024 A→F |
| Imprese e made in Italy | 2021\*, 2022, 2025, 2026 | 2024 A→F; 2024 O→A |
| Infrastrutture e trasporti | 2024, 2025 | 2024 A→F; 2025 F→EP |
| Ambiente | 2024\*, 2025 | 2024 A→F; 2024 O→A; 2026 A→F |
| Salute | 2025 | 2024 A→F |
| Istruzione e merito | 2024 | 2024 A→F; 2024 O→A |
| Università e ricerca | 2022\*, 2024 | 2024 A→F; 2024 O→A |
| Cultura | 2023, 2024, 2025 | 2025 A→F; 2025 O→A |
| Agricoltura (con ICQRF) | 2024, 2025 | 2024 A→F |
| Difesa (con Agenzia Industrie Difesa) | 2023, 2025, 2026 | 2025 A→F |
| Esteri | 2025 | — |
| Turismo | 2025 | 2025 A→F |

O = Operatori, A = Assistenti, F = Funzionari, EP = Elevate professionalità. \* Procedura censita, criteri non disponibili (atto non acquisito): i punteggi restano vuoti. Dettaglio per procedura in `data/completo/copertura.csv`.

Agenzie fiscali ed enti fuori bilancio (ADM, Agenzia delle entrate, INL) saranno aggiunti in una revisione successiva.

## Contenuto

```
data/completo/             DATASET COMPLETO (v2.0): PEO e PEV, tutte le aree
  peo_procedure.csv          106 record PEO (procedura x area): massimi per criterio, posti, fonti
  peo_performance.csv        fasce e formule di conversione della performance
  peo_esperienza.csv         regole di anzianità e servizio
  peo_titoli.csv             titoli di studio e ulteriori, con punti e tetti
  peo_altri_criteri.csv      maggiorazioni, penalità, formazione, test
  pev_procedure.csv          119 profili PEV: massimi per criterio, posti, fonti
  pev_accesso.csv            percorsi di ammissione (titolo + anni di esperienza)
  pev_titoli.csv, pev_esperienza.csv, pev_performance.csv, pev_prove.csv, pev_altri_criteri.csv
  fonti_atti.csv             112 atti citati con gli estremi e lo stato di verifica
  copertura.csv              una riga per procedura
data/                      ANALISI AREA FUNZIONARI (v1.x)
  peo_procedure.csv          15 righe: pesi dei bandi, punti di diploma, triennale e magistrale, punti contendibili
  peo_titoli_griglia.csv     griglia completa dei titoli di ogni bando
  peo_titoli_archi.csv       archi Ministero -> categoria di titolo, con premio normalizzato su base 100
  categorie_titoli.csv       categorie canoniche di titolo
  perf_distribuzioni.csv     distribuzioni aggregate delle valutazioni individuali
  perf_sintesi.csv           quota di personale nella fascia alta, per coorte
  perf_incrocio_bandi.csv    fasce osservate tradotte nei punti che il bando assegna
  salute_graduatoria_funz_2025.csv  punteggi reali dei 510 candidati della PEO Funzionari Salute 2025
R/analisi.R                TPI e rete (tidyverse, igraph, ggraph): produce le figure
scripts/00_build_dataset.py   ricostruzione dei CSV dell'analisi (richiede il foglio di lavoro non pubblicato)
scripts/01_griglia_titoli.py  griglia completa dei titoli (Funzionari)
scripts/02_dataset_completo.py  dataset completo dalle estrazioni degli atti (non pubblicate)
figure/                    figure prodotte da R/analisi.R
sources/fonti_bandi.csv    atti usati per l'analisi Funzionari
sources/fonti_performance.csv  documenti sulle valutazioni della performance
sources/fonti_normative.csv  contratti, leggi e direttive richiamati
sources/documenti_cartella.txt  elenco dei documenti del corpus (testo integrale)
docs/schema_dataset_completo.md  schema del dataset completo, vocabolari, lacune
docs/codebook.md           variabili dell'analisi Funzionari
docs/verifica_fonti.md     controlli e correzioni sulle fonti
docs/scelte_di_analisi.md  regole dell'analisi (sterilizzazioni) con citazione degli atti
```

I CSV sono in UTF-8 e hanno l'intestazione alla prima riga. Gli atti sono citati con gli estremi (numero, protocollo, data), senza URL.

## Regole di costruzione del dataset completo

- **Unità:** una riga per procedura e area (PEO) o per profilo/famiglia professionale (PEV). Le regole di dettaglio (fasce, titoli, anni di servizio, prove) sono in tabelle collegate dalla chiave del record.
- **Fedeltà all'atto:** i punteggi sono quelli dei bandi e degli accordi, comprese le maggiorazioni. Nessun valore è ricostruito per analogia: dove l'atto manca, i campi restano vuoti e `extraction_status` lo segnala.
- **Provenienza:** ogni regola indica l'atto (`source_id`), la pagina e l'articolo o la tabella.

## Analisi Area Funzionari

### Domande di ricerca

1. **Quanto pesa davvero l'anzianità?** Il CCNL fissa un tetto del 40% all'esperienza professionale. Il peso reale si stima con il *Tenure Power Index* (TPI): si correggono i pesi dei bandi per (a) la compressione empirica delle valutazioni della performance e (b) la quota dei titoli assorbita dalla laurea triennale, titolo d'accesso all'area.
2. **Quali titoli oltre la triennale vengono premiati, e con quale intensità?** Lo mostra una rete bipartita pesata Ministeri-titoli.

### Come riprodurre

```r
# dalla cartella principale del repository
install.packages(c("tidyverse", "igraph", "ggraph", "ggrepel", "patchwork"))
source("R/analisi.R")
```

### Regole principali

- **Perimetro:** PEO dell'Area Funzionari, ultima annualità per Ministero. Le sottostrutture con griglia identica sono unificate: Agricoltura/ICQRF e Difesa/Agenzia Industrie Difesa.
- **Base ordinaria:** somma di performance, esperienza, titoli e altri criteri ordinari. È esclusa la maggiorazione per mancata progressione da oltre sei anni.
- **Titoli contendibili:** la laurea triennale è il titolo d'accesso e vale come zero. Sono contendibili tutti i punti dei titoli superiori o ulteriori. Questa è una scelta di analisi: il dataset riporta i punti come da bando. La formazione MAECI è considerata sterilizzata: la sua soglia massima (30 ore) sta sotto l'obbligo di 40 ore annue fissato dalla direttiva del Ministro per la PA del 14 gennaio 2025.
- **TPI:** `esperienza / (esperienza + punti titolo contendibili + altri criteri ordinari)`. La performance esce dal denominatore perché la quasi totalità del personale ottiene il massimo dei punti o un valore molto vicino (vedi `perf_incrocio_bandi.csv`). Dettagli e citazioni in `docs/scelte_di_analisi.md`.

### Limiti

- Distribuzioni della performance disponibili per 11 Ministeri su 15. Le misure non sono omogenee: punteggi, giudizi, fasce di merito, percettori di premi. Il MASAF ha solo il dato 2020; per il MIT la conversione dalla scala su 100 a quella su 25 è un'ipotesi; per il Lavoro le fasce non sono convertibili nella scala del bando.
- I dati sulle valutazioni sono annuali, mentre i bandi usano la media di tre anni: l'incrocio è quindi una stima prudente della compressione.
- Anche l'esperienza ha un massimo che non tutti raggiungono: il TPI misura il peso relativo dei criteri, non il punteggio dei singoli candidati.

Segnalazioni e correzioni: aprire una *issue*.

## Citazione

Vedi `CITATION.cff` (pulsante «Cite this repository» su GitHub). DOI Zenodo (tutte le versioni): [10.5281/zenodo.25304387](https://doi.org/10.5281/zenodo.25304387). Per citare una versione specifica, ad esempio in un articolo, usare il DOI della singola versione indicato nella pagina Zenodo.

## Licenze

Dati, fonti e figure: [CC BY 4.0](LICENSE-DATA.md). Codice: [MIT](LICENSE).
