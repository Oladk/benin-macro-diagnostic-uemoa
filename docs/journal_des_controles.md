# Journal des vérifications

Produit par `scripts/check_results.py`. Les chiffres clés sont recalculés en Python (pandas, statsmodels) à partir des données propres, indépendamment des scripts R. 28 vérifications sur 28 réussies.

| Vérification | Attendu | Obtenu | Résultat |
|---|---|---|---|
| Fichiers bruts : empreinte SHA-256 conforme au manifeste | 14 sur 14 | 14 sur 14 | OK |
| Aucune projection dans les estimations (dernière année utilisée) | 2024 | 2024 (écart de production), 2024 (masse critique) | OK |
| Croissance moyenne 1990-2016 recalculée | 4.42 | 4.42 | OK |
| Croissance moyenne 2017-2024 recalculée | 6.31 | 6.31 | OK |
| Croissance 1990-2024 : corrélation FMI / Banque mondiale | 0,996 | 0.996 | OK |
| Écart de production HP recalculé avec statsmodels (écart maximal, points) | < 0,05 | 0.0000 | OK |
| Bénin, déficit de 3 % ou moins, 2015-2024 (années sur 10) | 2 | 2 | OK |
| Bénin, déficit au-dessus du seuil, phase de convergence 2015-2019 (années sur 5) | 3 | 3 | OK |
| Conditions du Pacte réunies entre 2015 et 2019 | 2019 seulement | 2019 | OK |
| Dette 2019 et 2024 en nouveau PIB, recalculée (%) | 34,2 et 51,1 | 34.2 et 51.1 | OK |
| Hausse de la dette 2019-2024 : déficits, croissance du PIB, non expliqué (points) | 26,6 ; -21,4 ; 14,9 | 26.6 ; -21.4 ; 14.9 | OK |
| Masse critique : nombre d'États aux trois critères recalculé, chaque année | 20 années identiques | 20 années identiques | OK |
| Écart type d'inflation 1998-2009 (moyenne), recalculé | 1,77 | 1.77 | OK |
| Écart type d'inflation 2010-2024 (moyenne), recalculé | 1,47 | 1.47 | OK |
| Régression d'inflation : observations | 27 | 27 | OK |
| Régression d'inflation : coefficient des partenaires | 0,668 | 0.668 | OK |
| Régression d'inflation : coefficient du Nigeria | -0,098 | -0.098 | OK |
| Excel : feuilles « Données brutes » et « Données nettoyées » séparées | présentes | présentes | OK |
| Excel : lignes de la feuille brute = série longue source | 6198 | 6198 | OK |
| Excel : formules vivantes dans « Bénin, marges » | au moins 80 | 80 | OK |
| Note : une seule page | 1 | 1 | OK |
| Rapport : présent, plus de 10 pages | > 10 | 16 | OK |
| Figures : huit fichiers | 8 | 8 | OK |
| Aucun tiret long dans le code, les tableaux et les textes | 0 fichier | 0 fichier(s) [] | OK |
| Aucun adresse e-mail dans le code, les tableaux et les textes | 0 fichier | 0 fichier(s) [] | OK |
| Aucun téléphone dans le code, les tableaux et les textes | 0 fichier | 0 fichier(s) [] | OK |
| PDF : aucun tiret long ni adresse e-mail | 0 | 0 | OK |
| PDF : aucun tiret long ni adresse e-mail | 0 | 0 | OK |
