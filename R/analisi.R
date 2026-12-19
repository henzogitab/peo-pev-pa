# =============================================================================
# Anzianità, performance e titoli nelle PEO dell'Area Funzionari (15 Ministeri)
# Esame di Analisi esplorativa dei dati e delle reti sociali (LM-91)
#
# Eseguire dalla cartella principale del progetto (quella che contiene data/):
#   Rscript R/analisi.R
# Pacchetti: tidyverse, igraph, ggraph (+ ggrepel per le etichette)
# =============================================================================

library(tidyverse)
library(igraph)
library(ggraph)
library(ggrepel)
library(patchwork)

dir.create("figure", showWarnings = FALSE)
theme_set(theme_minimal(base_size = 12) +
            theme(panel.grid.minor = element_blank(),
                  plot.title.position = "plot"))

# -----------------------------------------------------------------------------
# 0. Dati
# -----------------------------------------------------------------------------
# Alcune colonne del dataset (nomi in inglese, vedi docs/codebook.md) prendono
# un nome italiano per leggibilita'
procedure_peo <- read_csv("data/peo_procedure.csv", show_col_types = FALSE) |>
  rename(esperienza_max = exp_max,
         titoli_contendibili_pt = c_peo,
         altri_criteri_max = other_ordinary_max,
         diploma_pt = diploma_pts,
         triennale_pt = bachelor_pts,
         maeci_sterilizzata_pt = sterilized_extra_pts,
         titoli_max = titles_max)
archi <- read_csv("data/peo_titoli_archi.csv", show_col_types = FALSE) |>
  filter(!sterilizzato)   # nella rete solo i titoli realmente contendibili
perf  <- read_csv("data/perf_sintesi.csv", show_col_types = FALSE)

# Controlli di coerenza: la base ordinaria è la somma dei criteri,
# il bonus anzianità (seniority_bonus_max) resta fuori dalla base.
stopifnot(all(with(procedure_peo, perf_max + esperienza_max + titoli_max + altri_criteri_max) == procedure_peo$base_ordinaria))
stopifnot(n_distinct(procedure_peo$ministry_code) == 15)

# -----------------------------------------------------------------------------
# 1. Tenure Power Index
# -----------------------------------------------------------------------------
# Peso nominale: esperienza / base ordinaria del bando.
# TPI: peso dell'esperienza sui soli punti che distinguono i candidati.
#   - performance: quasi tutti al massimo (sezione performance) -> fuori
#   - titoli: la triennale (titolo di accesso) vale 0 -> solo titoli contendibili
#   - altri criteri: il test della Salute usa banche dati pubbliche -> fuori
#   TPI = Esperienza / (Esperienza + titoli contendibili + altri criteri contendibili)
tpi <- procedure_peo |>
  mutate(
    # altri criteri contendibili: il test della Salute attinge a banche dati
    # pubblicate in anticipo e si svolge online, da casa -> sterilizzato
    altri_criteri_contendibili = if_else(other_ordinary_public_bank, 0, altri_criteri_max),
    peso_nominale = 100 * esperienza_max / base_ordinaria,
    tpi = 100 * esperienza_max / (esperienza_max + titoli_contendibili_pt + altri_criteri_contendibili)
  )


# Seconda sterilizzazione: quota dei punti per i titoli che resta contendibile.
# Analisi: la laurea triennale (titolo di accesso) vale 0, come la formazione
# obbligatoria al MAECI. Scenario per i funzionari non laureati ancora in
# servizio (ad esaurimento): il titolo di accesso e' il diploma.
titoli_contendibili <- procedure_peo |>
  mutate(quota_contendibile = 100 * (titoli_max - triennale_pt - maeci_sterilizzata_pt) / titoli_max,
         quota_contendibile_diploma = 100 * (titoli_max - diploma_pt - maeci_sterilizzata_pt) / titoli_max)
titoli_contendibili |>
  select(ministry_code, titoli_max, diploma_pt, triennale_pt, maeci_sterilizzata_pt,
         quota_contendibile, quota_contendibile_diploma) |>
  arrange(desc(quota_contendibile)) |>
  print(n = Inf)

