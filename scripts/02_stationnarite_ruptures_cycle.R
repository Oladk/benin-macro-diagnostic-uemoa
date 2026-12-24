# Étude 1, partie A : le Bénin, 1980-2024. Trois questions d'un économiste de conjoncture :
#   1. Les séries sont-elles stationnaires ? (tests ADF, PP, KPSS, Zivot-Andrews)
#   2. La croissance et l'inflation ont-elles changé de régime ? (Bai-Perron, Chow, CUSUM)
#   3. Où en est le Bénin par rapport à sa tendance ? (écart de production : filtre HP et filtre de Hamilton)
source("scripts/00_config.R")
suppressPackageStartupMessages({ library(urca); library(tseries); library(strucchange); library(mFilter) })

# Choix de la période : la Banque mondiale et le FMI donnent des taux de croissance très différents pour 1980-1985
# (écarts jusqu'à 8 points) et quasi identiques depuis 1990 (corrélation 0,996). L'analyse principale de la croissance
# et du cycle commence donc en 1990 ; 1980-2024 sert de contrôle de sensibilité (tableau 02e).
DEB <- 1990
FIN <- 2024   # dernière année d'observations ; 2025 est une estimation et 2026 et plus des projections
p   <- read.csv(file.path(CLEAN, "panel_annuel.csv"))
ben <- p |> filter(pays == "BEN", annee <= FIN, annee >= 1980) |> arrange(annee)

g  <- ts(ben$croissance_weo, start = 1980)          # croissance du PIB réel, %
pi <- ts(ben$inflation_weo,  start = 1980)          # inflation (prix à la consommation, moyenne annuelle), %
# Indice du PIB réel, base 100 en 1980, reconstruit avec les taux de croissance (1981 et suivantes)
idx <- ts(100 * cumprod(1 + c(0, ben$croissance_weo[-1]) / 100), start = 1980)
ly  <- log(idx)
g90  <- window(g,  start = DEB)
ly90 <- log(ts(100 * cumprod(1 + c(0, as.numeric(g90)[-1]) / 100), start = DEB))   # indice base 100 en 1990

