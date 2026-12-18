# Verifica dossier ↔ md delle fonti (16 dicembre 2026)

## 1. Copertura dei file

Ogni `.md` delle sottocartelle è stato confrontato con i dossier, cercando il nome del file o gli estremi dell'atto.

| Cartella | Esito | Intervento |
|---|---|---|
| Interni, Lavoro, Salute, MUR, Cultura, Difesa, Agricoltura, MAECI | tutte le fonti già censite nei dossier | nessuno |
| MIMIT, Trasporti | fonti censite con gli estremi dell'atto (circ. prot. 2008/2026, prot. 56518; D.D. 124/2024, D.D. 108/2025), non con il nome del file | nessuno |
| MEF | mancavano i due bandi PEV del 4 agosto 2023 (prot. 95161 e 95163) | addendum nel dossier MEF |
| Ambiente | mancavano l'accordo definitivo PEO 2025 (Tabelle A/B), il bando PEO 2025 (prot. 55737/2026) e il bando PEV 2026 (D.D. 798) | addendum nel dossier MASE: supera l'affermazione «tabelle analitiche non acquisite» |
| MIM | il D.D. 1643/2024 e gli Allegati A/B erano citati solo come link | addendum nel dossier MIM |
| Turismo | **nessun dossier** | creato `dossier_turismo_progressioni_2025.md` |
| performance/ | tutti i 16 file sono censiti nella matrice performance e nel dataset 09 | nessuno |

Giustizia non ha una cartella di fonti locali: il dossier si basa su fonti web, come i dati PEO di MUR 2024, MIC, MASAF e Difesa.

## 2. Controllo dei valori (PEO Funzionari, ultima annualità)

Valori controllati sul testo estratto: MEF, INT, LAV, MIMIT, MASE, SAL, MIM, AID, MAECI, TUR. Valori controllati sul PDF ufficiale online: MUR, MASAF, DIF. Valori ripresi in origine dal dossier: GIU, MIT, MIC; ora tutti verificati sul testo integrale dei bandi (sezione 5). Tutti i `c_peo` coincidono con la Tabella 1 dell'articolo v12.

## 3. Errori trovati nei vecchi dataset xlsx (agosto)

- **`05_dataset_criteri_PEO_Giustizia_Interno_Lavoro.xlsx`, LAV-PEO-2024-FUN**: i titoli ulteriori riportano i valori degli *Assistenti* (1 / 1 / 0,70 / 0,30). I valori corretti del D.D. 304/2025 sono 3 (dottorato, specializzazione, master II, abilitazione), 2 (magistrale), 1,40 (triennale) e 1 (master I). Il dossier Lavoro era già corretto.
- **`06_..._MIMIT_MIT_MASE.xlsx`, MASE-PEO-2025**: i titoli sono ancora codificati come «tabella analitica non acquisita». Il dato è ora disponibile: triennale 25, magistrale 30, titoli ulteriori fino a 4.

Il nuovo dataset (`data/`) usa i valori corretti. I vecchi xlsx non sono stati modificati.

## 4. Griglia completa dei titoli (18 dicembre 2026)

`data/peo_titoli_griglia.csv` è generato da `scripts/01_griglia_titoli.py` a partire dalle estrazioni 03 e 05–08. Due interventi:

- **Lavoro:** l'errore del par. 3 si propagava anche ai titoli ulteriori della griglia. Lo script sostituisce quei valori con quelli del D.D. 304/2025, art. 4, par. C.2: 3 (dottorato, specializzazione, master II, abilitazione), 2 (ulteriore magistrale), 1,40 (ulteriore triennale), 1 (master I).
- **MAECI:** la formazione (15/22/30 ore → 2/3/4 punti) stava nel foglio `PEO_AltriCriteri`; ora è nella griglia come gruppo `formazione`.
- **Ambiente:** l'estrazione era «ambigua»; la griglia è trascritta dalla Tabella B dell'Accordo definitivo PEO 2025.

Controllo: in tutti i 15 Ministeri la triennale della griglia coincide con `bachelor_pts`; i titoli ulteriori coincidono con `peo_titoli_archi.csv`, salvo le voci uniche dei bandi che negli archi sono riportate su più categorie.

## 5. Verifiche sul testo integrale (18 dicembre 2026)

- **Giustizia:** avviso DOG del 21/9/2023: tutti i valori confermati.
- **Difesa:** bando 2026 prot. 0078616 del 30/11/2026, griglia identica al 2025; annualità aggiornata al 2026.
- **Agricoltura:** avviso PEO 2025 prot. 0049129 del 02/02/2026: performance (9 fasce, 25–40 punti), esperienza 30, titoli 23 + ulteriori 7, maggiorazione 5% su b) + c): tutti i valori confermati. Confermato anche l'avviso PEO 2024 prot. 0089976 del 26/02/2025 (non usato nel dataset, che riporta l'annualità più recente).
- **Cultura:** bando PEO 2025 rep. 2431 del 10/8/2026, Tabella C: performance 40 (fasce 40/38/36/0), esperienza 40, titoli 20 (diploma 10, triennale 13, magistrale 17; ulteriori 1/2/3/2/1/2): tutti i valori confermati. Il bando è stato sostituito dal rep. 2507 del 21/8/2026, non acquisito; la circolare n. 176/2026 ne riporta gli stessi criteri (40/40/20, Tabelle A, B, C).
- **Trasporti:** bando PEO 2025, D.D. rep. 84 del 22/10/2025, art. 2: esperienza 40 (3 punti/anno nell'ultima posizione, 0,5 prima, 0,3 in altre PA), performance 40 (media in venticinquesimi: 23-25 → 40, 20-22 → 30, 17-19 → 25), titoli 20 (licenza media 10, qualifica 13, diploma 15, triennale 18, magistrale 20; il titolo superiore assorbe l'inferiore, nessun titolo ulteriore), maggiorazione 5% di esperienza + titoli per chi non progredisce da oltre 6 anni (max 3 punti): tutti i valori confermati. La griglia è unica per le tre aree. L'Accordo definitivo del 29/9/2025 è citato ma non acquisito.