tpi |>
  select(ministry_code, base_ordinaria, esperienza_max, titoli_contendibili_pt, altri_criteri_contendibili, peso_nominale, tpi) |>
  arrange(desc(tpi)) |>
  mutate(across(where(is.double), \(x) round(x, 1))) |>
  print(n = Inf)

tpi_long <- tpi |>
  select(ministry_label, peso_nominale, tpi) |>
  pivot_longer(-ministry_label, names_to = "step", values_to = "peso") |>
  mutate(step = factor(step, levels = c("peso_nominale", "tpi"),
                       labels = c("Anzianità nominale", "TPI (anzianità reale)")))

ordine_ministeri_per_tpi <- tpi |> arrange(tpi) |> pull(ministry_label)

# Figura 1: dal peso nominale al peso reale dell'anzianita'
# geom_line con group unisce i due punti dello stesso Ministero
g1 <- ggplot(tpi_long, aes(x = peso, y = factor(ministry_label, levels = ordine_ministeri_per_tpi))) +
  geom_line(aes(group = ministry_label), colour = "grey75", linewidth = 1.2) +
  geom_point(aes(colour = step), size = 3.4) +
  geom_text(data = tpi, aes(x = tpi, y = factor(ministry_label, levels = ordine_ministeri_per_tpi),
                            label = paste0(round(tpi), "%")),
            inherit.aes = FALSE, nudge_x = 2.4, hjust = 0, size = 3.2, colour = "#d1495b") +
  scale_colour_manual(values = c("#9aa5b1", "#d1495b"), name = NULL) +
  scale_x_continuous(limits = c(20, 107), breaks = seq(20, 100, 20), labels = \(x) paste0(x, "%")) +
  labs(title = "Peso dell'anzianit\u00e0: quello scritto nel bando e quello reale",
       x = "Quota dell'esperienza sui punti che discriminano davvero", y = NULL) +
  theme(legend.position = "top")
ggsave("figure/01_tpi_dumbbell.png", g1, width = 8, height = 6, dpi = 300, bg = "white")

# Figura 6: quota dei punti titoli contendibile. Ogni barra = punti titoli del bando.
# Blu: contendibili con la triennale come titolo di accesso (etichetta nera).
# Azzurro: contendibili in piu' se il titolo di accesso e' il diploma (etichetta grigia).
# Grigio: punti che hanno gia' tutti.
titoli_per_ministero <- titoli_contendibili |>
  transmute(ministry_label = paste0(ministry_label, " (", titoli_max, " pt)"),
            quota_contendibile, quota_contendibile_diploma, titoli_max,
            `Contendibili (triennale = 0)` = titoli_max - triennale_pt - maeci_sterilizzata_pt,
            `Contendibili (diploma = 0)` = triennale_pt - diploma_pt,
            `Assegnati a tutti` = diploma_pt + maeci_sterilizzata_pt) |>
  pivot_longer(-c(ministry_label, quota_contendibile, quota_contendibile_diploma, titoli_max),
               names_to = "componente", values_to = "punti") |>
  mutate(quota = 100 * punti / titoli_max,
         componente = factor(componente, levels = c("Assegnati a tutti",
                                                    "Contendibili (diploma = 0)",
                                                    "Contendibili (triennale = 0)")))

ordine_ministeri_per_titoli <- titoli_per_ministero |>
  distinct(ministry_label, quota_contendibile) |>
  arrange(quota_contendibile) |>
  pull(ministry_label)

etichette_titoli <- titoli_per_ministero |>
  distinct(ministry_label, quota_contendibile, quota_contendibile_diploma)

