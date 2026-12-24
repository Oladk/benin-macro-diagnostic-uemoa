# Étude 1 : les figures. Style : bleu marine en base, rouge seulement pour un vrai problème, vert pour un vrai point fort,
# pas de quadrillage, titre qui dit le message. Les nombres des titres viennent des tableaux.
source("scripts/00_config.R")
suppressPackageStartupMessages(library(ggplot2))
dec <- function(x, n = 1) format(round(x, n), nsmall = n, decimal.mark = ",")
theme_etude <- theme_minimal(base_size = 11, base_family = "sans") +
  theme(panel.grid = element_blank(), axis.line = element_line(colour = GRIS, linewidth = 0.3), axis.ticks = element_line(colour = GRIS, linewidth = 0.3),
        plot.title = element_text(face = "bold", colour = BLEU, size = 12.5, hjust = 0), plot.title.position = "plot",
        plot.subtitle = element_text(colour = "#555555", size = 9.5), plot.caption = element_text(colour = "#666666", size = 8, hjust = 0),
        plot.caption.position = "plot", axis.title = element_text(colour = "#444444", size = 9.5), legend.position = "top",
        legend.title = element_blank(), plot.margin = margin(10, 14, 8, 10))
cut <- function(x, w = 105) paste(strwrap(x, w), collapse = "\n")     # retours à la ligne pour que rien ne soit coupé
sauve <- function(g, nom, h = 4.4) {
  g <- g + labs(title = cut(g$labels$title, 72), subtitle = cut(g$labels$subtitle, 120), caption = cut(g$labels$caption, 135))
  ggsave(file.path(FIG, nom), g, width = 8, height = h + 0.25, dpi = 200, bg = "white")
}
SRC <- "Source : FMI, Perspectives de l'économie mondiale (WEO) ; calculs de l'auteur."

p  <- read.csv(file.path(CLEAN, "panel_annuel.csv"))
ben <- p |> filter(pays == "BEN", annee >= 1990, annee <= 2024)

# 1. Croissance et régimes
rg <- read.csv(file.path(TAB, "02_regimes_bai_perron.csv")) |> filter(grepl("Croissance", serie))
g1 <- ggplot(ben, aes(annee, croissance_weo)) +
  geom_col(fill = CLAIR, width = 0.75) +
  geom_segment(data = rg, aes(x = debut - 0.4, xend = fin + 0.4, y = moyenne, yend = moyenne), colour = BLEU, linewidth = 1.2, inherit.aes = FALSE) +
  geom_text(data = rg, aes(x = (debut + fin) / 2, y = 9.6, label = paste0(dec(moyenne), " % par an en moyenne")), colour = BLEU, size = 3.4, fontface = "bold", inherit.aes = FALSE) +
  labs(title = paste0("Depuis 2017, la croissance du Bénin tourne autour de ", dec(rg$moyenne[2]), " % par an, contre ", dec(rg$moyenne[1]), " % avant"),
       subtitle = "Croissance du PIB réel, 1990-2024. Une rupture retenue par le critère BIC, avec la source FMI comme avec celle de la Banque mondiale.",
       x = NULL, y = "% par an", caption = paste(SRC, "Test de rupture à date inconnue : p = 0,07 (significatif à 10 % seulement).")) + theme_etude
sauve(g1, "01_croissance_regimes.png")

# 2. Écart de production : HP contre Hamilton
cy <- read.csv(file.path(TAB, "03_cycle_benin.csv"))
ac <- read.csv(file.path(TAB, "03b_accord_des_filtres.csv"))
cyl <- cy |> dplyr::select(annee, `Filtre HP` = cycle_hp, `Filtre de Hamilton` = cycle_hamilton) |> pivot_longer(-annee) |> filter(!is.na(value))
g2 <- ggplot(cyl, aes(annee, value, colour = name)) + geom_hline(yintercept = 0, colour = GRIS, linewidth = 0.3) + geom_line(linewidth = 0.9) +
  scale_colour_manual(values = c("Filtre HP" = BLEU, "Filtre de Hamilton" = GRIS)) +
  labs(title = paste0("Les deux filtres donnent le même signe de l'écart de production dans ", ac$accord_de_signe_pct, " % des années seulement"),
       subtitle = paste0("Écart du PIB réel à sa tendance, en % de la tendance, 1990-2024. Corrélation entre les deux filtres : ", dec(ac$correlation, 2), "."),
       x = NULL, y = "% de la tendance", caption = paste(SRC, "Filtre HP avec lambda = 100 ; filtre de Hamilton avec h = 2 ans.")) + theme_etude
