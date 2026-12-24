"""Écrit README.md. Tous les chiffres viennent des tableaux (via build_deliverables.py, qui les lit)."""
from pathlib import Path

import build_deliverables as b
from build_deliverables import fr, nb, pv

ROOT = Path(__file__).resolve().parents[1]
mc_txt = ", ".join(str(a) for a in b.annees_mc)
en = lambda x, d=1: fr(x, d).replace(",", ".")

txt = f"""# Depuis 2017, la croissance du Bénin tourne autour de {fr(b.g_apres)} % par an, mais la dette a augmenté plus vite que le PIB nominal

**Données réelles et publiques :** FMI (Perspectives de l'économie mondiale) et Banque mondiale (WDI), huit pays de l'UEMOA et le Nigeria, observé de 1990 à 2024 (depuis 1980 pour l'inflation). Lecteur : une équipe d'économistes (cas fictif). Étude indépendante, sans lien avec une administration réelle.

**La question.** La croissance du Bénin a-t-elle changé de rythme ? Où en est le pays par rapport à sa tendance ? Respecte-t-il les critères de convergence de l'UEMOA, et qu'est-ce qui fait bouger son inflation ?

**Ce que montrent les chiffres.**
- Croissance : {fr(b.g_avant)} % par an de 1990 à 2016, {fr(b.g_apres)} % de 2017 à 2024, avec le FMI comme avec la Banque mondiale. C'est probable sans être certain : le test à date inconnue donne p = {fr(b.supf90, 2)}. Le début est incertain, entre {b.date_bas} et {b.date_haut} selon le calcul : la croissance atteignait déjà {fr(b.g1214)} % en 2012-2014, avant de tomber à {fr(b.g1516)} % en 2015-2016. La rupture « de 1989 » que donne la seule série du FMI est un artefact : les deux sources se contredisent avant 1990.
- Dette : dans les données du FMI, elle passe de {fr(b.dette19, 0)} % à {fr(b.dette24, 0)} % du PIB entre 2019 et 2024. Ces chiffres utilisent l'ancien PIB. En juin 2026, le Bénin a revu la mesure de son PIB (+25,2 % pour 2023 par rapport à l'ancien chiffre officiel, +17 % par rapport au PIB qu'utilise le FMI). Avec le nouveau PIB, notre calcul donne {fr(b.d19, 0)} % puis {fr(b.d24, 0)} %. La hausse reste forte : environ {fr(b.d24 - b.d19, 0)} points.
- Déficit : il dépasse 3 % du PIB de 2015 à 2017, revient à 3 % en 2018, puis à {fr(-b.b19.solde)} % en 2019, l'année visée par le Pacte de convergence. Celui de 2024 est de {fr(-b.b24.solde)} % de l'ancien PIB, soit environ {fr(b.def24n)} % du nouveau. Les règles de l'UEMOA sont suspendues depuis avril 2020 : nous ne disons donc pas si le pays est en faute. Un nouveau pacte a été signé le 22 octobre 2026 par le président de la Conférence des chefs d'État. D'autres signatures étaient attendues.
- Union : de 2015 à 2019, elle n'a réuni les conditions du Pacte qu'en 2019, de justesse (4 États et {fr(b.part_mc)} % du PIB). Le Conseil des ministres de l'UEMOA indique une deuxième fois en 2025, hors de notre période.
- Écart de production : en s'arrêtant à chaque date, mais avec les données corrigées d'aujourd'hui, le filtre HP donne le mauvais signe dans {b.mauvais_signe} % des années ; la révision moyenne est de {fr(b.rev)} point de PIB. L'écart de 2024 est le moins sûr de la série.

![Croissance du PIB réel du Bénin et moyennes par régime](figures/01_croissance_regimes.png)

**Recommandations :**
{chr(10).join(f"{i}. {t} {x}" for i, (t, x) in enumerate(b.RECO, 1))}

**Livrables :** [note d'une page](livrables/Note_diagnostic_macro_Benin_UEMOA.pdf) · [rapport complet](livrables/Rapport_diagnostic_macro_Benin_UEMOA.pdf) · [support de présentation](livrables/Benin_diagnostic_macro_UEMOA.pdf) ([PowerPoint](livrables/Benin_diagnostic_macro_UEMOA.pptx)) · [classeur Excel](livrables/Benin_diagnostic_macro_UEMOA.xlsx) · [journal des vérifications](docs/journal_des_controles.md)

> **In short (English).** Benin's growth averaged {en(b.g_avant)}% in 1990-2016 and {en(b.g_apres)}% in 2017-2024. The change is likely but not certain (p = {en(b.supf90, 2)}). IMF data show public debt rising from {en(b.dette19, 0)}% to {en(b.dette24, 0)}% of GDP between 2019 and 2024. These ratios use the old GDP series. With the GDP series revised in 2026, our estimate is {en(b.d19, 0)}% to {en(b.d24, 0)}%. During the 2015-2019 convergence phase, WAEMU met its joint conditions only in 2019. The rules were suspended in April 2020.

---

## Quelques mots utilisés ici

- **Stationnaire.** Une série dont la moyenne ne dérive pas dans le temps. Le niveau du PIB dérive ; le taux de croissance, non.
- **Rupture.** Un changement de niveau moyen à une date donnée.
- **Écart de production.** La différence entre le PIB réel et sa tendance. Positif : l'économie tourne au-dessus de sa tendance.
- **p-value.** La probabilité d'un résultat au moins aussi marqué si rien n'avait changé. Plus elle est petite, plus on doute que rien n'ait changé. Ici, p = {fr(b.supf90, 2)} veut dire : on rejette « rien n'a changé » au seuil de 10 %, pas à celui de 5 %.
- **Masse critique.** Au moins 4 États de l'UEMOA qui respectent les trois critères et pèsent 65 % du PIB de l'Union.

## 1. Le contexte

Une équipe d'économistes (cas fictif) prépare une note de fin d'année. Elle doit dire si la croissance a changé de rythme, si le pays respecte les critères de l'UEMOA, et ce qui explique l'inflation, avec des chiffres qui résistent à une relecture critique.

## 2. Les questions et la décision éclairée

1. La croissance et l'inflation sont-elles stables autour d'une moyenne ? Y a-t-il eu un changement de régime ?
2. Où en est le PIB par rapport à sa tendance, et peut-on se fier à cette mesure en direct ?
3. Le Bénin et l'Union respectent-ils les critères du Pacte de convergence de 2015 ?
4. Les inflations des huit pays se rapprochent-elles ? Les cycles vont-ils ensemble ? Qu'est-ce qui fait bouger l'inflation du Bénin ?

Ce que cela aide à décider : quoi dire sur la croissance dans la note (« accélération probable », pas « nouveau régime »), quel indicateur budgétaire suivre en priorité, et quelle prudence garder avec un écart de production.

## 3. Les données

| | |
|---|---|
| Sources | [FMI, base DataMapper](https://www.imf.org/external/datamapper) (série principale) ; [Banque mondiale, WDI](https://data.worldbank.org) (contrôle) |
| Licence | Données publiques, libres d'usage en citant la source. Les fichiers ne sont pas copiés dans ce dépôt : `scripts/get_data.py` les télécharge et consigne leur empreinte SHA-256 dans `data/raw/MANIFEST.csv` |
| Période | Observé jusqu'en 2024 ; 2025 est une estimation et 2026 et après des projections du FMI, jamais utilisées dans un calcul. Analyse de la croissance de 1990 à 2024 (35 années) |
| Pays | Bénin, Burkina Faso, Côte d'Ivoire, Guinée-Bissau, Mali, Niger, Sénégal, Togo, plus le Nigeria |
| Une ligne | un pays, une année |
| Ce qui manque | données trimestrielles ou mensuelles ; critères de second rang (masse salariale, pression fiscale) ; taux de change ; dette complète pour certains pays avant 2005 |

## 4. La méthode, et pourquoi

- **Trois tests de stationnarité.** ADF et Phillips-Perron partent de « la série dérive », KPSS de « la série est stable ». Quand ils se contredisent, on le dit au lieu de choisir celui qui arrange.
- **Ruptures de Bai et Perron, avec le critère BIC.** Le nombre de ruptures est choisi par les données, avec trois tests de confirmation (supF, Chow, CUSUM).
- **Deux filtres pour l'écart de production.** Le HP (le plus courant) et Hamilton (2018, qui évite le défaut de fin de série). Un désaccord entre les deux est une information.
- **Règles lues dans le texte.** L'Acte additionnel 01/2015 visait 2019 pour le déficit et la dette. Le verdict sur l'Union ne porte donc que sur 2015 à 2019.
- **Régression avec erreurs de Newey-West et régression robuste.** Avec 27 observations, on évite de croire un seul coefficient.
- **Outils.** R (gratuit), car c'est l'outil des services de statistique, avec Stata et SPSS qui sont payants. Python sert à la mise en page des livrables et à recalculer les chiffres clés comme contrôle.

## 5. Les contrôles de qualité qui changent les chiffres

- **Deux sources qui se contredisent avant 1990.** Sur 1980-1989, la croissance du FMI et celle de la Banque mondiale diffèrent de plus de 1 point dans {int((b.ecart80.ecart_points.abs() > 1).sum())} années sur 10, et jusqu'à {fr(b.ecart80.ecart_points.abs().max())} points. La rupture de 1989 n'existe que dans la série du FMI. L'analyse commence donc en 1990.
- **Une fausse convergence évitée.** Calculée depuis 1996, la dispersion de l'inflation entre les huit pays baissait fortement. C'était un artefact : la Guinée-Bissau, entrée dans la zone en 1997, avait une inflation très élevée. Depuis 1998, il n'y a pas de baisse.
- **Un test qui dépend du nombre de retards.** L'ADF sur la croissance rejette la dérive avec 0 ou 1 retard, pas avec 2 ou plus. C'est un manque de puissance (le Phillips-Perron rejette la dérive) ; le tableau complet est dans le rapport.
- **Un intervalle de confiance cohérent.** Les intervalles de la régression sont calculés avec les erreurs types de Newey-West, comme les p-values.

- **Un PIB mesuré autrement.** Les ratios du FMI utilisent encore l'ancien PIB. On les a aussi calculés avec le PIB revu en 2026, que publie la Banque mondiale.
- **Un déficit trop flatteur en 2021.** Les Perspectives du FMI donnent 2,5 %. Le rapport 2026 du FMI donne {fr(-b.dt.solde_ancien_pib[2021])} % avec les prêts de l'État aux entreprises publiques, ce qui suit la définition de l'UEMOA. C'est ce chiffre qu'on garde.

## 6. Résultats clés

| Résultat | Chiffre | Où |
|---|---|---|
| Croissance moyenne avant et depuis 2017 | {fr(b.g_avant)} % puis {fr(b.g_apres)} % (supF p = {fr(b.supf90, 2)}) | rapport 3.2, `tables/02_regimes_bai_perron.csv` |
| Années de déficit au-dessus du seuil, phase de convergence (2015-2019) | {b.n_regle_dep} sur 5 (2015 à 2017) | rapport 3.4, `tables/04b_benin_marges_criteres.csv` |
| Années où l'Union réunit les conditions du Pacte, 2015-2019 | {len(b.annees_mc)} sur 5 ({mc_txt}, avec {fr(b.part_mc)} % du PIB) | rapport 3.4, `tables/05_masse_critique.csv` |
| Dette du Bénin, 2019 puis 2024 | {fr(b.dette19)} % puis {fr(b.dette24)} % (ancien PIB) ; {fr(b.d19)} % puis {fr(b.d24)} % (nouveau PIB, notre calcul) | rapport 3.4, `tables/10_dette_benin_ancien_nouveau_pib.csv` |
| Accord entre les filtres HP et Hamilton | corrélation {fr(b.acc.correlation, 2)}, même signe {int(b.acc.accord_de_signe_pct)} % | rapport 3.3, `tables/03b_accord_des_filtres.csv` |
| HP arrêté à chaque date : mauvais signe | {b.mauvais_signe} % des années, révision moyenne {fr(b.rev)} point | rapport 3.3, `tables/03d_hp_biais_fin_de_serie.csv` |
| Dispersion de l'inflation, 1998-2009 puis 2010-2024 | {fr(b.sg1)} puis {fr(b.sg2)} point (p = {fr(b.sg_welch, 2)}) | rapport 3.5, `tables/06b_sigma_convergence.csv` |
| Cycle du Bénin et voisins | 8 intervalles sur 8 contiennent zéro | rapport 3.5, `tables/07b_synchronisation_des_cycles.csv` |
| Inflation des partenaires, effet sur le Bénin | {fr(b.rA.coefficient)} (intervalle {fr(b.rA.ic95_bas, 2)} à {fr(b.rA.ic95_haut, 2)}) | rapport 3.6, `tables/08_inflation_benin_regression.csv` |

## 7. Graphiques

Huit figures dans [`figures/`](figures) : croissance par régime, écart de production (deux filtres), HP arrêté à chaque date, solde budgétaire contre le seuil, masse critique, dispersion de l'inflation, synchronisation des cycles, inflation du Bénin et des partenaires. Chaque titre dit le message, les couleurs sont sobres (bleu marine ; rouge seulement pour un vrai problème ; vert pour un vrai point fort).

## 8. Interprétation et recommandations

Voir le haut de cette page et le chapitre 5 du [rapport](livrables/Rapport_diagnostic_macro_Benin_UEMOA.pdf). Les verbes sont des verbes d'association : aucun résultat ici ne dit pourquoi la croissance s'est accélérée.

## 9. Limites

- Environ 35 années par pays : les tests de rupture et de racine unitaire ont peu de puissance. Ne pas rejeter ne veut pas dire que c'est vrai.
- Le solde du Bénin de 2021 à 2024 suit la définition du Pacte. Cette vérification n'a pas été faite pour les sept autres pays.
- Les ratios en nouveau PIB sont nos conversions, pas des chiffres officiels. La hausse de 25,2 % du PIB de 2023 est citée d'après la presse.
- Le test du filtre HP utilise les données corrigées d'aujourd'hui, pas celles publiées à l'époque.
- Le texte du nouveau pacte signé en octobre 2026 n'a pas été lu.
- Les poids de la masse critique sont des PIB en dollars courants, sensibles au taux de change.
- Le coefficient du Nigeria est négatif, instable et non expliqué. Une hypothèse (baisse du naira) n'est pas testée, faute de données de change.
- Les projections du FMI de 2026 et après sont citées comme repère, pas comme résultat.

## 10. Outils

R 4.4 ou plus : `strucchange`, `urca`, `mFilter`, `vars`, `sandwich`, `lmtest`, `MASS`, `ggplot2`, `openxlsx`, `tempdisagg` (installé pour l'étude suivante). Python : `pandas`, `statsmodels` et `pymupdf` pour les contrôles ; Node.js (`pptxgenjs`) pour le PowerPoint ; PowerPoint et Microsoft Edge pour les PDF.

## 11. Relancer l'analyse

```
Rscript scripts/install_packages.R
cd scripts/support && npm install && cd ../..
pip install -r requirements.txt statsmodels
python scripts/run_all.py
```

`run_all.py` télécharge les données, lance les cinq scripts R, nettoie le classeur Excel, construit la note, le rapport et le support, puis écrit `docs/journal_des_controles.md` (vérifications recalculées en Python).

## Carte du dépôt

```
data/raw/        données téléchargées, jamais modifiées, avec MANIFEST.csv (adresse, date, SHA-256)
data/            sources_complementaires.csv : taux de change, nouveau PIB, solde global (sources dans le fichier LISEZMOI)
data/clean/      séries et panel propres (écrits par 01_prepare.R)
scripts/         get_data.py, 01 à 05 en R, fix_xlsx.py, build_deliverables.py, build_readme.py, check_results.py, run_all.py
tables/          un CSV par résultat cité
figures/         huit PNG
livrables/       note, rapport, support (PowerPoint et PDF), classeur Excel
docs/            journal des vérifications
```

Dans le classeur Excel, la feuille « Données brutes » (valeurs telles que publiées) est séparée de la feuille « Données nettoyées » ; les marges de la feuille « Bénin, marges » sont des formules.

## Description GitHub proposée

La croissance du Bénin s'est probablement accélérée depuis 2017, mais la dette a augmenté plus vite que le PIB nominal. Diagnostic statistique en R, données FMI et Banque mondiale.

Topics : `data-analysis`, `r`, `statistics`, `time-series`, `econometrics`, `case-study`, `benin`, `uemoa`.

## Licence

MIT pour le code. Les données restent soumises aux conditions de leurs sources (FMI, Banque mondiale).
"""
(ROOT / "README.md").write_text(nb(txt) if False else txt, encoding="utf-8")
print("README écrit.")