g6 <- ggplot(titoli_per_ministero, aes(x = quota, y = factor(ministry_label, levels = ordine_ministeri_per_titoli))) +
  geom_col(aes(fill = componente), width = 0.75) +
  geom_text(data = etichette_titoli, aes(x = quota_contendibile, label = paste0(round(quota_contendibile), "%")),
            hjust = 1.15, size = 3.6, fontface = "bold", colour = "black") +
  geom_text(data = etichette_titoli, aes(x = quota_contendibile_diploma, label = paste0(round(quota_contendibile_diploma), "%")),
            hjust = -0.2, size = 3.4, fontface = "bold", colour = "grey45") +
  scale_fill_manual(values = c("Contendibili (triennale = 0)" = "#4c78a8",
                               "Contendibili (diploma = 0)" = "#a9c4e2",
                               "Assegnati a tutti" = "#e6e6e6"),
                    breaks = c("Contendibili (triennale = 0)",
                               "Contendibili (diploma = 0)",
                               "Assegnati a tutti"),
                    name = NULL) +
  scale_x_continuous(labels = \(x) paste0(x, "%"), expand = c(0, 0)) +
  labs(title = "Quanto dei punti per i titoli è davvero contendibile",
       subtitle = "Punti titoli del bando = 100%. In nero con la triennale come titolo di accesso, in grigio con il diploma",
       x = NULL, y = NULL) +
  theme(legend.position = "bottom", legend.direction = "vertical", plot.margin = margin(5, 15, 5, 5))
ggsave("figure/06_titoli_contendibili.png", g6, width = 8, height = 6, dpi = 300, bg = "white")

# Figura 2: composizione della base ordinaria (perche' il TPI sale)
# A sinistra le parti contendibili (esperienza, titoli contendibili, test della
# Salute), a destra quelle che non distinguono i candidati. La tacca nera segna
# il confine; il numero accanto e' l'ampiezza del contendibile sulla base.
composizione_base <- tpi |>
  transmute(ministry_label,
            `Performance (massimo per quasi tutti)` = perf_max,
            `Titoli già assegnati (triennale, formazione MAECI)` = triennale_pt + maeci_sterilizzata_pt,
            `Test finale Salute (banca dati pubblica)` = altri_criteri_max,
            `Titoli contendibili` = titoli_contendibili_pt,
            Esperienza = esperienza_max,
            base_ordinaria) |>
  pivot_longer(-c(ministry_label, base_ordinaria), names_to = "componente", values_to = "punti") |>
  mutate(quota = 100 * punti / base_ordinaria,
         contendibile = componente %in% c("Esperienza", "Titoli contendibili"),
         componente = factor(componente, levels = c("Performance (massimo per quasi tutti)",
                                                    "Test finale Salute (banca dati pubblica)",
                                                    "Titoli gi\u00e0 assegnati (triennale, formazione MAECI)",
                                                    "Titoli contendibili", "Esperienza")))

confine_contendibile <- composizione_base |>
  filter(contendibile) |>
  group_by(ministry_label) |>
  summarise(quota_contendibile = sum(quota))

ordine_ministeri_per_contendibile <- confine_contendibile |>
  arrange(quota_contendibile) |>
  pull(ministry_label)

g2 <- ggplot(composizione_base, aes(x = quota, y = factor(ministry_label, levels = ordine_ministeri_per_contendibile))) +
  geom_col(aes(fill = componente), width = 0.75) +
  geom_point(data = confine_contendibile, aes(x = quota_contendibile), shape = "|", size = 6.5, colour = "black") +
  geom_text(data = confine_contendibile, aes(x = quota_contendibile, label = paste0(round(quota_contendibile), "%")),
            hjust = -0.35, size = 3.6, fontface = "bold", colour = "black") +
  scale_fill_manual(values = c("Esperienza" = "#d1495b", "Titoli contendibili" = "#4c78a8",
                               "Test finale Salute (banca dati pubblica)" = "#cfcfcf",
                               "Titoli gi\u00e0 assegnati (triennale, formazione MAECI)" = "#bdbdbd",
                               "Performance (massimo per quasi tutti)" = "#e3e3e3"),
                    breaks = c("Esperienza", "Titoli contendibili", "Test finale Salute (banca dati pubblica)",
                               "Titoli gi\u00e0 assegnati (triennale, formazione MAECI)",
                               "Performance (massimo per quasi tutti)"),
                    name = NULL) +
  scale_x_continuous(labels = \(x) paste0(x, "%"), expand = expansion(mult = c(0, 0.02))) +
  labs(title = "Composizione della base ordinaria: contendibile e non contendibile",
       subtitle = "A sinistra della tacca nera i punti che distinguono i candidati; il numero ne indica l'ampiezza",
       x = NULL, y = NULL) +
  theme(legend.position = "bottom", legend.direction = "vertical")
ggsave("figure/02_composizione_base.png", g2, width = 8, height = 6, dpi = 300, bg = "white")

