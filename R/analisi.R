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
g1 <- ggplot(tpi_long, aes(x = peso, y = factor(ministry_label, levels = ordine))) +
  geom_vline(xintercept = 40, linetype = "dashed", colour = "grey40") +
  geom_segment(data = tpi, aes(x = step1_nom, xend = step3_tpi,
                               y = factor(ministry_label, levels = ordine),
                               yend = factor(ministry_label, levels = ordine)),
               inherit.aes = FALSE, colour = "grey75", linewidth = 1.2,
               arrow = arrow(length = unit(0.12, "cm"), type = "closed")) +
  geom_point(aes(colour = step), size = 3.4) +
  geom_text(data = tpi, aes(x = step3_tpi, y = factor(ministry_label, levels = ordine),
                            label = sprintf("%.0f%%", step3_tpi)),
            inherit.aes = FALSE, nudge_x = 2.4, hjust = 0, size = 3.2, colour = "#d1495b") +
  annotate("text", x = 40.8, y = 15.6, label = "tetto CCNL all'esperienza (40%)",
           hjust = 0, vjust = 0, size = 3.2, colour = "grey30") +
  scale_colour_manual(values = c("#9aa5b1", "#d1495b"), name = NULL) +
  scale_x_continuous(limits = c(20, 107), breaks = seq(20, 100, 20), labels = \(x) paste0(x, "%")) +
  coord_cartesian(clip = "off") +
  labs(title = "Peso dell'anzianità: quello scritto nel bando e quello reale",
       x = "Quota dell'esperienza sui punti che discriminano davvero", y = NULL) +
  theme(legend.position = "top", plot.margin = margin(15, 10, 5, 5))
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
  theme(legend.position = "bottom") + guides(fill = guide_legend(nrow = 2))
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
  geom_vline(xintercept = 99, linetype = "dotted", colour = "grey30") +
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

# Figura 4: grafo bipartito con layout radiale "nucleo-periferia".
# I Ministeri stanno su un anello esterno (ordinati per somiglianza dei profili di titoli,
# clustering gerarchico); ogni titolo e' collocato nella media pesata delle direzioni dei
# Ministeri che lo premiano e a una distanza dal centro decrescente con il grado:
# i titoli riconosciuti ovunque finiscono al centro (nucleo), quelli esclusivi accanto
# al loro unico Ministero (periferia). Evita sia la "palla di pelo" sia le colonne parallele.
inc_mat <- as_incidence_matrix(rete, attr = "weight")            # Ministeri x titoli
ord_min <- rownames(inc_mat)[hclust(dist(inc_mat))$order]
theta   <- setNames(2 * pi * (seq_along(ord_min) - 1) / length(ord_min), ord_min)
pos_min <- tibble(name = ord_min, x = cos(theta), y = sin(theta))
pos_tit <- archi |>
  group_by(name = category_code) |>
  summarise(cx = sum(weight_norm100 * cos(theta[ministry_code])) / sum(weight_norm100),
            cy = sum(weight_norm100 * sin(theta[ministry_code])) / sum(weight_norm100),
            grado = n(), .groups = "drop") |>
  mutate(ang = atan2(cy, cx),
         r   = 0.12 + 0.68 * (15 - grado) / 14,                        # grado 15 -> centro
         x   = r * cos(ang), y = r * sin(ang))
# piccola separazione dei titoli del nucleo (stesso grado, direzioni quasi uguali)
pos_tit <- pos_tit |> arrange(desc(grado), ang) |>
  mutate(k = row_number(), x = if_else(grado >= 13, 0.22 * cos(2 * pi * k / 7), x),
         y = if_else(grado >= 13, 0.22 * sin(2 * pi * k / 7), y),
         x = if_else(grado == 15, 0, x), y = if_else(grado == 15, 0, y))
