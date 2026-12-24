# Étude 1, partie B : le Bénin face aux critères de convergence de l'UEMOA et face à ses voisins.
#   1. Respect des trois critères de premier rang du Pacte de 2015, huit pays, 2005-2024
#   2. La masse critique (au moins 4 États respectant les trois critères et 65 % du PIB de l'Union)
#   3. Convergence des inflations entre pays (sigma-convergence)
#   4. Les cycles économiques du Bénin sont-ils synchronisés avec ceux de ses partenaires ?
#   5. Qu'est-ce qui fait bouger l'inflation béninoise ? (partenaires UEMOA, Nigeria)
source("scripts/00_config.R")
suppressPackageStartupMessages({ library(mFilter); library(sandwich); library(lmtest); library(vars) })

FIN <- 2024
p <- read.csv(file.path(CLEAN, "panel_annuel.csv")) |> filter(annee <= FIN)

# Bénin : solde global dons compris du rapport 2026 du FMI (prêts nets aux entreprises publiques inclus) et PIB en nouvelle base
comp <- read.csv("data/sources_complementaires.csv")

# ---------- 1. Critères de premier rang (Acte additionnel 01/2015, art. 7) ----------
# Seuils du texte : inflation moyenne annuelle <= 3 %, solde budgétaire global dons compris >= -3 % du PIB, dette <= 70 % du PIB.
# Les assouplissements temporaires décidés depuis 2020 ne sont pas appliqués : on lit le texte tel qu'il est écrit.
# Pour le Bénin de 2021 à 2024, le solde suit la définition du Pacte (dons et prêts nets compris). Cette correction n'est pas faite
# pour les sept autres pays, faute d'avoir vérifié leurs rapports.
sol_ben <- comp |> filter(!is.na(solde_global_dons_compris_pct_pib)) |> transmute(pays = "BEN", annee, solde_pacte = solde_global_dons_compris_pct_pib)
crit <- p |> filter(pays %in% PAYS_UEMOA, annee >= 2005) |> left_join(sol_ben, by = c("pays", "annee")) |>
  mutate(solde_budgetaire_pct_pib = coalesce(solde_pacte, solde_budgetaire_pct_pib)) |>
  transmute(pays, annee, inflation = inflation_weo, solde = solde_budgetaire_pct_pib, dette = dette_pct_pib,
            pib_usd = pib_nominal_milliards_usd,
            ok_inflation = inflation <= 3, ok_solde = solde >= -3, ok_dette = dette <= 70) |>
  mutate(nb_criteres_respectes = ok_inflation + ok_solde + ok_dette,
         tous_respectes = ok_inflation & ok_solde & ok_dette,
         donnees_completes = !is.na(inflation) & !is.na(solde) & !is.na(dette))
write.csv(crit, file.path(CLEAN, "criteres_uemoa_par_pays_annee.csv"), row.names = FALSE, fileEncoding = "UTF-8")

taux <- function(d) d |> group_by(pays) |>
  summarise(annees = n(),
            inflation_ok_pct = round(100 * mean(ok_inflation, na.rm = TRUE)),
            solde_ok_pct = round(100 * mean(ok_solde, na.rm = TRUE)),
            dette_ok_pct = round(100 * mean(ok_dette, na.rm = TRUE)),
            trois_criteres_pct = round(100 * mean(tous_respectes, na.rm = TRUE)), .groups = "drop") |>
  mutate(pays = NOMS[pays])
t1 <- bind_rows(taux(filter(crit, annee <= 2014)) |> mutate(periode = "2005-2014"),
                taux(filter(crit, annee >= 2015, annee <= 2019)) |> mutate(periode = "2015-2019"),
                taux(filter(crit, annee >= 2015)) |> mutate(periode = "2015-2024"))