# Figura 3: distribuzioni reali delle valutazioni x scaglioni dei bandi
# Ogni fascia di valutazione osservata e' tradotta nei punti che il bando le assegna.
# Pannello sinistro: quota di dipendenti nelle fasce che valgono il massimo.
# Pannello destro: come si distribuisce chi NON raggiunge il massimo, per punti
# persi rispetto al massimo (calcolati sul centro della fascia di punti).
# Lavoro escluso: le fasce FRD non sono convertibili nei punti del bando.
fasce_valutazione <- read_csv("data/perf_incrocio_bandi.csv", show_col_types = FALSE) |>
  rename(dipendenti = n, punti_massimi = perf_max_voto) |>
  filter(!is.na(punti_bando_max)) |>
  mutate(fascia_al_massimo = punti_bando_max == punti_massimi)

valutazioni_per_ministero <- fasce_valutazione |>
  group_by(ministry_code, anno = anno_dati) |>
  summarise(quota_al_massimo = 100 * sum(dipendenti[fascia_al_massimo]) / sum(dipendenti),
            .groups = "drop")

# Per il grafico: numero di chi resta sotto il massimo, etichette, nome del Ministero
valutazioni_per_ministero <- valutazioni_per_ministero |>
  left_join(fasce_valutazione |> group_by(ministry_code) |>
              summarise(n_resto = sum(dipendenti[!fascia_al_massimo])), by = "ministry_code") |>
  mutate(etichetta = paste0(trimws(format(round(quota_al_massimo, 1), nsmall = 1, decimal.mark = ",")), "%")) |>
  left_join(procedure_peo |> select(ministry_code, ministry_label), by = "ministry_code") |>
  mutate(ministry_label = paste0(ministry_label, " (", anno, ")"),
         ministry_label = reorder(ministry_label, quota_al_massimo))
write_csv(valutazioni_per_ministero, "figure/performance_incrocio_sintesi.csv")

# Incrocio: ogni fascia pubblicata, con la quota di dipendenti e i punti che il bando le da'
incrocio_fasce_punti <- fasce_valutazione |>
  group_by(ministry_code) |>
  mutate(quota_dipendenti = 100 * dipendenti / sum(dipendenti)) |>
  ungroup() |>
  mutate(punti_persi = punti_massimi - (punti_bando_min + punti_bando_max) / 2,
         classe = case_when(fascia_al_massimo ~ "comprende il massimo",
                            punti_persi <= 3 ~ "da 1 a 3 punti in meno",
                            punti_persi <= 10 ~ "da 4 a 10 punti in meno",
                            TRUE ~ "oltre 10 punti in meno"),
         classe = factor(classe, levels = c("comprende il massimo", "da 1 a 3 punti in meno",
                                            "da 4 a 10 punti in meno", "oltre 10 punti in meno")),
         punti_bando = if_else(punti_bando_min == punti_bando_max,
                               format(punti_bando_max, decimal.mark = ",", drop0trailing = TRUE),
                               paste0(format(punti_bando_min, decimal.mark = ",", drop0trailing = TRUE), "\u2013",
                                      format(punti_bando_max, decimal.mark = ",", drop0trailing = TRUE))),
         etichetta = if_else(quota_dipendenti >= 45,
                             paste0(fascia_osservata, " \u2192 ", punti_bando, "/", punti_massimi), "")) |>
  left_join(valutazioni_per_ministero |> select(ministry_code, ministry_label), by = "ministry_code")
write_csv(incrocio_fasce_punti, "figure/performance_incrocio_fasce_punti.csv")

