# Changelog

## [Non rilasciato]
- Il repository contiene il materiale di base (dati, codice R e Python, documentazione, fonti), non i prodotti finiti: i grafici (`figure/`) non sono più versionati e si rigenerano con `R/analisi.R`.
- Codice R: nomi delle variabili in italiano e piu' esplicativi (`fasce_valutazione`, `fascia_al_massimo`, `dipendenti`, `maeci_neutralizzata_pt`); grafico della performance con la sola quota di dipendenti al massimo dei punti.
- README, CITATION e metadati Zenodo: titolo senza riferimento all'analisi; l'analisi Funzionari e' descritta come parte del materiale.

## [2.0.0] - 2026-12-18
Dataset completo: tutte le PEO e le PEV dei 15 Ministeri, tutte le aree.
- Nuova cartella `data/completo/`: 106 record PEO (35 procedure, 2021-2026, aree Operatori, Assistenti, Funzionari) e 119 profili PEV (32 procedure, 2023-2026, compresi gli accessi alle Elevate professionalità), in tabelle collegate per performance, esperienza, titoli, prove, percorsi di accesso e altri criteri. Ogni regola cita l'atto, la pagina e l'articolo.
- Nuovo `data/completo/fonti_atti.csv`: 112 atti citati con gli estremi (senza URL) e lo stato di verifica; 82 letti sul testo integrale.
- Nuovo `scripts/02_dataset_completo.py`, `docs/schema_dataset_completo.md`, `sources/documenti_cartella.txt`.
- Procedure aggiunte dal testo integrale: Turismo PEO 2025 Assistenti; Difesa PEO 2026 (3 aree); Giustizia Archivi notarili PEO 2023; MEF PEV 2023 (Assistenti→Funzionari, Operatori→Assistenti); Giustizia DOG PEV 2026; Cultura PEV 2025 Operatori→Assistenti.
- Correzioni: Ambiente PEO 2025 trascritto dalle Tabelle A e B dell'Accordo definitivo; Lavoro PEO 2024 Funzionari, titoli ulteriori; sigla unica `SAL` per la Salute.
- Verifiche sul testo integrale dei bandi Cultura (PEO 2025, rep. 2431, e circolare 176/2026) e Trasporti (PEO 2025, rep. 84): valori confermati.
- Lacune segnalate, senza valori ricostruiti: MIMIT PEO 2021, MASE PEO 2024, MUR PEO 2022, Allegato 2 della PEV MIC a regime.
- L'analisi Area Funzionari (`data/` e `R/analisi.R`) non cambia.

## [1.1.0] - 2026-12-18
- Nuovo `data/peo_titoli_griglia.csv`: griglia completa dei titoli di ogni bando (titolo principale dalla licenza elementare alla magistrale, titoli ulteriori, post lauream).
- Nuova colonna `diploma_pts` in `peo_procedure.csv`: punti del diploma di secondo grado, per i funzionari non laureati ancora in servizio.
- Nuovo `scripts/01_griglia_titoli.py` (corregge i titoli ulteriori del Lavoro e aggiunge la formazione MAECI). Controllo: la triennale della griglia coincide con `bachelor_pts` in tutti i 15 Ministeri.
- Nuovo `docs/scelte_di_analisi.md`: le sterilizzazioni (performance, triennale, diploma, formazione MAECI, test Salute) con citazione degli atti.
- `other_ordinary_public_bank` in `peo_procedure.csv`: il test della Salute attinge a banche dati pubbliche (avvisi del 7/8/2026); nel TPI e' trattato come sterilizzato. TPI: 74-95%.
- Giustizia: dati verificati sul testo integrale dell'avviso DOG del 21/9/2023 (regime previgente, annotato nel codebook). Nuovo `sources/fonti_normative.csv`.
- Difesa: annualità aggiornata al 2026 (bando prot. 0078616 del 30/11/2026); punteggi invariati rispetto al 2025.
- Nuovo `data/salute_graduatoria_funz_2025.csv`: punteggi per componente dei 510 candidati della PEO Funzionari Salute 2025 (controllo empirico del TPI).
- Codice R: grafici della performance (quota al massimo e punti persi), prova della media triennale, peso del titolo di accesso con scenario diploma; nomi delle variabili in italiano.

## [1.0.0] - 2026-12-16
Prima versione pubblica.
- 15 Ministeri, PEO Area Funzionari, ultima annualità disponibile.
- Dati: criteri dei bandi, archi Ministero-titolo, distribuzioni della performance e incrocio con gli scaglioni dei bandi.
- Codice R: Tenure Power Index in due passaggi (nominale e reale) e rete bipartita.