write.csv(t1, file.path(TAB, "04_respect_des_criteres_par_pays.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Le Bénin année par année : marge par rapport à chaque seuil (positif = marge, négatif = dépassement)
ben_crit <- crit |> filter(pays == "BEN") |>
  transmute(annee, inflation, marge_inflation = 3 - inflation, solde, marge_solde = solde + 3,
            dette, marge_dette = 70 - dette, nb_criteres_respectes)
write.csv(ben_crit, file.path(TAB, "04b_benin_marges_criteres.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------- 2. Masse critique ----------
mc <- crit |> group_by(annee) |>
  summarise(etats_3_criteres = sum(tous_respectes, na.rm = TRUE),
            part_pib_pct = round(100 * sum(pib_usd[tous_respectes %in% TRUE], na.rm = TRUE) / sum(pib_usd, na.rm = TRUE), 1),
            etats_donnees_manquantes = sum(!donnees_completes), .groups = "drop") |>
  # Le verdict n'a de sens que pour la phase de convergence du Pacte de 2015 (2015 à 2019) : avant, les critères étaient différents ;
  # depuis avril 2020, les règles sont suspendues.
  mutate(masse_critique = ifelse(annee >= 2015 & annee <= 2019, ifelse(etats_3_criteres >= 4 & part_pib_pct >= 65, "oui", "non"), "hors phase de convergence"))
write.csv(mc, file.path(TAB, "05_masse_critique.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------- 2 bis. La dette du Bénin : ancien et nouveau PIB, et ce qui explique la hausse ----------
b <- p |> filter(pays == "BEN", annee >= 2018) |> inner_join(comp, by = "annee") |> arrange(annee) |>
  mutate(pib_ancien = pib_nominal_milliards_usd * taux_change_fcfa_par_dollar, ratio = pib_nouvelle_base_milliards_fcfa / pib_ancien)
ben_sol <- crit |> filter(pays == "BEN") |> dplyr::select(annee, solde)
dette <- b |> inner_join(ben_sol, by = "annee") |>
  transmute(annee, dette_ancien_pib = dette_pct_pib, dette_nouveau_pib = round(dette_pct_pib / ratio, 1),
            solde_ancien_pib = solde, solde_nouveau_pib = round(solde / ratio, 1), nouveau_sur_ancien_pib = round(ratio, 3),
            effet_deficit = -solde, effet_croissance_du_pib = lag(dette_pct_pib) * (lag(pib_ancien) / pib_ancien - 1),
            non_explique = dette_pct_pib - lag(dette_pct_pib) - effet_deficit - effet_croissance_du_pib) |>
  filter(annee >= 2019) |> mutate(across(c(effet_deficit, effet_croissance_du_pib, non_explique), \(x) round(ifelse(annee == 2019, NA, x), 3)))
write.csv(dette, file.path(TAB, "10_dette_benin_ancien_nouveau_pib.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print(dette)

# ---------- 3. Sigma-convergence de l'inflation ----------
# On commence en 1998 : la Guinée-Bissau est entrée dans la zone en 1997 avec une inflation très élevée (1996-1997),
# ce qui fausserait la dispersion de la période de départ.
disp <- p |> filter(pays %in% PAYS_UEMOA, annee >= 1998) |> group_by(annee) |>
  summarise(ecart_type_inflation = sd(inflation_weo, na.rm = TRUE), ecart_type_croissance = sd(croissance_weo, na.rm = TRUE),
            inflation_moyenne = mean(inflation_weo, na.rm = TRUE), n = sum(!is.na(inflation_weo)), .groups = "drop")
write.csv(disp, file.path(TAB, "06_dispersion_inflation_croissance.csv"), row.names = FALSE, fileEncoding = "UTF-8")
fit_disp <- lm(ecart_type_inflation ~ annee, data = disp)
ct <- coeftest(fit_disp, vcov = NeweyWest(fit_disp, lag = 2, prewhite = FALSE))
sig <- data.frame(
  mesure = c("Écart type de l'inflation entre les 8 pays, 1998-2009 (moyenne)", "idem, 2010-2024 (moyenne)", "Pente annuelle (points par an)", "p-value de la pente (Newey-West)"),
  valeur = c(round(mean(disp$ecart_type_inflation[disp$annee <= 2009]), 2), round(mean(disp$ecart_type_inflation[disp$annee >= 2010]), 2),
             round(ct["annee", 1], 3), round(ct["annee", 4], 3)))
wt <- t.test(ecart_type_inflation ~ I(annee >= 2010), data = disp)
sig <- rbind(sig, data.frame(mesure = "p-value de la différence entre les deux moyennes (test de Welch)", valeur = round(wt$p.value, 3)))
write.csv(sig, file.path(TAB, "06b_sigma_convergence.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------- 4. Synchronisation des cycles ----------
cycle_pays <- function(code) {
  d <- p |> filter(pays == code, !is.na(croissance_weo), annee >= 1990) |> arrange(annee)   # même point de départ que pour le Bénin
  g <- d$croissance_weo; g[1] <- 0                      # indice de volume reconstruit à partir des taux
  ly <- log(100 * cumprod(1 + g / 100))
  data.frame(pays = code, annee = d$annee, cycle = 100 * as.numeric(hpfilter(ts(ly), freq = 100, type = "lambda")$cycle))
}
cyc <- bind_rows(lapply(c(PAYS_UEMOA, "NGA"), cycle_pays))
write.csv(cyc, file.path(TAB, "07_cycles_pays.csv"), row.names = FALSE, fileEncoding = "UTF-8")
w <- cyc |> pivot_wider(names_from = pays, values_from = cycle)
cor_ic <- function(x, y) { ok <- complete.cases(x, y); n <- sum(ok); r <- cor(x[ok], y[ok]); z <- atanh(r); se <- 1 / sqrt(n - 3)
  c(r = r, bas = tanh(z - 1.96 * se), haut = tanh(z + 1.96 * se), n = n) }
sync <- do.call(rbind, lapply(setdiff(c(PAYS_UEMOA, "NGA"), "BEN"), function(c2) {
  out <- lapply(list(c(1996, 2024), c(1996, 2009), c(2010, 2024)), function(per) {
    s <- w |> filter(annee >= per[1], annee <= per[2]); cor_ic(s$BEN, s[[c2]]) })
  gr <- p |> filter(annee >= 1996, pays %in% c("BEN", c2)) |> dplyr::select(pays, annee, croissance_weo) |> pivot_wider(names_from = pays, values_from = croissance_weo)
  rg <- cor_ic(gr$BEN, gr[[c2]])
  data.frame(partenaire = NOMS[c2], correlation_croissance_1996_2024 = round(rg["r"], 2), correlation_1996_2024 = round(out[[1]]["r"], 2), ic95_bas = round(out[[1]]["bas"], 2), ic95_haut = round(out[[1]]["haut"], 2),
             correlation_1996_2009 = round(out[[2]]["r"], 2), correlation_2010_2024 = round(out[[3]]["r"], 2), n = out[[1]]["n"], row.names = NULL)
}))
write.csv(sync, file.path(TAB, "07b_synchronisation_des_cycles.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------- 5. Inflation du Bénin : partenaires UEMOA et Nigeria ----------
wi <- p |> filter(annee >= 1996, pays %in% c(PAYS_UEMOA, "NGA")) |> dplyr::select(pays, annee, inflation_weo) |>
  pivot_wider(names_from = pays, values_from = inflation_weo)
wi$partenaires <- rowMeans(wi[, setdiff(PAYS_UEMOA, "BEN")], na.rm = TRUE)
d <- wi |> transmute(annee, benin = BEN, partenaires, nigeria = NGA) |> filter(annee >= 1998, !is.na(nigeria))
d$nigeria_l1 <- wi$NGA[match(d$annee - 1, wi$annee)]
m1 <- lm(benin ~ partenaires + nigeria, data = d)
m2 <- lm(benin ~ partenaires + nigeria + nigeria_l1, data = d[!is.na(d$nigeria_l1), ])
mk <- function(m, nom) {
  ct <- coeftest(m, vcov = NeweyWest(m, lag = 2, prewhite = FALSE)); q <- qt(0.975, df.residual(m))   # intervalle cohérent avec l'erreur type Newey-West
  data.frame(modele = nom, variable = rownames(ct), coefficient = round(ct[, 1], 3), erreur_type_NW = round(ct[, 2], 3), pvalue = round(ct[, 4], 3),
             ic95_bas = round(ct[, 1] - q * ct[, 2], 3), ic95_haut = round(ct[, 1] + q * ct[, 2], 3), r2_ajuste = round(summary(m)$adj.r.squared, 2), n = nobs(m), row.names = NULL)
}
m3 <- lm(benin ~ partenaires + nigeria, data = d[d$annee >= 2005, ])
reg <- bind_rows(mk(m1, "A : partenaires et Nigeria, même année"), mk(m2, "B : avec le Nigeria de l'année précédente"),
                 mk(m3, "C : comme A, de 2005 à 2024"))
reg$variable <- c("Constante", "Inflation des partenaires UEMOA", "Inflation du Nigeria", "Constante", "Inflation des partenaires UEMOA", "Inflation du Nigeria", "Inflation du Nigeria, année précédente",
                  "Constante", "Inflation des partenaires UEMOA", "Inflation du Nigeria")
# Régression robuste aux valeurs extrêmes (M-estimateur de Huber) : le signe du Nigeria tient-il ?
rob <- MASS::rlm(benin ~ partenaires + nigeria, data = d)
reg_rob <- data.frame(variable = c("Constante", "Inflation des partenaires UEMOA", "Inflation du Nigeria"),
                      coefficient = round(coef(rob), 3), erreur_type = round(summary(rob)$coefficients[, 2], 3))
write.csv(reg_rob, file.path(TAB, "08d_regression_robuste.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(reg, file.path(TAB, "08_inflation_benin_regression.csv"), row.names = FALSE, fileEncoding = "UTF-8")

diag <- data.frame(
  test = c("Breusch-Godfrey (autocorrélation des résidus, ordre 1), modèle A", "Breusch-Godfrey ordre 1, modèle B", "Breusch-Pagan (variance non constante), modèle A", "Jarque-Bera (normalité des résidus), modèle A"),
  pvalue = round(c(bgtest(m1, order = 1)$p.value, bgtest(m2, order = 1)$p.value, bptest(m1)$p.value, tseries::jarque.bera.test(resid(m1))$p.value), 3))
write.csv(diag, file.path(TAB, "08b_diagnostics_regression.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Le Nigeria précède-t-il le Bénin ? Test de causalité de Granger dans un VAR(1)
dv <- d[, c("benin", "nigeria")]
v <- VAR(dv, p = 1, type = "const")
gr <- data.frame(
  hypothese = c("Le Nigeria cause (au sens de Granger) le Bénin", "Le Bénin cause le Nigeria"),
  pvalue = round(c(causality(v, cause = "nigeria")$Granger$p.value, causality(v, cause = "benin")$Granger$p.value), 3))
write.csv(gr, file.path(TAB, "08c_granger.csv"), row.names = FALSE, fileEncoding = "UTF-8")

cat("\n== Critères par pays ==\n"); print(t1, n = 40)
cat("\n== Bénin, marges ==\n"); print(tail(ben_crit, 8))
cat("\n== Masse critique ==\n"); print(mc, n = 30)
cat("\n== Sigma ==\n"); print(sig)
cat("\n== Synchronisation ==\n"); print(sync)
cat("\n== Régression inflation ==\n"); print(reg); print(reg_rob); print(diag); print(gr)