grafico_perf <- function(base = 11) {
  p_sx <- ggplot(valutazioni_per_ministero, aes(x = quota_al_massimo, y = ministry_label)) +
    geom_col(width = 0.7, fill = "#1b4f72") +
    geom_text(aes(label = etichetta), hjust = 1.1, colour = "white", size = base / 3.4, fontface = "bold") +
    scale_x_continuous(limits = c(0, 100), breaks = c(0, 50, 100), expand = c(0, 0),
                       labels = \(x) paste0(x, "%")) +
    labs(subtitle = "Dipendenti al massimo dei punti", x = NULL, y = NULL) +
    theme_minimal(base_size = base) +
    theme(panel.grid.major.y = element_blank(), plot.margin = margin(5, 30, 5, 5))
  p_dx <- ggplot(incrocio_fasce_punti, aes(x = quota_dipendenti, y = ministry_label, fill = classe,
                                            group = ordine_fascia)) +
    geom_col(width = 0.7, position = position_stack(reverse = TRUE), colour = "white", linewidth = 0.3) +
    geom_text(aes(label = etichetta), position = position_stack(vjust = 0.5, reverse = TRUE),
              colour = "white", size = base / 3.8, fontface = "bold") +
    scale_fill_manual(values = c("comprende il massimo" = "#1b4f72",
                                 "da 1 a 3 punti in meno" = "#7FA7CC",
                                 "da 4 a 10 punti in meno" = "#E39B5B",
                                 "oltre 10 punti in meno" = "#C2414F"),
                      name = "Punti che il bando d\u00e0 alla fascia") +
    scale_x_continuous(limits = c(0, 100.5), breaks = c(0, 50, 100), expand = c(0, 0),
                       labels = \(x) paste0(x, "%")) +
    scale_y_discrete(drop = FALSE) +
    labs(subtitle = "Fasce pubblicate \u2192 punti del bando", x = NULL, y = NULL) +
    theme_minimal(base_size = base) +
    theme(axis.text.y = element_blank(), panel.grid.major.y = element_blank(),
          legend.position = "bottom", legend.direction = "vertical")
  p_sx | p_dx
}

g3 <- grafico_perf(11) +
  plot_annotation(title = "Quanti dipendenti raggiungono il massimo dei punti di performance",
                  subtitle = "Ultima annualit\u00e0 pubblicata, tradotta negli scaglioni del bando. Lavoro escluso: fasce non convertibili",
                  caption = "Punti persi calcolati sul centro della fascia di punti che il bando assegna")
ggsave("figure/03_performance_concentrazione.png", g3, width = 10, height = 6.5, dpi = 300, bg = "white")

# Prova di robustezza: la media triennale dei bandi
# I dati sono annuali e non dicono chi resta nella fascia alta da un anno all'altro.
# Caso peggiore: ogni anno resta sotto il massimo una persona diversa. Allora chi
# e' in fascia alta tutti e tre gli anni (e quindi anche in media) e' almeno
# 1 - (quota sotto il massimo nell'anno 1 + anno 2 + anno 3).
# Senza dati pluriennali si usa tre volte la quota dell'ultimo anno.
media_triennale <- valutazioni_per_ministero |>
  mutate(pavimento = pmax(0, 100 - 3 * (100 - quota_al_massimo))) |>
  select(ministry_code, ministry_label, quota_al_massimo, pavimento) |>
  arrange(desc(quota_al_massimo))
# Controllo con dati veri: MEF Funzionari 2022-2024 (fascia >= 0,80)
pavimento_economia_dati_reali <- read_csv("data/perf_distribuzioni.csv", show_col_types = FALSE) |>
  filter(ministry_code == "MEF", area == "Funzionari", reference_year %in% 2022:2024) |>
  group_by(reference_year) |>
  summarise(quota_sotto_il_massimo = 100 * sum(count[threshold_lower < 0.8 | is.na(threshold_lower)]) / first(evaluated_count)) |>
  summarise(pavimento = 100 - sum(quota_sotto_il_massimo))
print(media_triennale)
print(pavimento_economia_dati_reali)
write_csv(media_triennale, "figure/performance_media_triennale.csv")

# -----------------------------------------------------------------------------
# 1b. Controllo sul campo: la graduatoria reale della PEO Funzionari Salute 2025
# -----------------------------------------------------------------------------
# 510 candidati non esclusi, punteggi per componente; vincono i primi 268.
graduatoria_salute <- read_csv("data/salute_graduatoria_funz_2025.csv",
                               col_types = cols(cabn = col_character())) |>
  filter(!(codice_duplicato & duplicated(cabn))) |>
  arrange(desc(totale)) |>
  mutate(esito = if_else(row_number() <= 268, "Vincitore", "Non vincitore"))

# Quanto pesa ogni componente: quota della varianza del totale che le si deve
# (covarianza della componente con il totale / varianza del totale)
peso_componenti_salute <- graduatoria_salute |>
  summarise(across(c(performance, esperienza, titoli, test),
                   \(x) 100 * cov(x, totale) / var(totale)))
