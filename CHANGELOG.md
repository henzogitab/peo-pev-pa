# Changelog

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