# evita sovrapposizioni residue tra titoli fuori dal nucleo (rotazione di 0,3 rad)
for (i in seq_len(nrow(pos_tit))) for (j in seq_len(nrow(pos_tit))) {
  if (i < j && pos_tit$grado[j] < 13 &&
      sqrt((pos_tit$x[i] - pos_tit$x[j])^2 + (pos_tit$y[i] - pos_tit$y[j])^2) < 0.12) {
    a <- atan2(pos_tit$y[j], pos_tit$x[j]) + 0.3; rr <- sqrt(pos_tit$x[j]^2 + pos_tit$y[j]^2)
    pos_tit$x[j] <- rr * cos(a); pos_tit$y[j] <- rr * sin(a)
  }
}
lay <- tibble(name = V(rete)$name) |>
  left_join(bind_rows(pos_min, pos_tit |> select(name, x, y)), by = "name")

V(rete)$premio_medio <- ifelse(V(rete)$type, V(rete)$strength / V(rete)$degree, NA)
V(rete)$etichetta <- ifelse(V(rete)$type, str_wrap(V(rete)$label, 20), V(rete)$name)
g4 <- ggraph(rete, layout = "manual", x = lay$x, y = lay$y) +
  geom_edge_link(aes(edge_alpha = weight), edge_colour = "grey30", edge_width = 0.35) +
  geom_node_point(data = \(d) filter(d, type), aes(size = degree, fill = premio_medio),
                  shape = 21, colour = "white", stroke = 0.7) +
  geom_node_label(data = \(d) filter(d, !type), aes(label = etichetta),
                  fill = "#d1495b", colour = "white", size = 3, fontface = "bold",
                  label.size = 0, label.padding = unit(0.3, "lines")) +
  geom_node_label(data = \(d) filter(d, type), aes(label = etichetta),
                  repel = TRUE, size = 2.7, lineheight = 0.85, colour = "grey10",
                  fill = scales::alpha("white", 0.85), label.size = 0,
                  box.padding = 0.35, point.padding = 0.6, max.overlaps = 50, seed = 91) +
  scale_edge_alpha(range = c(0.08, 0.8), name = "Premio marginale\n(punti su base 100)") +
  scale_size(range = c(2.5, 11), breaks = c(1, 5, 10, 15), name = "Ministeri che\nriconoscono il titolo") +
  guides(size = guide_legend(override.aes = list(fill = "#4c78a8"))) +
  scale_fill_gradient(low = "#c6dbef", high = "#08306b", name = "Premio medio\n(punti su base 100)") +
  coord_fixed(clip = "off") +
  labs(title = "Quali titoli oltre la triennale vengono premiati, e quanto",
       subtitle = "Al centro i titoli riconosciuti quasi ovunque, ai margini quelli premiati da un solo Ministero") +
  theme_graph(base_family = "sans") +
  theme(legend.position = "right")
ggsave("figure/04_rete_bipartita.png", g4, width = 11, height = 8.5, dpi = 300, bg = "white")

cat("Fatto: figure salvate in figure/\n")

# -----------------------------------------------------------------------------
# 3. Versioni delle figure per le slide: senza titolo (lo porta la slide)
#    e in formato più piccolo, così testi ed etichette risultano più grandi
# -----------------------------------------------------------------------------
senza_titolo <- theme(plot.title = element_blank(), plot.subtitle = element_blank())
ggsave("figure/slide_01_tpi.png", g1 + senza_titolo + labs(x = NULL) + theme(text = element_text(size = 14)),
       width = 7.4, height = 5.6, dpi = 300, bg = "white")
ggsave("figure/slide_02_composizione.png", g2 + senza_titolo + theme(text = element_text(size = 13)) +
         guides(fill = guide_legend(ncol = 2)),
       width = 7.8, height = 5.9, dpi = 300, bg = "white")
ggsave("figure/slide_03_performance.png", g3 + senza_titolo + theme(text = element_text(size = 13),
         plot.margin = margin(5, 22, 5, 5)),
       width = 7.4, height = 5.7, dpi = 300, bg = "white")
ggsave("figure/slide_04_rete.png", g4 + senza_titolo, width = 10.4, height = 8, dpi = 300, bg = "white")
cat("Figure per le slide salvate\n")
