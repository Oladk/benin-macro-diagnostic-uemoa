# Étude 1, partie C : tableau de bord de situation du Bénin, contrôle croisé des sources et classeur Excel.
source("scripts/00_config.R")
suppressPackageStartupMessages(library(openxlsx))

FIN <- 2024
p <- read.csv(file.path(CLEAN, "panel_annuel.csv"))
long <- read.csv(file.path(CLEAN, "series_longues.csv"))

# ---------- Tableau de situation : observé, estimation, projection ----------
ben <- p |> filter(pays == "BEN", annee >= 2019, annee <= 2027) |>
  transmute(annee, statut = ifelse(annee <= FIN, "observé", ifelse(annee == FIN + 1, "estimation", "projection FMI")),
            croissance = croissance_weo, inflation = inflation_weo, solde_budgetaire = solde_budgetaire_pct_pib,
            dette = dette_pct_pib, compte_courant = compte_courant_pct_pib)
write.csv(ben, file.path(TAB, "09_situation_benin_2019_2027.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Position du Bénin parmi les huit pays en 2024
pos <- p |> filter(pays %in% PAYS_UEMOA, annee == FIN) |>
  transmute(pays = NOMS[pays], croissance = croissance_weo, inflation = inflation_weo, solde = solde_budgetaire_pct_pib, dette = dette_pct_pib) |>
  arrange(desc(croissance)) |> mutate(rang_croissance = row_number())
write.csv(pos, file.path(TAB, "09b_position_2024_huit_pays.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------- Contrôle croisé FMI / Banque mondiale (si les fichiers de la Banque sont présents) ----------
wdi_g <- file.path(RAW, "wdi_NY.GDP.MKTP.KD.ZG.json"); wdi_i <- file.path(RAW, "wdi_FP.CPI.TOTL.ZG.json")
cc <- NULL
lire <- function(f, nom) { d <- fromJSON(f, simplifyDataFrame = TRUE)[[2]]
  tibble(pays = d$countryiso3code, annee = as.integer(d$date), wdi = as.numeric(d$value)) |> filter(!is.na(wdi)) |> mutate(variable = nom) }
if (file.exists(wdi_i)) {
  w <- lire(wdi_i, "inflation") |> inner_join(p |> transmute(pays, annee, fmi = inflation_weo), by = c("pays", "annee"))
  if (file.exists(wdi_g)) w <- bind_rows(w, lire(wdi_g, "croissance") |> inner_join(p |> transmute(pays, annee, fmi = croissance_weo), by = c("pays", "annee")))
  cc <- w |> filter(pays == "BEN", annee <= FIN, !is.na(fmi), !is.na(wdi)) |> group_by(variable) |>
    summarise(annees_comparees = n(), ecart_absolu_moyen = round(mean(abs(wdi - fmi)), 2), ecart_max = round(max(abs(wdi - fmi)), 2),
              annees_ecart_sup_1pt = sum(abs(wdi - fmi) > 1), .groups = "drop")
  write.csv(cc, file.path(TAB, "00b_controle_croise_wdi_fmi.csv"), row.names = FALSE, fileEncoding = "UTF-8")
  print(cc)
}

# ---------- Classeur Excel : « Données brutes » et « Données nettoyées » séparées ----------
wb <- createWorkbook()
bleu <- createStyle(fontName = "Arial", fontSize = 10, fontColour = "#FFFFFF", fgFill = BLEU, textDecoration = "bold", halign = "center", wrapText = TRUE)
corps <- createStyle(fontName = "Arial", fontSize = 10)
ajoute <- function(nom, df, largeur = NULL) {
  addWorksheet(wb, nom, gridLines = FALSE)
  writeData(wb, nom, df, headerStyle = bleu)
  addStyle(wb, nom, corps, rows = 2:(nrow(df) + 1), cols = seq_len(ncol(df)), gridExpand = TRUE)
  setColWidths(wb, nom, cols = seq_len(ncol(df)), widths = if (is.null(largeur)) "auto" else largeur)
  freezePane(wb, nom, firstRow = TRUE)
}
lisez <- data.frame(Rubrique = c("Objet", "Sources", "Données brutes", "Données nettoyées", "Années", "Formules", "Limites"),
  Contenu = c("Diagnostic de la croissance et de l'inflation du Bénin et critères de convergence de l'UEMOA (étude de cas).",
              "FMI, Perspectives de l'économie mondiale (base DataMapper), et Banque mondiale (WDI). Téléchargées le jour de la dernière exécution, voir data/raw/MANIFEST.csv.",
              "Feuille « Données brutes » : valeurs telles que publiées par les sources, au format long, sans aucun retrait. Elle contient aussi les projections jusqu'en 2031.",
              "Feuille « Données nettoyées » : huit pays de l'UEMOA et le Nigeria, un tableau large par année, avec le statut de chaque année (observé, estimation, projection). Aucune valeur n'est modifiée.",
              "Observé jusqu'en 2024. 2025 est une estimation. 2026 et après sont des projections du FMI et ne servent à aucune estimation statistique.",
              "Dans la feuille « Bénin, marges », le solde de 2021 à 2024 est celui du rapport 2026 du FMI, prêts nets aux entreprises publiques compris. Les marges et le nombre de critères respectés sont calculés par formules.",
              "Dette et solde en pourcentage de l'ancien PIB, sauf dans la feuille « Dette, deux PIB ». Données annuelles : environ 45 observations par pays. Les résultats statistiques sont indicatifs, voir le rapport."))
ajoute("Lisez-moi", lisez, c(22, 120))
ajoute("Données brutes", long |> arrange(variable, pays, annee) |> transmute(variable, pays, annee, valeur, source), c(34, 8, 8, 12, 8))
clean <- p |> arrange(pays, annee) |> mutate(statut = ifelse(annee <= FIN, "observé", ifelse(annee == FIN + 1, "estimation", "projection"))) |>
  filter(annee >= 1980, pays %in% c(PAYS_UEMOA, "NGA"))
ajoute("Données nettoyées", clean)
cr <- read.csv(file.path(TAB, "04b_benin_marges_criteres.csv")) |> transmute(annee, inflation, solde, dette)
addWorksheet(wb, "Bénin, marges", gridLines = FALSE)
writeData(wb, "Bénin, marges", data.frame(Année = cr$annee, `Inflation (%)` = cr$inflation, `Solde budgétaire (% PIB)` = cr$solde, `Dette (% PIB)` = cr$dette,
          `Marge inflation (3 - inflation)` = NA, `Marge solde (solde + 3)` = NA, `Marge dette (70 - dette)` = NA, `Critères respectés (sur 3)` = NA, check.names = FALSE), headerStyle = bleu)
n <- nrow(cr)
for (i in seq_len(n)) { r <- i + 1
  writeFormula(wb, "Bénin, marges", paste0("3-B", r), startRow = r, startCol = 5)
  writeFormula(wb, "Bénin, marges", paste0("C", r, "+3"), startRow = r, startCol = 6)
  writeFormula(wb, "Bénin, marges", paste0("70-D", r), startRow = r, startCol = 7)
  writeFormula(wb, "Bénin, marges", paste0("(E", r, ">=0)+(F", r, ">=0)+(G", r, ">=0)"), startRow = r, startCol = 8) }
addStyle(wb, "Bénin, marges", corps, rows = 2:(n + 1), cols = 1:8, gridExpand = TRUE)
setColWidths(wb, "Bénin, marges", cols = 1:8, widths = c(8, 14, 22, 14, 26, 24, 24, 24)); freezePane(wb, "Bénin, marges", firstRow = TRUE)
ajoute("Critères par pays", read.csv(file.path(TAB, "04_respect_des_criteres_par_pays.csv")))
ajoute("Masse critique", read.csv(file.path(TAB, "05_masse_critique.csv")))
ajoute("Dette, deux PIB", read.csv(file.path(TAB, "10_dette_benin_ancien_nouveau_pib.csv")))
ajoute("Régimes", read.csv(file.path(TAB, "02_regimes_bai_perron.csv")))
ajoute("Tests de rupture", read.csv(file.path(TAB, "02b_tests_de_rupture.csv")))
ajoute("Stationnarité", read.csv(file.path(TAB, "01_stationnarite.csv")))
ajoute("Cycle du Bénin", read.csv(file.path(TAB, "03_cycle_benin.csv")))
ajoute("Synchronisation", read.csv(file.path(TAB, "07b_synchronisation_des_cycles.csv")))
ajoute("Inflation (régression)", read.csv(file.path(TAB, "08_inflation_benin_regression.csv")))
dir.create("livrables", showWarnings = FALSE)
saveWorkbook(wb, "livrables/Benin_diagnostic_macro_UEMOA.xlsx", overwrite = TRUE)
cat("Classeur écrit.\n")
