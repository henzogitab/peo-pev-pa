# Progressioni economiche e tra le aree nei Ministeri italiani

[![DOI](https://zenodo.org/badge/github/1499523294.svg)](https://doi.org/10.5281/zenodo.25304387)

Dataset dei **criteri di punteggio** delle progressioni del personale non dirigente di **15 Ministeri** italiani, come scritti negli accordi e nei bandi:

- **PEO**: progressioni economiche all'interno delle aree (differenziali stipendiali e fasce economiche), aree Operatori, Assistenti e Funzionari, annualità 2021-2026;
- **PEV**: progressioni tra le aree (Operatori → Assistenti, Assistenti → Funzionari, Funzionari → Elevate professionalità), 2023-2026.

Ogni regola (fasce di performance, anzianità, titoli, prove, altri criteri) è collegata all'atto, all'articolo e alla pagina da cui proviene.

> **English summary.** A dataset of the scoring rules of career progressions for non-managerial staff in 15 Italian ministries, as written in collective agreements and calls: within-grade pay progressions (PEO; Operators, Assistants and Officers grades, 2021-2026; 106 records, 35 procedures) and between-grade progressions (PEV; 119 profiles, 32 procedures, 2023-2026). Each rule (performance bands, seniority, qualifications, tests, other criteria) is linked to the act, article and page it comes from. Data in `data/completo/` (CSV, UTF-8), schema in `docs/schema_dataset_completo.md`. Data: CC BY 4.0; scripts: MIT.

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
data/completo/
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
docs/schema_dataset_completo.md  schema, vocabolari, lacune note
docs/verifica_fonti.md     controlli e correzioni sulle fonti
sources/fonti_normative.csv  contratti, leggi e direttive richiamati
sources/documenti_cartella.txt  elenco dei documenti del corpus (testo integrale)
scripts/                   script Python di costruzione dei CSV (richiedono le estrazioni di lavoro, non pubblicate)
```

I CSV sono in UTF-8 e hanno l'intestazione alla prima riga. Gli atti sono citati con gli estremi (numero, protocollo, data), senza URL.

## Regole di costruzione

- **Unità:** una riga per procedura e area (PEO) o per profilo/famiglia professionale (PEV). Le regole di dettaglio (fasce, titoli, anni di servizio, prove) sono in tabelle collegate dalla chiave del record.
- **Fedeltà all'atto:** i punteggi sono quelli dei bandi e degli accordi, comprese le maggiorazioni. Nessun valore è ricostruito per analogia: dove l'atto manca, i campi restano vuoti e `extraction_status` lo segnala.
- **Provenienza:** ogni regola indica l'atto (`source_id`), la pagina e l'articolo o la tabella.

Segnalazioni e correzioni: aprire una *issue*.

## Citazione

Vedi `CITATION.cff` (pulsante «Cite this repository» su GitHub). DOI Zenodo (tutte le versioni): [10.5281/zenodo.25304387](https://doi.org/10.5281/zenodo.25304387). Per citare una versione specifica usare il DOI della singola versione indicato nella pagina Zenodo.

## Licenze

Dati e fonti: [CC BY 4.0](LICENSE-DATA.md). Script: [MIT](LICENSE).