print(peso_componenti_salute)

graduatoria_salute |>
  summarise(performance_al_massimo = 100 * mean(performance == 40),
            test_al_massimo = 100 * mean(test == 10),
            correlazione_esperienza_totale = cor(esperienza, totale)) |>
  print()

graduatoria_salute |>
  group_by(esito) |>
  summarise(candidati = n(), esperienza_media = mean(esperienza),
            solo_diploma = sum(titoli == 14)) |>
  print()

set.seed(42)  # geom_jitter: stessa disposizione dei punti a ogni esecuzione
g7 <- ggplot(graduatoria_salute, aes(x = esperienza, y = totale, colour = esito)) +
  geom_jitter(width = 0.15, height = 0.15, size = 2, alpha = 0.7) +
  scale_colour_manual(values = c("Vincitore" = "#C2414F", "Non vincitore" = "#9aa5b1"), name = NULL) +
  labs(title = "Salute, PEO Funzionari 2025: il punteggio totale segue l'esperienza",
       subtitle = "510 candidati; vincono i primi 268",
       x = "Punti di esperienza (max 30)", y = "Punteggio totale (max 100)") +
  theme(legend.position = "top")
ggsave("figure/07_salute_graduatoria.png", g7, width = 8, height = 6, dpi = 300, bg = "white")

# -----------------------------------------------------------------------------
# 2. Rete bipartita pesata Ministeri - titoli contendibili
# -----------------------------------------------------------------------------
nodi <- bind_rows(
  procedure_peo  |> transmute(name = ministry_code, label = ministry_label, tipo = "Ministero"),
  archi |> distinct(category_code, category_label, category_type) |>
    transmute(name = category_code, label = category_label, tipo = "Titolo", category_type)
)
rete <- graph_from_data_frame(
  archi |> transmute(from = ministry_code, to = category_code, weight = weight_norm100, points_raw),
  directed = FALSE, vertices = nodi)
V(rete)$type <- V(rete)$tipo == "Titolo"   # attributo logico richiesto da igraph per i grafi bipartiti
stopifnot(is_bipartite(rete))

V(rete)$degree   <- degree(rete)
V(rete)$strength <- strength(rete, weights = E(rete)$weight)

metriche_titoli <- tibble(
  categoria = V(rete)$label, nome = V(rete)$name, tipo = V(rete)$tipo,
  grado = V(rete)$degree, forza = round(V(rete)$strength, 2)
) |>
  filter(tipo == "Titolo") |>
  mutate(premio_medio = round(forza / grado, 2),
         quota_ministeri = round(100 * grado / 15)) |>
  arrange(desc(grado), desc(premio_medio))
print(metriche_titoli, n = Inf)
write_csv(metriche_titoli, "figure/metriche_titoli.csv")

# densità bipartita: archi osservati / archi possibili
n_min <- sum(!V(rete)$type); n_tit <- sum(V(rete)$type)
cat("Densit\u00e0 bipartita:", round(ecount(rete) / (n_min * n_tit), 3), "\n")

# Figura 4: grafo bipartito con layout Kamada-Kawai (lezione 20).
# Copia per il disegno: il peso diventa l'attributo "premio", cosi' il layout "kk"
# non lo usa come distanza e tratta la rete come non pesata.
rete_plot <- rete
E(rete_plot)$premio <- E(rete)$weight
rete_plot <- delete_edge_attr(rete_plot, "weight")
V(rete_plot)$premio_medio <- if_else(V(rete)$type, V(rete)$strength / V(rete)$degree, NA)
V(rete_plot)$etichetta <- if_else(V(rete)$type, str_wrap(V(rete)$label, 20), V(rete)$name)

set.seed(42)
g4 <- ggraph(rete_plot, layout = "kk") +
  geom_edge_link(aes(width = premio), color = "#A8B5C2", alpha = 0.45) +
  geom_node_point(aes(size = degree, color = premio_medio, shape = tipo)) +
  geom_node_text(aes(label = etichetta), repel = TRUE, size = 3, lineheight = 0.85) +
  scale_edge_width_continuous(range = c(0.15, 1.5), name = "Premio marginale\n(punti su base 100)") +
  scale_size_continuous(range = c(3, 10), name = "Grado") +
  scale_color_gradient(low = "#A6CBDD", high = "#124669", na.value = "#BC562E",
                       name = "Premio medio\n(punti su base 100)") +
  labs(title = "Ministeri (cerchi) e titoli contendibili (triangoli)") +
  theme_graph(base_family = "sans")
