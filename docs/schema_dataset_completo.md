# Schema del dataset completo (v2.0)

Cartella `data/completo/`. Contiene tutte le progressioni dei Ministeri presenti nel corpus delle fonti, come scritte negli atti:

- **PEO**: progressioni economiche all'interno delle aree (differenziali stipendiali e, prima del CCNL 2019-21, fasce retributive). Aree Operatori, Assistenti e Funzionari.
- **PEV**: progressioni tra le aree (Operatori → Assistenti, Assistenti → Funzionari, Funzionari → Elevate professionalità), in regime transitorio (art. 18, c. 6, CCNL 2019-21) o a regime (art. 52, c. 1-bis, d.lgs. 165/2001).

I file sono generati da `scripts/02_dataset_completo.py`. Le cartelle `data/` (file nella radice) e `R/analisi.R` restano quelle dell'analisi sui Funzionari (v1.x) e non cambiano.

Nessun valore è ricostruito per analogia. Se un atto non è disponibile, i campi restano vuoti e lo stato lo segnala.

## 1. Tabelle

| File | Una riga per | Chiave | Collegamento |
|---|---|---|---|
| `peo_procedure.csv` | procedura PEO × area (× sottostruttura) | `peo_record_id` | — |
| `peo_performance.csv` | fascia o formula di conversione della performance | `performance_rule_id` | `peo_record_id` |
| `peo_esperienza.csv` | regola di servizio o anzianità | `experience_rule_id` | `peo_record_id` |
| `peo_titoli.csv` | titolo o gruppo di titoli | `title_rule_id` | `peo_record_id` |
| `peo_altri_criteri.csv` | altro criterio (maggiorazioni, penalità, formazione, test) | `other_rule_id` | `peo_record_id` |
| `pev_procedure.csv` | procedura PEV × profilo o famiglia professionale | `pev_record_id` | — |
| `pev_accesso.csv` | percorso di ammissione (titolo + anni di esperienza) | `access_path_id` | `pev_record_id` |
| `pev_titoli.csv` | titolo di accesso o titolo ulteriore | `title_rule_id` | `pev_record_id` |
| `pev_esperienza.csv` | regola di esperienza | `experience_rule_id` | `pev_record_id` |
| `pev_performance.csv` | fascia di performance | `performance_rule_id` | `pev_record_id` |
| `pev_prove.csv` | prova (scritta, orale, test, colloquio) | `test_rule_id` | `pev_record_id` |
| `pev_altri_criteri.csv` | altro criterio (incarichi, curriculum, certificazioni) | `other_rule_id` | `pev_record_id` |
| `fonti_atti.csv` | atto (accordo, bando, avviso, circolare, esito) | `source_id` | `source_id`, `*_source_id` |
| `copertura.csv` | procedura | `procedure_id` | sintesi di controllo |

Ogni regola di dettaglio riporta la fonte: `source_id` (in `fonti_atti.csv`), `evidence_page` (pagina) ed `evidence_locator` (articolo, comma, tabella o allegato).

## 2. Procedure

### `peo_procedure.csv`

| Campo | Contenuto |
|---|---|
| `peo_record_id`, `procedure_id` | ID del record (ministero-PEO-anno-area) e della procedura |
| `ministry_code`, `ministry_name` | sigla e nome del Ministero (Difesa e Agenzia Industrie Difesa: `DIF`) |
| `reference_year` | annualità della progressione |
| `procedure_type` | `differenziale` (CCNL 2019-21 e 2022-24) o `PEO-previgente` (fasce economiche) |
| `area` | area in cui il dipendente resta inquadrato |
| `ordinary_access_title_area` | titolo ordinario di accesso all'area: `middle_school`, `upper_secondary`, `bachelor` |
| `agreement_source_id`, `implementing_source_id`, `additional_source_ids` | accordo, bando o avviso, altri atti (separati da `;`) |
| `effective_date`, `eligible_population`, `min_service_months`, `min_months_since_last_progression`, `disciplinary_exclusion` | decorrenza e requisiti |
| `beneficiaries_planned`, `applicants_count` | differenziali messi a bando; candidati (se noti da un esito) |
| `total_score_max` | massimo nominale dichiarato dall'atto |
| `performance_score_max`, `experience_score_max`, `titles_score_max`, `other_score_max` | massimi per criterio; `other` comprende maggiorazioni e test |
| `component_score_sum`, `score_total_check` | somma dei massimi e controllo (`CHECK` se una maggiorazione supera il massimo nominale: atteso e annotato) |
| `tie_break_rule` | precedenze a parità di punteggio |
| `extraction_status` | `verified`; `blocked_missing_source` (atto con i criteri non disponibile) |
| `verification_status` | `single_check` o `double_check` |
| `professional_family`, `profile` | solo dove il bando distingue sottostrutture (es. Lavoro, Archivi notarili) |

### `pev_procedure.csv`

Stessi campi identificativi, più:

