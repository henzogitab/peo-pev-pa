# Anzianità, performance e titoli nelle PEO dei Ministeri italiani

[![DOI](https://zenodo.org/badge/github/1499523294.svg)](https://doi.org/10.5281/zenodo.25304387)

Dataset e codice per misurare il **peso reale dell'anzianità di servizio** nelle progressioni economiche orizzontali (PEO, differenziali stipendiali) dell'**Area Funzionari** di **15 Ministeri** italiani. Per ogni Ministero è considerata l'ultima annualità disponibile (2023-2026).

> **English summary.** A comparative dataset on the scoring rules of within-grade pay progressions (PEO) for the *Funzionari* grade in 15 Italian ministries. The data show how two mechanisms reduce the other criteria to the seniority component. Performance appraisals cluster at the top: 88-100% of staff fall in the band that earns full or near-full points in 9 of the 10 ministries where published ratings can be matched to the call's bands. Much of the education score is absorbed by the entry-level degree. As a result, the effective weight of seniority (*Tenure Power Index*) rises from 26-40% on paper to 74-95%. A real ranking (Ministry of Health, 510 candidates) confirms it: seniority explains almost all of the variance of the total score. Data in `data/` (CSV, UTF-8), R code in `R/`, codebook in `docs/codebook.md`, analytical choices and their sources in `docs/scelte_di_analisi.md`. Data: CC BY 4.0; code: MIT.

## Stato del repository

- **v1.0 (questa versione):** progressioni economiche orizzontali (PEO) dell'Area Funzionari, 15 Ministeri.
- **In preparazione (v2.0):** PEO delle Aree Operatori e Assistenti e progressioni verticali tra le aree (PEV), dopo la verifica sui testi degli atti.

## Domande di ricerca

1. **Quanto pesa davvero l'anzianità?** Il CCNL fissa un tetto del 40% all'esperienza professionale. Il peso reale si stima con il *Tenure Power Index* (TPI): si correggono i pesi dei bandi per (a) la compressione empirica delle valutazioni della performance e (b) la quota dei titoli assorbita dalla laurea triennale, titolo d'accesso all'area.
2. **Quali titoli oltre la triennale vengono premiati, e con quale intensità?** Lo mostra una rete bipartita pesata Ministeri-titoli.

## Contenuto

```
data/
  peo_procedure.csv        15 righe: pesi dei bandi, punti di diploma, triennale e magistrale, punti contendibili
  peo_titoli_griglia.csv   griglia completa dei titoli di ogni bando, diploma compreso
  salute_graduatoria_funz_2025.csv  punteggi reali dei 510 candidati della PEO Funzionari Salute 2025
  peo_titoli_archi.csv     archi Ministero -> categoria di titolo, con premio normalizzato su base 100
  categorie_titoli.csv     categorie canoniche di titolo
  perf_distribuzioni.csv   distribuzioni aggregate delle valutazioni individuali
  perf_sintesi.csv         quota di personale nella fascia alta, per coorte
  perf_incrocio_bandi.csv  fasce osservate tradotte nei punti che il bando assegna
R/analisi.R                TPI e rete (tidyverse, igraph, ggraph): produce le figure
scripts/00_build_dataset.py  ricostruzione dei CSV (richiede il foglio di lavoro non pubblicato)
scripts/01_griglia_titoli.py griglia completa dei titoli dalle estrazioni dei bandi
figure/                    figure prodotte da R/analisi.R
sources/fonti_bandi.csv    bandi, accordi e avvisi da cui sono presi i punteggi
sources/fonti_performance.csv  documenti sulle valutazioni della performance
sources/fonti_normative.csv  contratti, leggi e direttive richiamati
docs/codebook.md           descrizione delle variabili e delle regole di costruzione
docs/verifica_fonti.md     controlli svolti sulle fonti
docs/scelte_di_analisi.md  regole dell'analisi (sterilizzazioni) con citazione degli atti
```

## Come riprodurre le analisi

```r
# dalla cartella principale del repository
install.packages(c("tidyverse", "igraph", "ggraph", "ggrepel"))
source("R/analisi.R")
```

I CSV sono in UTF-8 e hanno l'intestazione alla prima riga.

## Regole principali

- **Perimetro:** solo PEO dell'Area Funzionari. Le sottostrutture con griglia identica sono unificate: Agricoltura/ICQRF e Difesa/Agenzia Industrie Difesa.
- **Base ordinaria:** somma di performance, esperienza, titoli e altri criteri ordinari. È esclusa la maggiorazione per mancata progressione da oltre sei anni.
- **Titoli contendibili:** la laurea triennale è il titolo d'accesso e vale come zero. Sono contendibili tutti i punti dei titoli superiori o ulteriori. La formazione MAECI è considerata sterilizzata: la sua soglia massima (30 ore) sta sotto l'obbligo di 40 ore annue fissato dalla direttiva del Ministro per la PA del 14 gennaio 2025.
- **TPI:** `esperienza / (esperienza + punti titolo contendibili + altri criteri ordinari)`. La performance esce dal denominatore perché la quasi totalità del personale ottiene il massimo dei punti o un valore molto vicino (vedi `perf_incrocio_bandi.csv`).

## Limiti

- Per Giustizia, Infrastrutture e trasporti e Cultura i valori derivano da dossier di lavoro e non da un nuovo riscontro sul testo dell'atto (il PDF del MIC è un'immagine senza testo).
- Distribuzioni della performance disponibili per 11 Ministeri su 15. Le misure non sono omogenee: punteggi, giudizi, fasce di merito, percettori di premi. Il MASAF ha solo il dato 2020; per il MIT la conversione dalla scala su 100 a quella su 25 è un'ipotesi; per il Lavoro le fasce non sono convertibili nella scala del bando.
- I dati sono annuali, mentre i bandi usano la media di tre anni: l'incrocio è quindi una stima prudente della compressione.
- Anche l'esperienza ha un massimo che non tutti raggiungono: il TPI misura il peso relativo dei criteri, non il punteggio dei singoli candidati.

Segnalazioni e correzioni: aprire una *issue*.

## Citazione

Vedi `CITATION.cff` (pulsante «Cite this repository» su GitHub). DOI Zenodo (tutte le versioni): [10.5281/zenodo.25304387](https://doi.org/10.5281/zenodo.25304387). Per citare una versione specifica, ad esempio in un articolo, usare il DOI della singola versione indicato nella pagina Zenodo.

## Licenze

Dati, fonti e figure: [CC BY 4.0](LICENSE-DATA.md). Codice: [MIT](LICENSE).
