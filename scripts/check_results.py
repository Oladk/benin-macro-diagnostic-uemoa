"""Journal des vérifications : recalcule en Python (autre outil que R) les chiffres clés et contrôle les fichiers.

Écrit docs/journal_des_controles.md. Sort avec une erreur si une vérification échoue.
"""
import hashlib
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.filters.hp_filter import hpfilter

ROOT = Path(__file__).resolve().parents[1]
T, RAW, CLEAN, OUT = ROOT / "tables", ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "livrables"
UEMOA = ["BEN", "BFA", "CIV", "GNB", "MLI", "NER", "SEN", "TGO"]
rows = []


def check(nom, attendu, obtenu, ok):
    rows.append((nom, str(attendu), str(obtenu), bool(ok)))


def proche(a, b, tol):
    return abs(float(a) - float(b)) <= tol


# 1. Données brutes : empreintes
man = pd.read_csv(RAW / "MANIFEST.csv")
man["fichier"] = [("weo_" if "FMI" in r.source else "wdi_") + r.indicateur + ".json" for r in man.itertuples()]
bons = sum((RAW / r.fichier).exists() and hashlib.sha256((RAW / r.fichier).read_bytes()).hexdigest() == r.sha256 for r in man.itertuples())
check("Fichiers bruts : empreinte SHA-256 conforme au manifeste", f"{len(man)} sur {len(man)}", f"{bons} sur {len(man)}", bons == len(man))

p = pd.read_csv(CLEAN / "panel_annuel.csv")
ben = p[p.pays == "BEN"].set_index("annee")

# 2. Échantillon d'estimation : jamais de projection
cyc = pd.read_csv(T / "03_cycle_benin.csv")
mc = pd.read_csv(T / "05_masse_critique.csv")
check("Aucune projection dans les estimations (dernière année utilisée)", "2024", f"{cyc.annee.max()} (écart de production), {mc.annee.max()} (masse critique)", cyc.annee.max() == 2024 and mc.annee.max() == 2024)

# 3. Moyennes par régime recalculées
reg = pd.read_csv(T / "02_regimes_bai_perron.csv")
g = reg[reg.serie.str.startswith("Croissance")]
for r in g.itertuples():
    m = ben.loc[r.debut:r.fin, "croissance_weo"].mean()
    check(f"Croissance moyenne {r.debut}-{r.fin} recalculée", f"{r.moyenne:.2f}", f"{m:.2f}", proche(m, r.moyenne, 0.01))

# 4. Accord FMI / Banque mondiale depuis 1990
sub = ben.loc[1990:2024, ["croissance", "croissance_weo"]].dropna()
corr = sub.corr().iloc[0, 1]
check("Croissance 1990-2024 : corrélation FMI / Banque mondiale", "0,996", f"{corr:.3f}", proche(corr, 0.996, 0.001))

# 5. Filtre HP recalculé avec statsmodels (log du PIB, paramètre 100)
d = cyc.dropna(subset=["log_pib"])
cycle, _ = hpfilter(d.log_pib.values, lamb=100)
ecart = np.abs(cycle * 100 - d.cycle_hp.values).max()
check("Écart de production HP recalculé avec statsmodels (écart maximal, points)", "< 0,05", f"{ecart:.4f}", ecart < 0.05)

# 6. Critères : déficit du Bénin 2015-2024
bm = pd.read_csv(T / "04b_benin_marges_criteres.csv")
n_ok = int((bm[bm.annee >= 2015].solde >= -3).sum())
check("Bénin, déficit de 3 % ou moins, 2015-2024 (années sur 10)", "2", str(n_ok), n_ok == 2)
n_dep = int((bm[(bm.annee >= 2015) & (bm.annee <= 2019)].solde < -3).sum())
check("Bénin, déficit au-dessus du seuil, phase de convergence 2015-2019 (années sur 5)", "3", str(n_dep), n_dep == 3)
cr = pd.read_csv(CLEAN / "criteres_uemoa_par_pays_annee.csv")
nb = cr[cr.donnees_completes].groupby("annee").tous_respectes.sum()
m = mc.set_index("annee").etats_3_criteres
ecarts = [a for a in m.index if int(nb.get(a, 0)) != int(m[a])]
v = mc[mc.masse_critique == "oui"]
check("Conditions du Pacte réunies entre 2015 et 2019", "2019 seulement", ", ".join(str(a) for a in v.annee), list(v.annee) == [2019])
co = pd.read_csv(ROOT / "data" / "sources_complementaires.csv").set_index("annee")
ancien = ben.pib_nominal_milliards_usd * co.taux_change_fcfa_par_dollar
conv = ben.dette_pct_pib * ancien / co.pib_nouvelle_base_milliards_fcfa
check("Dette 2019 et 2024 en nouveau PIB, recalculée (%)", "34,2 et 51,1", f"{conv[2019]:.1f} et {conv[2024]:.1f}", proche(conv[2019], 34.2, 0.05) and proche(conv[2024], 51.1, 0.05))
eff = sum(ben.dette_pct_pib[a - 1] * (ancien[a - 1] / ancien[a] - 1) for a in range(2020, 2025))
defi = -bm[(bm.annee >= 2020) & (bm.annee <= 2024)].solde.sum()
res = ben.dette_pct_pib[2024] - ben.dette_pct_pib[2019] - defi - eff
check("Hausse de la dette 2019-2024 : déficits, croissance du PIB, non expliqué (points)", "26,6 ; -21,4 ; 14,9", f"{defi:.1f} ; {eff:.1f} ; {res:.1f}", proche(defi, 26.6, 0.05) and proche(eff, -21.4, 0.05) and proche(res, 14.9, 0.05))
check("Masse critique : nombre d'États aux trois critères recalculé, chaque année", "20 années identiques", f"{len(m) - len(ecarts)} années identiques", not ecarts)

