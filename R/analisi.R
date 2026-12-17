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

dir.create("figure", showWarnings = FALSE)
theme_set(theme_minimal(base_size = 12) +
            theme(panel.grid.minor = element_blank(),
                  plot.title.position = "plot"))

# -----------------------------------------------------------------------------
# 0. Dati
# -----------------------------------------------------------------------------
proc  <- read_csv("data/peo_procedure.csv", show_col_types = FALSE)
archi <- read_csv("data/peo_titoli_archi.csv", show_col_types = FALSE) |>
  filter(!sterilizzato)   # nella rete solo i titoli realmente contendibili
perf  <- read_csv("data/perf_sintesi.csv", show_col_types = FALSE)

# Controlli di coerenza: la base ordinaria è la somma dei criteri,
# il bonus anzianità (seniority_bonus_max) resta fuori dalla base.
stopifnot(all(with(proc, perf_max + exp_max + titles_max + other_ordinary_max) == proc$base_ordinaria))
stopifnot(n_distinct(proc$ministry_code) == 15)

# -----------------------------------------------------------------------------
# 1. Tenure Power Index in tre passaggi
# -----------------------------------------------------------------------------
# Step 1 (nominale): esperienza / base ordinaria
# Step 2 (performance sterilizzata): la performance è costante per quasi tutti
#         -> esce dal denominatore (scenario limite, documentato in perf_sintesi)
# Step 3 (TPI): si toglie anche la quota di titoli assorbita dalla triennale
#         TPI = Esperienza / (Esperienza + C_PEO + Altri criteri ordinari)
tpi <- proc |>
  mutate(
    step1_nom    = 100 * exp_max / base_ordinaria,
    step2_perf   = 100 * exp_max / (base_ordinaria - perf_max),
    step3_tpi    = 100 * exp_max / (exp_max + c_peo + other_ordinary_max),
    quota_titoli_sterilizzata = 100 * (bachelor_pts + sterilized_extra_pts) / titles_max
  )

tpi |>
  select(ministry_code, base_ordinaria, exp_max, c_peo, step1_nom, step2_perf, step3_tpi) |>
  arrange(desc(step3_tpi)) |>
  mutate(across(where(is.double), \(x) round(x, 1))) |>
  print(n = Inf)

tpi_long <- tpi |>
  select(ministry_label, step1_nom, step3_tpi) |>
  pivot_longer(-ministry_label, names_to = "step", values_to = "peso") |>
  mutate(step = factor(step, levels = c("step1_nom", "step3_tpi"),
                       labels = c("Anzianità nominale", "TPI (anzianità reale)")))

ordine <- tpi |> arrange(step3_tpi) |> pull(ministry_label)

# Figura 1: dal peso nominale al peso reale dell'anzianita'
# geom_line con group unisce i due punti dello stesso Ministero
g1 <- ggplot(tpi_long, aes(x = peso, y = factor(ministry_label, levels = ordine))) +
  geom_line(aes(group = ministry_label), colour = "grey75", linewidth = 1.2) +
  geom_point(aes(colour = step), size = 3.4) +
  geom_text(data = tpi, aes(x = step3_tpi, y = factor(ministry_label, levels = ordine),
                            label = paste0(round(step3_tpi), "%")),
            inherit.aes = FALSE, nudge_x = 2.4, hjust = 0, size = 3.2, colour = "#d1495b") +
  scale_colour_manual(values = c("#9aa5b1", "#d1495b"), name = NULL) +
  scale_x_continuous(limits = c(20, 107), breaks = seq(20, 100, 20), labels = \(x) paste0(x, "%")) +
  labs(title = "Peso dell'anzianit\u00e0: quello scritto nel bando e quello reale",
       x = "Quota dell'esperienza sui punti che discriminano davvero", y = NULL) +
  theme(legend.position = "top")
ggsave("figure/01_tpi_dumbbell.png", g1, width = 8, height = 6, dpi = 300, bg = "white")

# Figura 2: composizione della base ordinaria (perché il TPI sale)
comp <- tpi |>
  transmute(ministry_label,
            `Performance (sterilizzata)` = perf_max,
            `Titoli sterilizzati (triennale, formazione MAECI)` = bachelor_pts + sterilized_extra_pts,
            `Titoli contendibili` = c_peo,
            `Altri criteri ordinari` = other_ordinary_max,
            Esperienza = exp_max,
            base_ordinaria) |>
  pivot_longer(-c(ministry_label, base_ordinaria), names_to = "componente", values_to = "punti") |>
  mutate(quota = 100 * punti / base_ordinaria,
         componente = factor(componente, levels = c("Performance (sterilizzata)", "Titoli sterilizzati (triennale, formazione MAECI)",
                                                    "Altri criteri ordinari", "Titoli contendibili", "Esperienza")))