sauve(g2, "02_cycle_hp_hamilton.png")

# 3. Biais de fin de série du HP
tr <- read.csv(file.path(TAB, "03c_hp_temps_reel.csv")); bi <- read.csv(file.path(TAB, "03d_hp_biais_fin_de_serie.csv"))
trl <- tr |> dplyr::select(annee, `Écart final (toutes les années connues)` = ecart_final, `Écart calculé en s'arrêtant à chaque année` = ecart_temps_reel) |> pivot_longer(-annee)
g3 <- ggplot(trl, aes(annee, value, colour = name)) + geom_hline(yintercept = 0, colour = GRIS, linewidth = 0.3) + geom_line(linewidth = 0.9) +
  scale_colour_manual(values = c("Écart final (toutes les années connues)" = BLEU, "Écart calculé en s'arrêtant à chaque année" = ROUGE)) +
  labs(title = paste0("Quand on s'arrête à chaque année, le filtre HP donne le mauvais signe dans ", bi$valeur[2], " % des cas"),
       subtitle = paste0("Écart de production calculé avec les données corrigées d'aujourd'hui, sans les années suivantes. Révision moyenne : ", dec(bi$valeur[1]), " point de PIB."),
       x = NULL, y = "% de la tendance", caption = paste(SRC, "Filtre HP recalculé chaque année de 2000 à 2024.")) + theme_etude
sauve(g3, "03_hp_temps_reel.png")

# 4. Solde budgétaire du Bénin contre le seuil
bm <- read.csv(file.path(TAB, "04b_benin_marges_criteres.csv"))
bm$couleur <- ifelse(bm$annee < 2015 | bm$annee > 2019, "hors", ifelse(bm$solde >= -3, "sous", "au-dela"))
g4 <- ggplot(bm, aes(annee, solde, fill = couleur)) + geom_col(width = 0.75) +
  geom_hline(yintercept = -3, linetype = "dashed", colour = "#444444") +
  annotate("text", x = 2005.2, y = -3.35, label = "Seuil visé pour 2019 : -3 % du PIB", hjust = 0, size = 3.3, colour = "#444444") +
  annotate("text", x = 2017, y = 0.7, label = "Phase de convergence", size = 3.1, colour = "#444444") +
  annotate("text", x = 2022, y = 0.7, label = "Règles suspendues", size = 3.1, colour = "#444444") +
  scale_fill_manual(values = c(sous = VERT, `au-dela` = ROUGE, hors = "#B9BEC6"), guide = "none") +
  labs(title = "Le déficit du Bénin revient à 3 % du PIB en 2018, puis à 0,5 % en 2019, l'année visée par le Pacte",
       subtitle = "Solde budgétaire, % de l'ancien PIB. Vert : 3 % ou moins de déficit. Rouge : plus de 3 %. Gris : hors phase de convergence.",
       x = NULL, y = "% du PIB", caption = paste(SRC, "De 2021 à 2024 : solde global du rapport 2026 du FMI, prêts nets aux entreprises publiques compris.")) + theme_etude
sauve(g4, "04_solde_budgetaire_seuil.png")

# 5. Masse critique
mc <- read.csv(file.path(TAB, "05_masse_critique.csv"))
g5 <- ggplot(mc, aes(annee, etats_3_criteres, fill = masse_critique)) + geom_col(width = 0.75) +
  geom_hline(yintercept = 4, linetype = "dashed", colour = "#444444") +
  annotate("text", x = 2005, y = 7.2, label = "Trait pointillé : 4 États, qui doivent aussi peser 65 % du PIB", hjust = 0, size = 3.3, colour = "#444444") +
  scale_fill_manual(values = c(oui = VERT, non = BLEU, `hors phase de convergence` = "#B9BEC6"), guide = "none") + scale_y_continuous(breaks = 0:8, limits = c(0, 8)) +
  labs(title = "De 2015 à 2019, l'Union ne réunit les conditions du Pacte qu'en 2019, de justesse",
       subtitle = "États (sur 8) respectant à la fois l'inflation, le déficit et la dette. Vert : conditions réunies. Bleu : non réunies. Gris : hors phase de convergence, à titre de repère.",
       x = NULL, y = "Nombre d'États", caption = paste(SRC, "Seuils du texte de 2015.")) + theme_etude
sauve(g5, "05_masse_critique.png")