| Campo | Contenuto |
|---|---|
| `procedure_type` | `PEV-transitoria` (art. 18, c. 6, CCNL 2019-21), `PEV-regime` (art. 52, c. 1-bis), `EP` (accesso alle Elevate professionalità) |
| `source_area`, `destination_area` | area di provenienza e di destinazione |
| `professional_family`, `profile`, `territorial_scope` | famiglia, profilo, ambito (nazionale, regionale, ruolo di Bolzano) |
| `publication_date`, `application_deadline`, `vacancies`, `successful_count` | date e posti |
| `access_titles_score_max`, `additional_titles_score_max`, `experience_score_max`, `performance_score_max`, `tests_score_max`, `other_score_max` | massimi per criterio |
| `extraction_status` | `complete`; `complete_annex_missing` (massimi verificati, allegato di dettaglio non acquisito) |

## 3. Regole di dettaglio: campi principali

- **Performance**: `evaluation_years`, `years_count`, `aggregation_method` (media, somma), `raw_scale_min/max`, `conversion_type` (`bands`, `continuous_formula`, `special_case`, `bonus`, `other`), `band_order`, `threshold_lower/upper` con inclusività, `procedure_points` (punti della fascia), `formula_text_normalized`, `coefficient`, `intercept`, `performance_score_cap`, `missing_evaluation_rule` (cosa si attribuisce a chi non è valutato).
- **Esperienza**: `service_scope` (PEO) o `experience_type` (PEV: `source_area`, `internal_source_area`, `coherent_in_source_area`, `other_public_administration`, `other_justice_area` …), `time_unit` (`year`, `month`, `day`), `points_per_unit`, `maximum_units`, `experience_score_cap`, `fraction_rule`, `overlap_rule`.
- **Titoli**: `title_group` (titolo principale o di accesso: `principal`/`instruction`; ulteriori: `additional`, `postgraduate`, `post_lauream`, `professional_license`, `doctorate`), `title_label_normalized`, `title_level`, `points_each`, `title_group_cap`, `counting_mode` (`best_title`/`highest_title`: vale solo il più alto; `each`: ogni titolo; `one_per_type`: uno per tipo; `sum_capped`/`cumulative_with_cap`: somma entro il tetto; `alternative`), `absorption_rule`, `relevance_required`/`profile_relevance_required` (attinenza richiesta). Nelle PEO: `ordinary_for_area`, `higher_than_ordinary`; nelle PEV: `used_in_access_path`, `ordinary_for_source_area`, `ordinary_for_destination_area`, `additional_to_access_title`.
- **Altri criteri**: `criterion_family` (es. `seniority_bonus`: maggiorazione per mancata progressione; `disciplinary_penalty`; `training`; `assessment_test`; nelle PEV incarichi, posizioni organizzative, curriculum, certificazioni), `unit`, `points_each`, `formula_text_normalized`, `criterion_cap`, `counting_mode`.
- **Prove (PEV)**: `test_type` (`written`, `oral`, `assessment`), `topics`, `questions_count`, `duration_minutes`, `score_min/max`, `passing_score`, `is_eliminatory`, `score_correct/blank/wrong`, `scoring_method`.
- **Accesso (PEV)**: `path_order`, `path_relation` (percorsi alternativi), `required_title_label/level`, `minimum_experience_years`, `experience_scope`, `admission_only`, `also_scored`, condizioni di servizio e disciplinari, `legal_basis`.
- `value_status`: `observed` (letto nell'atto); `source_partial` (atto incompleto).

I vocabolari dei campi categoriali vengono da più blocchi di estrazione e non sono del tutto uniformi (per esempio `principal` e `instruction` per il titolo di base; famiglie di criteri in italiano e in inglese). Nelle analisi conviene ricodificarli.

## 4. `fonti_atti.csv`

| Campo | Contenuto |
|---|---|
| `source_id`, `ministry_code`, `procedure_id`, `reference_year`, `area` | identificazione |
| `act_type`, `act_role`, `act_date` | tipo (accordo, bando, decreto, avviso, circolare, esito) e ruolo (base, attuazione, interpretativo, modificativo, esito) |
| `citation_short` | estremi dell'atto. Gli URL non sono riportati: gli atti si citano con gli estremi |
| `relevant_pages` | pagine con posti, requisiti e criteri |
| `verification_status` | `testo integrale` (letto nel testo completo dell'atto); `web (file non nella cartella)`; `web; file non acquisito`; `citato; criteri letti nel bando` |

`sources/documenti_cartella.txt` elenca i documenti del corpus usati per la verifica sul testo integrale.

## 5. Lacune note

| Procedura | Stato | Motivo |
|---|---|---|
| MIMIT PEO 2021 (3 aree) | `blocked_missing_source` | disponibile solo il decreto di attribuzione, senza griglia |
| MASE PEO 2024 (3 aree) | `blocked_missing_source` | bando PEO 2024 non nel corpus |
| MUR PEO 2022 (Assistenti, Funzionari) | `blocked_missing_source` | il bando rinvia alla tabella del contratto integrativo del 19/12/2022, non acquisito |
| MIC PEV 2025 a regime (11 posizioni) | `complete_annex_missing` | Allegato 2 (competenze per posizione) non acquisito |

Il MAECI non ha PEV nel corpus. Le agenzie fiscali e gli enti fuori bilancio (ADM, AdE, INL) sono esclusi da questa versione.