g2 <- ggplot(comp, aes(x = quota, y = factor(ministry_label, levels = ordine), fill = componente)) +
  geom_col(width = 0.75) +
  scale_fill_manual(values = c("#d9d9d9", "#bdbdbd", "#a1d99b", "#4c78a8", "#d1495b"), name = NULL) +
  scale_x_continuous(labels = \(x) paste0(x, "%"), expand = expansion(mult = c(0, 0.02))) +
  labs(title = "Composizione della base ordinaria (base 100)",
       subtitle = "In grigio le componenti che di fatto non discriminano", x = NULL, y = NULL) +
  theme(legend.position = "bottom", legend.direction = "vertical")
ggsave("figure/02_composizione_base.png", g2, width = 8, height = 6, dpi = 300, bg = "white")

# Figura 3: distribuzioni reali delle valutazioni x scaglioni dei bandi
# Per ogni Ministero: quota di personale nelle fasce osservate compatibili con il
# massimo dei punti del bando, e punti che il bando assegna a quelle fasce.
inc <- read_csv("data/perf_incrocio_bandi.csv", show_col_types = FALSE)
inc_sint <- inc |>
  group_by(ministry_code) |>
  summarise(
    misura   = first(misura), anno = first(anno_dati), max_voto = first(perf_max_voto),
    mappabile = all(!is.na(punti_bando_min)),
    n_tot    = sum(n),
    n_top    = if (mappabile) sum(n[punti_bando_max == max_voto]) else n[1],
    pmin_top = if (mappabile) min(punti_bando_min[punti_bando_max == max_voto]) else NA_real_,
    .groups  = "drop") |>
  mutate(quota = 100 * n_top / n_tot,
         scarto = max_voto - pmin_top,
         classe = case_when(!mappabile ~ "fascia alta, conversione non determinabile",
                            scarto == 0 ~ "tutti al massimo dei punti",
                            scarto <= 2 ~ "al massimo o a 1-2 punti",
                            TRUE ~ "fascia dei dati più larga di quella del bando"),
         classe = factor(classe, levels = c("tutti al massimo dei punti", "al massimo o a 1-2 punti",
                                            "fascia dei dati più larga di quella del bando",
                                            "fascia alta, conversione non determinabile")),
         punti = if_else(mappabile,
                         if_else(scarto == 0, sprintf("%g/%g pt", max_voto, max_voto),
                                 sprintf("%g–%g/%g pt", pmin_top, max_voto, max_voto)), "n.d."),
         etichetta = sprintf("%.1f%%  →  %s", quota, punti)) |>
  left_join(proc |> select(ministry_code, ministry_label), by = "ministry_code") |>
  mutate(ministry_label = paste0(ministry_label, " (", anno, ")"))
write_csv(inc_sint, "figure/performance_incrocio_sintesi.csv")

g3 <- ggplot(inc_sint, aes(x = quota, y = reorder(ministry_label, quota), fill = classe)) +
  geom_col(width = 0.7) +
  geom_text(aes(label = etichetta), x = 2, hjust = 0, colour = "white", size = 3.3, fontface = "bold") +
  scale_fill_manual(values = c("#1b4f72", "#4c78a8", "#9ecae1", "#bdbdbd"), name = "Punti del bando per quella fascia", drop = FALSE) +
  scale_x_continuous(limits = c(0, 100), expand = c(0, 0), labels = \(x) paste0(x, "%")) +
  labs(title = "Quasi tutti nella fascia che vale il massimo (o quasi) dei punti",
       subtitle = "Quota di personale nella fascia di valutazione compatibile con il massimo del bando.\nDati annuali: la media triennale usata dai bandi comprime ancora di più",
       x = NULL, y = NULL) +
  theme(legend.position = "bottom", legend.direction = "vertical")
ggsave("figure/03_performance_concentrazione.png", g3, width = 8.5, height = 6.5, dpi = 300, bg = "white")

# -----------------------------------------------------------------------------
# 2. Rete bipartita pesata Ministeri - titoli contendibili
# -----------------------------------------------------------------------------
nodi <- bind_rows(
  proc  |> transmute(name = ministry_code, label = ministry_label, tipo = "Ministero"),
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
ggsave("figure/slide_03_performance.png", g3 + senza_titolo + theme(text = element_text(size = 13)),
       width = 7.4, height = 5.7, dpi = 300, bg = "white")
ggsave("figure/slide_04_rete.png", g4 + senza_titolo, width = 10, height = 7.7, dpi = 300, bg = "white")
ggsave("figure/slide_05_premio.png", g5 + senza_titolo + labs(x = "Premio medio (punti su base 100)") + theme(text = element_text(size = 14)),
       width = 8, height = 6, dpi = 300, bg = "white")
cat("Figure per le slide salvate\n")