# 6. Dispersion de l'inflation
ds <- read.csv(file.path(TAB, "06_dispersion_inflation_croissance.csv")); sg <- read.csv(file.path(TAB, "06b_sigma_convergence.csv"))
g6 <- ggplot(ds, aes(annee, ecart_type_inflation)) + geom_line(colour = BLEU, linewidth = 1) + geom_point(colour = BLEU, size = 1.6) +
  annotate("segment", x = 1998, xend = 2009, y = sg$valeur[1], yend = sg$valeur[1], colour = GRIS, linewidth = 1.1) +
  annotate("segment", x = 2010, xend = 2024, y = sg$valeur[2], yend = sg$valeur[2], colour = GRIS, linewidth = 1.1) +
  annotate("text", x = 2000.6, y = 3.55, label = paste0("Moyenne 1998-2009 : ", dec(sg$valeur[1]), " points"), hjust = 0, size = 3.3, colour = "#444444") +
  annotate("text", x = 2010.2, y = 0.3, label = paste0("Moyenne 2010-2024 : ", dec(sg$valeur[2]), " point"), hjust = 0, size = 3.3, colour = "#444444") +
  labs(title = "Depuis 1998, l'écart d'inflation entre les huit pays ne se réduit pas : il reste de 1 à 2 points",
       subtitle = paste0("Écart type de l'inflation entre les 8 pays de l'UEMOA. Différence entre les deux périodes : p = ", gsub("\\.", ",", sg$valeur[5]), " (Welch), pas de tendance : p = ", gsub("\\.", ",", sg$valeur[4]), "."),
       x = NULL, y = "Écart type (points)", caption = paste(SRC, "Départ en 1998 : la Guinée-Bissau entre dans la zone en 1997 avec une inflation très élevée.")) + theme_etude
sauve(g6, "06_dispersion_inflation.png")

# 7. Synchronisation des cycles
sy <- read.csv(file.path(TAB, "07b_synchronisation_des_cycles.csv")) |> arrange(correlation_1996_2024)
sy$partenaire <- factor(sy$partenaire, levels = sy$partenaire)
g7 <- ggplot(sy, aes(correlation_1996_2024, partenaire)) + geom_vline(xintercept = 0, colour = GRIS, linewidth = 0.3) +
  geom_errorbar(aes(xmin = ic95_bas, xmax = ic95_haut), orientation = "y", width = 0.25, colour = GRIS, linewidth = 0.7) + geom_point(colour = BLEU, size = 2.6) +
  scale_x_continuous(limits = c(-1, 1)) +
  labs(title = "Le cycle économique du Bénin ne suit significativement celui d'aucun voisin",
       subtitle = "Corrélation des écarts de production (filtre HP), 1996-2024, avec l'intervalle de confiance à 95 % (29 années).",
       x = "Corrélation avec le cycle du Bénin", y = NULL, caption = paste(SRC, "L'intervalle contient zéro pour les huit pays.")) + theme_etude
sauve(g7, "07_synchronisation_cycles.png", h = 4.2)

# 8. Inflation du Bénin contre celle des partenaires
wi <- p |> filter(annee >= 1998, annee <= 2024, pays %in% PAYS_UEMOA) |> group_by(annee) |>
  summarise(partenaires = mean(inflation_weo[pays != "BEN"], na.rm = TRUE), benin = inflation_weo[pays == "BEN"], .groups = "drop")
rr <- read.csv(file.path(TAB, "08_inflation_benin_regression.csv")); coef_p <- rr$coefficient[rr$modele == rr$modele[1] & grepl("partenaires", rr$variable)]
pente <- coef(lm(benin ~ partenaires, wi))[2]   # pente de la droite tracée, sans le Nigeria
g8 <- ggplot(wi, aes(partenaires, benin)) + geom_smooth(method = "lm", se = TRUE, colour = BLEU, fill = CLAIR, linewidth = 0.9) +
  geom_point(colour = BLEU, size = 2) + geom_text(aes(label = ifelse(annee %in% c(2008, 2022, 2023, 1998), annee, "")), vjust = -0.9, size = 3, colour = "#444444") +
  labs(title = paste0("Quand l'inflation monte de 1 point chez les partenaires, elle monte d'environ ", dec(pente), " point au Bénin"),
       subtitle = "Inflation annuelle du Bénin et moyenne des sept autres pays de l'UEMOA, 1998-2024. Droite estimée avec son intervalle à 95 %.",
       x = "Inflation moyenne des partenaires (%)", y = "Inflation du Bénin (%)", caption = paste(SRC, paste0("En tenant compte du Nigeria : ", dec(coef_p), " point (voir le rapport)."))) + theme_etude
sauve(g8, "08_inflation_partenaires.png")
cat("Figures écrites.\n")
