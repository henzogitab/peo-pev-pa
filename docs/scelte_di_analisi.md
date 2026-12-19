# Scelte di analisi e loro fonti

Il dataset (`data/`) riporta i punteggi **come scritti nei bandi**. Le scelte qui sotto appartengono all'analisi (`R/analisi.R`): per ciascuna si indicano il dato su cui poggia, la regola applicata e l'atto che la giustifica, con citazione testuale.

Una voce è **sterilizzata** quando, di fatto, tutti i candidati ottengono lo stesso punteggio: resta nel bando, ma non distingue nessuno e quindi esce dal calcolo del Tenure Power Index (TPI).

| # | Voce | Ministeri | Regola nell'analisi | Natura della prova |
|---|---|---|---|---|
| 1 | Performance | 11 con dati | fuori dal TPI | empirica (distribuzioni pubblicate, graduatoria Salute) |
| 2 | Laurea triennale | tutti | vale 0 (titolo di accesso) | normativa (requisito di accesso all'Area) |
| 3 | Diploma (scenario) | tutti | vale 0 per i funzionari non laureati | normativa; dato della graduatoria Salute |
| 4 | Formazione | MAECI | fuori dai titoli contendibili | normativa (obbligo annuo superiore alla soglia) |
| 5 | Test di autoformazione | Salute | fuori dal TPI | documentale ed empirica (avvisi e graduatoria) |

---

## 1. Performance

**Dato.** `perf_distribuzioni.csv`, `perf_incrocio_bandi.csv`: distribuzioni annuali delle valutazioni pubblicate in Amministrazione trasparente, tradotte negli scaglioni dei bandi.

**Regola.** La performance esce dal denominatore del TPI.

**Prova.**
- In 9 Ministeri su 10 con dati convertibili, tra l'88% e il 100% del personale è nella fascia che vale il massimo.
- I bandi usano la media di tre anni. Il caso peggiore (`pavimento = 100 − 3 × quota sotto il massimo`) resta sopra il 92% in 6 Ministeri su 10. Con i dati reali MEF 2022–2024 è 97,1%.
- La graduatoria reale della Salute (`salute_graduatoria_funz_2025.csv`), che usa la media triennale, lo conferma: tutti i 510 candidati hanno almeno 35 punti su 40, l'89% ne ha 40.

**Giustizia: sterilizzata dalla griglia stessa.** Avviso DOG 21/9/2023, art. 5, c. 5: per ciascuno degli anni 2019, 2020 e 2021 il livello di performance da 81 a 100 vale 10 punti, da 41 a 80 vale 9,75, da 20 a 40 vale 9,50; «Per il dipendente non valutato sarà attribuita la valutazione del livello di performance da 20 a 40». Su 30 punti la distanza massima tra due candidati è 1,5 punti, anche senza alcun dato sulle valutazioni.

**Difesa: quasi sterilizzata dalla griglia.** Bando 2026 (prot. 0078616 del 30/11/2026), Allegato C1, sezione C: media delle ultime tre valutazioni da 71 a 100 = 60 punti, da 41 a 70 = 56 punti, fino a 40 = 0; chi non è valutato per motivi diversi da disciplina, scarso rendimento o assenze riceve d'ufficio 80. Tra le due fasce positive la distanza è 4 punti su 150.

**Cultura: quasi sterilizzata dalla griglia.** Bando PEO 2025 (rep. 2431 del 10/8/2026), Tabella C, voce A: media delle valutazioni oltre il 70% = 40 punti, tra 40% e 70% = 38, tra 20% e 40% = 36; solo la valutazione negativa vale 0. Tra le fasce positive la distanza massima è 4 punti su 100.

**Eccezione.** MAECI: solo il voto 100 vale il massimo (38 punti); 51% al massimo.

## 2. Laurea triennale = 0

**Dato.** `peo_procedure.csv` (`bachelor_pts`), `peo_titoli_griglia.csv`.

**Regola.** La laurea triennale è il titolo di accesso all'Area dei Funzionari, quindi la possiedono tutti. Sono contendibili solo i punti dei titoli superiori o ulteriori: `c_peo = titles_max − bachelor_pts − sterilized_extra_pts`.

## 3. Scenario diploma = 0 (funzionari non laureati)

**Dato.** `peo_procedure.csv` (`diploma_pts`).

**Regola.** Per i funzionari entrati senza laurea, ancora in servizio e in via di esaurimento, il titolo di accesso è il diploma: la quota contendibile sale (dall'11% al 50% dei punti titoli, contro il 7–35% con la triennale).

**Prova della rilevanza.** Nella graduatoria Salute 2025, 98 candidati su 510 (19%) hanno 14 punti titoli, cioè il solo diploma; 91 di loro sono tra i 268 vincitori.

## 4. Formazione MAECI

**Dato.** `peo_titoli_griglia.csv` (gruppo `formazione`), `peo_procedure.csv` (`sterilized_extra_pts = 4`), `peo_titoli_archi.csv` (`sterilizzato = TRUE`).

**Fonte.** CCI PEO MAECI del 10/11/2025, Allegato A: «Ore di formazione svolte alla data di chiusura del bando: almeno 30 ore → 4; almeno 22 ore → 3; almeno 15 ore → 2», ore «certificate dal capo ufficio».

**Regola.** Fuori dai titoli contendibili: la soglia massima (30 ore) è inferiore all'obbligo di 40 ore annue di formazione per ciascun dipendente fissato dalla direttiva del Ministro per la pubblica amministrazione del 14 gennaio 2025. Chi rispetta l'obbligo prende i 4 punti.

## 5. Test di autoformazione della Salute

**Dato.** `peo_procedure.csv` (`other_ordinary_max = 10`, `other_ordinary_public_bank = TRUE`); `salute_graduatoria_funz_2025.csv`.

**Fonti** (Ministero della salute, PEO Funzionari, 268 differenziali; copie in `fonti articolo progressioni/progressioni salute/`):
- **Avviso «Autoformazione».** Banche dati «di n. 300 quesiti a risposta multipla, dalle quali verranno estratte le domande oggetto del test finale», «pubblicata sul sito istituzionale del Ministero della salute e sulla Intranet». Inoltre: «La risposta corretta nella banca dati è sempre la A.»
- **Avviso «Istruzioni per lo svolgimento del test finale» (7/8/2026).** Test dal 21 al 26 settembre 2026, «in modalità asincrona», «da qualsiasi postazione informatica»; 30 domande in 45 minuti, «Non sono previste penalità».
- **Avviso «Simulazione test finale».** Simulazione disponibile dal 15 al 17 settembre, ripetibile «anche più volte da diverse postazioni».

**Regola.** Il test esce dal TPI: `altri_criteri_contendibili = 0` quando `other_ordinary_public_bank` è `TRUE`. Salute: TPI da 68% a 88%.

**Prova empirica.** Graduatoria provvisoria: l'88% dei candidati ha 10/10, la media è 9,92. Il test spiega lo 0,3% della variabilità del punteggio totale; l'esperienza circa il 100% (correlazione esperienza–totale 0,98).

---

## Risultato

Con queste regole il TPI va dal 74% (Ambiente) al 95% (Trasporti), contro un peso nominale dell'esperienza del 26–40%.