ggsave("figure/04_rete_bipartita.png", g4, width = 11, height = 8, dpi = 300, bg = "white")

# Figura 5: presenza formale (grado) e premio effettivo (forza / grado) dei titoli
g5 <- ggplot(metriche_titoli, aes(x = premio_medio, y = reorder(categoria, premio_medio))) +
  geom_col(fill = "#24779A", width = 0.7) +
  geom_text(aes(label = paste0(grado, "/15")), hjust = -0.15, size = 3.4, colour = "#203347") +
  scale_x_continuous(limits = c(0, 3.6)) +
  labs(title = "Quanto vale in media ciascun titolo, e in quanti Ministeri conta",
       x = "Premio medio (punti su base 100); accanto alla barra: Ministeri che lo riconoscono", y = NULL)
ggsave("figure/05_premio_titoli.png", g5, width = 9, height = 6, dpi = 300, bg = "white")

# -----------------------------------------------------------------------------
# 2b. Proiezioni e community detection (lezione 20)
# -----------------------------------------------------------------------------
# Proiezione sui Ministeri: due Ministeri sono legati se premiano gli stessi titoli
# (peso = numero di titoli in comune); stessa logica per i titoli.
proiezioni <- bipartite_projection(rete_plot)
proiezione_ministeri <- proiezioni$proj1
proiezione_titoli    <- proiezioni$proj2
cat("Densita' proiezione Ministeri:", edge_density(proiezione_ministeri),
    "| titoli:", round(edge_density(proiezione_titoli), 3), "\n")

set.seed(42)
partizioni <- list(
  Louvain     = cluster_louvain(proiezione_ministeri),
  Fast_greedy = cluster_fast_greedy(proiezione_ministeri),
  Walktrap    = cluster_walktrap(proiezione_ministeri)
)
comunita <- tibble(metodo = names(partizioni), partizione = unname(partizioni)) |>
  transmute(metodo,
            n_comunita = map_int(partizione, length),
            modularita = map_dbl(partizione, \(p) round(modularity(proiezione_ministeri, membership(p)), 3)))
print(comunita)
write_csv(comunita, "figure/comunita_ministeri.csv")

# -----------------------------------------------------------------------------
# 3. Versioni delle figure per le slide: senza titolo (lo porta la slide)
#    e in formato più piccolo, così testi ed etichette risultano più grandi
# -----------------------------------------------------------------------------
senza_titolo <- theme(plot.title = element_blank(), plot.subtitle = element_blank())
ggsave("figure/slide_01_tpi.png", g1 + senza_titolo + labs(x = NULL) + theme(text = element_text(size = 14)),
       width = 7.4, height = 5.6, dpi = 300, bg = "white")
ggsave("figure/slide_02_composizione.png", g2 + senza_titolo + theme(text = element_text(size = 13)),
       width = 7.2, height = 6.2, dpi = 300, bg = "white")
ggsave("figure/slide_03_performance.png", grafico_perf(13),
       width = 9.6, height = 6.2, dpi = 300, bg = "white")
ggsave("figure/slide_04_rete.png", g4 + senza_titolo, width = 10, height = 7.7, dpi = 300, bg = "white")
ggsave("figure/slide_05_premio.png", g5 + senza_titolo + labs(x = "Premio medio (punti su base 100)") + theme(text = element_text(size = 14)),
       width = 8, height = 6, dpi = 300, bg = "white")
ggsave("figure/slide_06_titoli.png", g6 + senza_titolo + theme(text = element_text(size = 13)),
       width = 7.2, height = 6.2, dpi = 300, bg = "white")
ggsave("figure/slide_07_salute.png", g7 + senza_titolo + theme(text = element_text(size = 14)),
       width = 7.4, height = 5.6, dpi = 300, bg = "white")
cat("Figure per le slide salvate\n")