# ---------- 1. Stationnarité ----------
adf <- function(x, type, lags = 2, sel = "BIC") {
  r <- ur.df(x, type = type, lags = lags, selectlags = sel)
  c(tau = r@teststat[1, 1], vc5 = r@cval[1, "5pct"], lags = r@lags)
}
test_ligne <- function(x, nom, type_adf, type_kpss) {
  # Avec 44 observations, 2 retards au plus, choisis par le critère BIC (4 retards font perdre trop de puissance)
  a <- adf(x, type_adf)
  k <- ur.kpss(x, type = type_kpss, lags = "short")
  pp <- suppressWarnings(pp.test(as.numeric(x)))
  data.frame(
    serie = nom, observations = length(x), spec = type_adf,
    adf_stat = round(a["tau"], 2), adf_vc5 = round(a["vc5"], 2), adf_retards = a["lags"],
    adf_conclusion = ifelse(a["tau"] < a["vc5"], "stationnaire", "racine unitaire non rejetée"),
    pp_pvalue = ifelse(pp$p.value <= 0.01, "< 0,01", sprintf("%.3f", pp$p.value)),
    kpss_stat = round(k@teststat, 2), kpss_vc5 = round(k@cval[1, "5pct"], 3),
    kpss_conclusion = ifelse(k@teststat < k@cval[1, "5pct"], "stationnaire non rejetée", "non stationnaire"),
    row.names = NULL)
}
pi_apres <- ts(window(pi, start = 1996), start = 1996)   # après l'épisode de 1994-1995
g_apres  <- ts(window(g,  start = 1990), start = 1990)   # après le changement de régime de 1989-1990
stat <- bind_rows(
  test_ligne(ly,  "PIB réel (log), niveau",             "trend", "tau"),
  test_ligne(diff(ly), "PIB réel (log), 1re différence", "drift", "mu"),
  test_ligne(g,   "Croissance du PIB réel, 1981-2024",   "drift", "mu"),
  test_ligne(g_apres, "Croissance du PIB réel, 1990-2024", "drift", "mu"),
  test_ligne(pi,  "Inflation, 1980-2024",               "drift", "mu"),
  test_ligne(pi_apres, "Inflation, 1996-2024",          "drift", "mu")
)
write.csv(stat, file.path(TAB, "01_stationnarite.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Sensibilité de l'ADF au nombre de retards (le résultat ne doit pas dépendre d'un choix arbitraire)
sens <- do.call(rbind, lapply(list(list(g, "Croissance 1981-2024", "drift"), list(pi, "Inflation 1980-2024", "drift"),
                                    list(ly, "PIB réel (log)", "trend")), function(z) {
  do.call(rbind, lapply(0:3, function(L) {
    r <- ur.df(z[[1]], type = z[[3]], lags = L)
    data.frame(serie = z[[2]], retards = L, adf_stat = round(r@teststat[1, 1], 2), vc5 = r@cval[1, "5pct"],
               stationnaire_a_5pct = r@teststat[1, 1] < r@cval[1, "5pct"])
  }))
}))
write.csv(sens, file.path(TAB, "01c_adf_sensibilite_retards.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Zivot-Andrews : racine unitaire avec une rupture inconnue, sur le log du PIB
za <- ur.za(as.numeric(ly), model = "both", lag = 2)
za_out <- data.frame(
  statistique = round(za@teststat, 2), vc5 = round(za@cval[2], 2),
  annee_rupture = 1980 + za@bpoint - 1,
  conclusion = ifelse(za@teststat < za@cval[2], "stationnaire avec rupture", "racine unitaire non rejetée"))
write.csv(za_out, file.path(TAB, "01b_zivot_andrews.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------- 2. Ruptures ----------
bp_tab <- function(x, nom, h) {
  y <- as.numeric(x); t <- as.numeric(time(x))
  bp  <- breakpoints(y ~ 1, h = h)
  bic <- as.numeric(summary(bp)$RSS["BIC", ])           # BIC pour 0, 1, 2... ruptures
  m   <- which.min(bic) - 1                              # nombre de ruptures retenu
  fins <- if (m > 0) t[breakpoints(bp, breaks = m)$breakpoints] else numeric()   # dernière année de chaque régime
  bornes <- c(min(t) - 1, fins, max(t))
  out <- do.call(rbind, lapply(seq_len(m + 1), function(i) {
    seg <- y[t > bornes[i] & t <= bornes[i + 1]]
    data.frame(serie = nom, regime = i, debut = min(t[t > bornes[i]]), fin = bornes[i + 1],
               moyenne = round(mean(seg), 2), ecart_type = round(sd(seg), 2), n = length(seg))
  }))
  list(regimes = out, bic = data.frame(serie = nom, nb_ruptures = 0:(length(bic) - 1), BIC = round(bic, 1), retenu = (0:(length(bic) - 1)) == m),
       deux = { fins2 <- t[breakpoints(bp, breaks = 2)$breakpoints]; b2 <- c(min(t) - 1, fins2, max(t))
                do.call(rbind, lapply(1:3, function(i) { seg <- y[t > b2[i] & t <= b2[i + 1]]
                  data.frame(serie = nom, regime = i, debut = min(t[t > b2[i]]), fin = b2[i + 1], moyenne = round(mean(seg), 2), n = length(seg)) })) })
}
bg <- bp_tab(g90, "Croissance du PIB réel, 1990-2024", h = 5)
bi <- bp_tab(pi, "Inflation",              h = 6)
reg <- bind_rows(bg$regimes, bi$regimes)
write.csv(reg, file.path(TAB, "02_regimes_bai_perron.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(bind_rows(bg$bic, bi$bic), file.path(TAB, "02c_bic_nombre_de_ruptures.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(bind_rows(bg$deux, bi$deux), file.path(TAB, "02d_regimes_a_deux_ruptures.csv"), row.names = FALSE, fileEncoding = "UTF-8")

chow <- function(x, nom, annee) {
  y <- as.numeric(x); t <- as.numeric(time(x)); k <- which(t == annee)
  s <- sctest(y ~ 1, type = "Chow", point = k - 1)     # rupture entre annee-1 et annee
  data.frame(serie = nom, rupture_testee = paste("à partir de", annee), statistique_F = round(s$statistic, 2),
             pvalue = round(s$p.value, 3), conclusion = ifelse(s$p.value < 0.05, "rupture", "pas de rupture à 5 %"))
}
chow_tab <- bind_rows(
  chow(g90, "Croissance 1990-2024", 2020),
  chow(pi, "Inflation 1980-2024", 1994), chow(pi, "Inflation 1980-2024", 2020)
)
supf <- function(x, nom, from = 0.15) {
  y <- as.numeric(x); f <- Fstats(y ~ 1, from = from)
  s <- sctest(f, type = "supF")
  data.frame(serie = nom, rupture_testee = "date inconnue (supF)", statistique_F = round(s$statistic, 2),
             pvalue = round(s$p.value, 3), conclusion = ifelse(s$p.value < 0.05, "au moins une rupture", ifelse(s$p.value < 0.10, "rupture à 10 % seulement", "pas de rupture à 5 %")))
}
cus <- function(x, nom) {
  y <- as.numeric(x); s <- sctest(efp(y ~ 1, type = "OLS-CUSUM"))
  data.frame(serie = nom, rupture_testee = "stabilité de la moyenne (CUSUM)", statistique_F = round(s$statistic, 2),
             pvalue = round(s$p.value, 3), conclusion = ifelse(s$p.value < 0.05, "instable", "stable à 5 %"))
}
ruptures <- bind_rows(chow_tab, supf(g90, "Croissance 1990-2024"), supf(g, "Croissance 1981-2024 (FMI)"), supf(pi, "Inflation 1980-2024"),
                      cus(g90, "Croissance 1990-2024"), cus(pi, "Inflation 1980-2024"))
write.csv(ruptures, file.path(TAB, "02b_tests_de_rupture.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Robustesse : la rupture de croissance dépend-elle de la source et de la période ?
wdi <- fromJSON(file.path(RAW, "wdi_NY.GDP.MKTP.KD.ZG.json"))[[2]]
wdi <- data.frame(annee = as.integer(wdi$date), v = as.numeric(wdi$value), pays = wdi$countryiso3code) |>
  filter(pays == "BEN", !is.na(v), annee <= FIN) |> arrange(annee)
rob_ligne <- function(y, an, nom, h) {
  bp <- breakpoints(y ~ 1, h = h); bic <- as.numeric(summary(bp)$RSS["BIC", ]); m <- which.min(bic) - 1
  fins <- if (m > 0) an[breakpoints(bp, breaks = m)$breakpoints] else NA
  b <- c(min(an) - 1, if (m > 0) fins, max(an))
  moy <- paste(sapply(seq_len(m + 1), function(i) sprintf("%.1f %%", mean(y[an > b[i] & an <= b[i + 1]]))), collapse = " puis ")
  data.frame(source_et_periode = nom, observations = length(y), ruptures_retenues_BIC = m,
             derniere_annee_avant_rupture = ifelse(m > 0, paste(fins, collapse = ", "), "aucune"),
             moyennes_par_regime = moy, supF_pvalue = round(sctest(y ~ 1, type = "supF")$p.value, 3))
}
robuste <- bind_rows(
  rob_ligne(as.numeric(window(g, start = 1981)), 1981:FIN, "FMI, 1981-2024", 6),
  rob_ligne(wdi$v[wdi$annee >= 1981], wdi$annee[wdi$annee >= 1981], "Banque mondiale, 1981-2024", 6),
  rob_ligne(wdi$v[wdi$annee >= 1962], wdi$annee[wdi$annee >= 1962], "Banque mondiale, 1962-2024", 6),
  rob_ligne(as.numeric(g90), DEB:FIN, "FMI, 1990-2024", 5),
  rob_ligne(wdi$v[wdi$annee >= DEB], wdi$annee[wdi$annee >= DEB], "Banque mondiale, 1990-2024", 5))
write.csv(robuste, file.path(TAB, "02e_robustesse_source_et_periode.csv"), row.names = FALSE, fileEncoding = "UTF-8")
# Incertitude sur la date de la rupture (intervalle à 95 %, il peut dépasser la fin des données) et test sans l'année 2020
bp1 <- breakpoints(g90 ~ 1, h = 5)
ci <- suppressWarnings(confint(bp1, breaks = 1))$confint
v <- as.numeric(g90); sans20 <- v[(DEB:FIN) != 2020]
write.csv(data.frame(mesure = c("Dernière année avant la rupture, borne basse à 95 %", "idem, estimation", "idem, borne haute à 95 %",
                                "BIC sans rupture", "BIC avec une rupture", "p du test supF sans l'année 2020", "Croissance moyenne 2012-2014", "Croissance moyenne 2015-2016"),
                     valeur = c(DEB - 1 + as.numeric(ci[1, ]), round(as.numeric(summary(bp1)$RSS["BIC", 1:2]), 1),
                                round(sctest(sans20 ~ 1, type = "supF")$p.value, 3), round(mean(v[DEB:FIN %in% 2012:2014]), 1), round(mean(v[DEB:FIN %in% 2015:2016]) + 1e-9, 1))),
          file.path(TAB, "02g_incertitude_date_rupture.csv"), row.names = FALSE, fileEncoding = "UTF-8")
ecart_80 <- wdi |> inner_join(data.frame(annee = 1980:FIN, fmi = as.numeric(g)), by = "annee") |>
  mutate(ecart = v - fmi) |> filter(annee <= 1989)
write.csv(transmute(ecart_80, annee, banque_mondiale = round(v, 1), fmi = round(fmi, 1), ecart_points = round(ecart, 1)),
          file.path(TAB, "02f_ecart_sources_annees_1980.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------- 3. Cycle : filtre HP et filtre de Hamilton ----------
ly <- ly90; FIN0 <- DEB
hp  <- hpfilter(ly, freq = 100, type = "lambda")            # lambda = 100, valeur usuelle pour des données annuelles
cyc_hp <- 100 * as.numeric(hp$cycle)
# Hamilton (2018) : on prévoit le log du PIB dans h = 2 ans avec sa valeur d'aujourd'hui ; le cycle est l'erreur
h <- 2; n <- length(ly)
dfh <- data.frame(y_fut = as.numeric(ly)[(1 + h):n], y_now = as.numeric(ly)[1:(n - h)])
rh <- lm(y_fut ~ y_now, data = dfh)
cyc_h <- rep(NA_real_, n); cyc_h[(1 + h):n] <- 100 * resid(rh)
cyc <- data.frame(annee = DEB:FIN, cycle_hp = cyc_hp, cycle_hamilton = cyc_h, tendance_hp = as.numeric(hp$trend), log_pib = as.numeric(ly))
write.csv(cyc, file.path(TAB, "03_cycle_benin.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Les deux filtres s'accordent-ils ? Corrélation et accord de signe
ok <- complete.cases(cyc)
acc <- data.frame(
  correlation = round(cor(cyc$cycle_hp[ok], cyc$cycle_hamilton[ok]), 2),
  accord_de_signe_pct = round(100 * mean(sign(cyc$cycle_hp[ok]) == sign(cyc$cycle_hamilton[ok])), 0),
  annees_comparees = sum(ok))
write.csv(acc, file.path(TAB, "03b_accord_des_filtres.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Biais de fin de série du filtre HP : l'écart mesuré en temps réel contre l'écart final (échantillon complet)
temps_reel <- do.call(rbind, lapply(2000:FIN, function(T) {
  y <- window(ly, end = T)
  data.frame(annee = T, ecart_temps_reel = 100 * as.numeric(tail(hpfilter(y, freq = 100, type = "lambda")$cycle, 1)),
             ecart_final = cyc_hp[cyc$annee == T])
}))
temps_reel$revision <- temps_reel$ecart_final - temps_reel$ecart_temps_reel
write.csv(temps_reel, file.path(TAB, "03c_hp_temps_reel.csv"), row.names = FALSE, fileEncoding = "UTF-8")

res <- data.frame(
  indicateur = c("Révision absolue moyenne de l'écart HP (points de PIB)", "Part des années où la révision change le signe (%)", "Part du temps où le HP en temps réel donne le bon signe (%)"),
  valeur = c(round(mean(abs(temps_reel$revision)), 2),
             round(100 * mean(sign(temps_reel$ecart_final) != sign(temps_reel$ecart_temps_reel)), 0),
             round(100 * mean(sign(temps_reel$ecart_final) == sign(temps_reel$ecart_temps_reel)), 0)))
write.csv(res, file.path(TAB, "03d_hp_biais_fin_de_serie.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Résumé lisible
cat("\n== Stationnarité ==\n"); print(stat[, c("serie", "adf_stat", "adf_vc5", "adf_conclusion", "pp_pvalue", "kpss_stat", "kpss_vc5", "kpss_conclusion")])
cat("\n== Robustesse ==\n"); print(as.data.frame(robuste)); cat("\n== Zivot-Andrews ==\n"); print(za_out)
cat("\n== Régimes (Bai-Perron) ==\n"); print(reg); print(bind_rows(bg$bic, bi$bic)); print(bind_rows(bg$deux, bi$deux))
cat("\n== Tests de rupture ==\n"); print(ruptures)
cat("\n== Filtres ==\n"); print(acc); print(res)
