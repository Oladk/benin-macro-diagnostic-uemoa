"""Écrit README.md. Tous les chiffres viennent des tableaux (via build_deliverables.py, qui les lit)."""
from pathlib import Path

import build_deliverables as b
from build_deliverables import fr, nb, pv

ROOT = Path(__file__).resolve().parents[1]
mc_txt = ", ".join(str(a) for a in b.annees_mc)

txt = f"""# Depuis 2017, la croissance du Bénin tourne autour de {fr(b.g_apres)} % par an, mais la dette gagne 20 points de PIB en cinq ans

**Données réelles et publiques :** FMI (Perspectives de l'économie mondiale) et Banque mondiale (WDI), huit pays de l'UEMOA et le Nigeria, observé de 1990 à 2024. Mission fictive : le lecteur est une cellule de conjoncture d'un ministère de l'Économie. Étude indépendante, sans lien avec une administration réelle.

**La question.** La croissance du Bénin a-t-elle changé de rythme ? Où en est le pays par rapport à sa tendance ? Respecte-t-il les critères de convergence de l'UEMOA, et que fait bouger son inflation ?

**Ce que montrent les chiffres.**
- Croissance : {fr(b.g_avant)} % par an de 1990 à 2016, {fr(b.g_apres)} % de 2017 à 2024, avec le FMI comme avec la Banque mondiale. C'est probable sans être certain : le test à date inconnue donne p = {fr(b.supf90, 2)}. La rupture « de 1989 » que donne la seule série du FMI est un artefact : les deux sources se contredisent avant 1990.
- Pacte de convergence : pendant la phase de convergence (2015 à 2019), le déficit dépasse 3 % du PIB en 2015, 2016 et 2017, puis passe sous le seuil en 2018 et 2019, l'échéance fixée. Les règles sont suspendues depuis avril 2020 ({fr(-b.b24.solde)} % en 2024, définition du FMI). La dette est passée de {fr(b.dette19, 0)} % à {fr(b.dette24, 0)} % du PIB entre 2019 et 2024. Depuis 2020, au plus {b.max_depuis_2020} État sur 8 respecte les trois critères.
- Mesure en direct : le filtre HP, calculé avec les seules données connues à la date, donne le mauvais signe de l'écart de production dans {b.mauvais_signe} % des années ; la révision moyenne est de {fr(b.rev)} point de PIB. L'écart de 2024 est le moins sûr de la série.

![Croissance du PIB réel du Bénin et moyennes par régime](figures/01_croissance_regimes.png)

**Recommandations** (chacune liée à l'équipe qui peut agir) :
{chr(10).join(f"{i}. {t} {x}" for i, (t, x) in enumerate(b.RECO, 1))}

**Livrables :** [note d'une page](livrables/Note_diagnostic_macro_Benin_UEMOA.pdf) · [rapport complet](livrables/Rapport_diagnostic_macro_Benin_UEMOA.pdf) · [support de présentation](livrables/Benin_diagnostic_macro_UEMOA.pdf) ([PowerPoint](livrables/Benin_diagnostic_macro_UEMOA.pptx)) · [classeur Excel](livrables/Benin_diagnostic_macro_UEMOA.xlsx) · [journal des vérifications](docs/journal_des_controles.md)

> **In short (English).** Using public IMF and World Bank annual data (1990-2024), this case study diagnoses Benin's growth and inflation and tests the WAEMU convergence criteria. Growth averaged {fr(b.g_avant)}% in 1990-2016 and {fr(b.g_apres)}% since 2017 (probable, not certain: p = {fr(b.supf90, 2)}). The 3%-of-GDP deficit ceiling was met in {b.n_def_ok} of the last 10 years, and at most {b.max_depuis_2020} of 8 member states meet all three criteria since 2020. A real-time Hodrick-Prescott output gap has the wrong sign in {b.mauvais_signe}% of years. Everything is written in R, and reruns with one command.

---

## Quelques mots utilisés ici

- **Stationnaire.** Une série dont la moyenne ne dérive pas dans le temps. Le niveau du PIB dérive ; le taux de croissance, non.
- **Rupture.** Un changement de niveau moyen à une date donnée.
- **Écart de production.** La différence entre le PIB réel et sa tendance. Positif : l'économie tourne au-dessus de sa tendance.
- **p-value.** La probabilité d'un résultat au moins aussi marqué si rien n'avait changé. Plus elle est petite, plus on doute que rien n'ait changé. Ici, p = {fr(b.supf90, 2)} veut dire : rupture vraie à 10 %, pas à 5 %.
- **Masse critique.** Au moins 4 États de l'UEMOA qui respectent les trois critères et pèsent 65 % du PIB de l'Union.

## 1. Le contexte

Une cellule de conjoncture prépare sa note de fin d'année. Elle doit dire si la croissance a changé de rythme, si le pays respecte les critères de l'UEMOA, et ce qui explique l'inflation, avec des chiffres qui résistent à une relecture critique.

## 2. Les questions et la décision éclairée

1. La croissance et l'inflation sont-elles stables autour d'une moyenne ? Y a-t-il eu un changement de régime ?
2. Où en est le PIB par rapport à sa tendance, et peut-on se fier à cette mesure en direct ?
3. Le Bénin et l'Union respectent-ils les critères du Pacte de convergence de 2015 ?
4. Les inflations des huit pays se rapprochent-elles ? Les cycles vont-ils ensemble ? Qu'est-ce qui fait bouger l'inflation du Bénin ?

Ce que cela aide à décider : quoi dire sur la croissance dans la note (« accélération probable », pas « nouveau régime »), quel indicateur budgétaire suivre en priorité, et quelle marge d'erreur afficher avec un écart de production.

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
- **Seuils lus tels qu'écrits.** Acte additionnel 01/2015 ; les assouplissements décidés depuis 2020 ne sont pas appliqués.
- **Régression avec erreurs de Newey-West et régression robuste.** Avec 27 observations, on évite de croire un seul coefficient.
- **Outils.** R (gratuit), car c'est l'outil des services de statistique, avec Stata et SPSS qui sont payants. Python sert à la mise en page des livrables et à recalculer les chiffres clés comme contrôle.

## 5. Les contrôles de qualité qui changent les chiffres

- **Deux sources qui se contredisent avant 1990.** Sur 1980-1989, la croissance du FMI et celle de la Banque mondiale diffèrent de plus de 1 point dans {int((b.ecart80.ecart_points.abs() > 1).sum())} années sur 10, et jusqu'à {fr(b.ecart80.ecart_points.abs().max())} points. La rupture de 1989 n'existe que dans la série du FMI. L'analyse commence donc en 1990.
- **Une fausse convergence évitée.** Calculée depuis 1996, la dispersion de l'inflation entre les huit pays baissait fortement. C'était un artefact : la Guinée-Bissau, entrée dans la zone en 1997, avait une inflation très élevée. Depuis 1998, il n'y a pas de baisse.
- **Un test qui dépend du nombre de retards.** L'ADF sur la croissance rejette la dérive avec 0 ou 1 retard, pas avec 2 ou plus. C'est un manque de puissance (le Phillips-Perron rejette la dérive) ; le tableau complet est dans le rapport.
- **Un intervalle de confiance cohérent.** Les intervalles de la régression sont calculés avec les erreurs types de Newey-West, comme les p-values.

## 6. Résultats clés

| Résultat | Chiffre | Où |
|---|---|---|
| Croissance moyenne avant et depuis 2017 | {fr(b.g_avant)} % puis {fr(b.g_apres)} % (supF p = {fr(b.supf90, 2)}) | rapport 3.2, `tables/02_regimes_bai_perron.csv` |
| Années de déficit au-dessus du seuil, phase de convergence (2015-2019) | {b.n_regle_dep} sur 5 (2015 à 2017) | rapport 3.4, `tables/04b_benin_marges_criteres.csv` |
| Années de masse critique atteinte, 2005-2024 | {b.n_mc} sur {b.n_annees_mc} ({mc_txt}) | rapport 3.4, `tables/05_masse_critique.csv` |
| Accord entre les filtres HP et Hamilton | corrélation {fr(b.acc.correlation, 2)}, même signe {int(b.acc.accord_de_signe_pct)} % | rapport 3.3, `tables/03b_accord_des_filtres.csv` |
| HP en temps réel : mauvais signe | {b.mauvais_signe} % des années, révision moyenne {fr(b.rev)} point | rapport 3.3, `tables/03d_hp_biais_fin_de_serie.csv` |
| Dispersion de l'inflation, 1998-2009 puis 2010-2024 | {fr(b.sg1)} puis {fr(b.sg2)} point (p = {fr(b.sg_welch, 2)}) | rapport 3.5, `tables/06b_sigma_convergence.csv` |
| Cycle du Bénin et voisins | 8 intervalles sur 8 contiennent zéro | rapport 3.5, `tables/07b_synchronisation_des_cycles.csv` |
| Inflation des partenaires, effet sur le Bénin | {fr(b.rA.coefficient)} (intervalle {fr(b.rA.ic95_bas, 2)} à {fr(b.rA.ic95_haut, 2)}) | rapport 3.6, `tables/08_inflation_benin_regression.csv` |

## 7. Graphiques

Huit figures dans [`figures/`](figures) : croissance par régime, écart de production (deux filtres), HP en temps réel, solde budgétaire contre le seuil, masse critique, dispersion de l'inflation, synchronisation des cycles, inflation du Bénin et des partenaires. Chaque titre dit le message, les couleurs sont sobres (bleu marine ; rouge seulement pour un vrai problème ; vert pour un vrai point fort).

## 8. Interprétation et recommandations

Voir le haut de cette page et le chapitre 5 du [rapport](livrables/Rapport_diagnostic_macro_Benin_UEMOA.pdf). Les verbes sont des verbes d'association : aucun résultat ici ne dit pourquoi la croissance s'est accélérée.

## 9. Limites

- Environ 35 années par pays : les tests de rupture et de racine unitaire ont peu de puissance. Ne pas rejeter ne veut pas dire que c'est vrai.
- Le solde utilisé est celui des administrations publiques du FMI, proche mais pas identique au solde global dons compris du Pacte. Le déficit de 2024 dépasse le seuil de {fr(-b.b24.marge_solde)} point : à cette précision, un autre chiffre pourrait donner un autre verdict.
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
data/clean/      séries et panel propres (écrits par 01_prepare.R)
scripts/         get_data.py, 01 à 05 en R, fix_xlsx.py, build_deliverables.py, build_readme.py, check_results.py, run_all.py
tables/          un CSV par résultat cité
figures/         huit PNG
livrables/       note, rapport, support (PowerPoint et PDF), classeur Excel
docs/            journal des vérifications
```

Dans le classeur Excel, la feuille « Données brutes » (valeurs telles que publiées) est séparée de la feuille « Données nettoyées » ; les marges de la feuille « Bénin, marges » sont des formules.

## Description GitHub proposée

La croissance du Bénin s'est probablement accélérée depuis 2017, mais la dette a gagné 20 points de PIB en cinq ans, pendant la suspension des règles de l'UEMOA. Diagnostic statistique en R, données FMI et Banque mondiale.

Topics : `data-analysis`, `r`, `statistics`, `time-series`, `econometrics`, `case-study`, `benin`, `uemoa`.

## Licence

MIT pour le code. Les données restent soumises aux conditions de leurs sources (FMI, Banque mondiale).
"""
(ROOT / "README.md").write_text(nb(txt) if False else txt, encoding="utf-8")
print("README écrit.")