# 7. Dispersion de l'inflation entre les 8 pays
w = p[p.pays.isin(UEMOA)].pivot(index="annee", columns="pays", values="inflation_weo")
sd = w.std(axis=1, ddof=1)
a, b = sd.loc[1998:2009].mean(), sd.loc[2010:2024].mean()
check("Écart type d'inflation 1998-2009 (moyenne), recalculé", "1,77", f"{a:.2f}", proche(a, 1.77, 0.01))
check("Écart type d'inflation 2010-2024 (moyenne), recalculé", "1,47", f"{b:.2f}", proche(b, 1.47, 0.01))

# 8. Régression d'inflation recalculée (moindres carrés ordinaires)
part = w.drop(columns="BEN").mean(axis=1)
nga = p[p.pays == "NGA"].set_index("annee").inflation_weo
df = pd.DataFrame({"y": w["BEN"], "x": part, "n": nga}).loc[1998:2024].dropna()
fit = sm.OLS(df.y, sm.add_constant(df[["x", "n"]])).fit()
check("Régression d'inflation : observations", "27", str(len(df)), len(df) == 27)
check("Régression d'inflation : coefficient des partenaires", "0,668", f"{fit.params['x']:.3f}", proche(fit.params["x"], 0.668, 0.002))
check("Régression d'inflation : coefficient du Nigeria", "-0,098", f"{fit.params['n']:.3f}", proche(fit.params["n"], -0.098, 0.002))

# 9. Classeur Excel
xl = OUT / "Benin_diagnostic_macro_UEMOA.xlsx"
x = pd.ExcelFile(xl)
check("Excel : feuilles « Données brutes » et « Données nettoyées » séparées", "présentes", "présentes" if {"Données brutes", "Données nettoyées"} <= set(x.sheet_names) else "absentes", {"Données brutes", "Données nettoyées"} <= set(x.sheet_names))
lon = pd.read_csv(CLEAN / "series_longues.csv")
brut = x.parse("Données brutes")
check("Excel : lignes de la feuille brute = série longue source", str(len(lon)), str(len(brut)), len(lon) == len(brut))
with zipfile.ZipFile(xl) as z:
    nform = sum(z.read(n).decode("utf-8").count("<f>") for n in z.namelist() if n.startswith("xl/worksheets/sheet"))
check("Excel : formules vivantes dans « Bénin, marges »", "au moins 80", str(nform), nform >= 80)

# 10. Livrables
import pymupdf  # noqa: E402
note = pymupdf.open(OUT / "Note_diagnostic_macro_Benin_UEMOA.pdf")
check("Note : une seule page", "1", str(len(note)), len(note) == 1)
rap = pymupdf.open(OUT / "Rapport_diagnostic_macro_Benin_UEMOA.pdf")
check("Rapport : présent, plus de 10 pages", "> 10", str(len(rap)), len(rap) > 10)
check("Figures : huit fichiers", "8", str(len(list((ROOT / "figures").glob("*.png")))), len(list((ROOT / "figures").glob("*.png"))) == 8)

# 11. Texte : style et confidentialité
interdits = {"tiret long": "\u2014", "adresse e-mail": "@gmail", "téléphone": r"\+229"}
fichiers = [f for f in ROOT.rglob("*") if f.is_file() and f.suffix in {".R", ".py", ".md", ".csv", ".js", ".json"} and "node_modules" not in f.parts
            and "raw" not in f.parts and f.name not in {"check_results.py", "package-lock.json"}]
fichiers += [ROOT / "livrables" / n for n in []]
# Termes à tenir hors du dépôt : liste privée, une expression régulière par ligne, dans un fichier ignoré par git.
# Contrôle silencieux : il ne s'écrit pas dans le journal, il arrête le script si un terme est trouvé.
_liste = ROOT / "scripts" / "interdits_locaux.txt"
if _liste.exists():
    for _motif in [l.strip() for l in _liste.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]:
        _trouves = [f.name for f in fichiers if re.search(_motif, f.read_text(encoding="utf-8", errors="ignore"))]
        if _trouves:
            sys.exit(f"Terme de la liste locale trouvé dans : {_trouves}")
for nom, motif in interdits.items():
    trouves = [f.name for f in fichiers if re.search(motif, f.read_text(encoding="utf-8", errors="ignore"))]
    check(f"Aucun {nom} dans le code, les tableaux et les textes", "0 fichier", f"{len(trouves)} fichier(s) {trouves[:3]}", not trouves)
for pdf in (note, rap):
    txt = "".join(pg.get_text() for pg in pdf)
    check("PDF : aucun tiret long ni adresse e-mail", "0", str(txt.count("\u2014") + txt.count("@")), "\u2014" not in txt and "@" not in txt)

ok = sum(r[3] for r in rows)
md = ["# Journal des vérifications", "",
      f"Produit par `scripts/check_results.py`. Les chiffres clés sont recalculés en Python (pandas, statsmodels) à partir des données propres, indépendamment des scripts R. {ok} vérifications sur {len(rows)} réussies.", "",
      "| Vérification | Attendu | Obtenu | Résultat |", "|---|---|---|---|"]
md += [f"| {n} | {a} | {o} | {'OK' if k else 'ÉCHEC'} |" for n, a, o, k in rows]
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "journal_des_controles.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(f"{ok} vérifications sur {len(rows)} réussies.")
for n, a, o, k in rows:
    if not k:
        print("ÉCHEC :", n, "| attendu", a, "| obtenu", o)
sys.exit(0 if ok == len(rows) else 1)
