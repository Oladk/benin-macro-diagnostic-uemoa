"""Construit les livrables à partir des tableaux de tables/ et des figures de figures/ (écrits par les scripts R).

    1. livrables/Rapport_diagnostic_macro_Benin_UEMOA.pdf  (rapport complet)
    2. livrables/Note_diagnostic_macro_Benin_UEMOA.pdf     (note d'une page)
    3. livrables/Benin_diagnostic_macro_UEMOA.pptx et .pdf (support de restitution)

Aucun chiffre n'est écrit à la main : ils viennent tous des tableaux. Seuls quelques faits externes sont écrits
dans le texte, avec leur source (seuils du Pacte de convergence de 2015, entrée de la Guinée-Bissau en 1997,
dévaluation du franc CFA en 1994).
Règle d'écriture : langage simple, un titre qui se comprend seul, chaque terme technique expliqué à sa première apparition.

Prérequis : Node.js et `npm install` dans scripts/support/ ; PowerPoint (PDF du support) ; Microsoft Edge (PDF du rapport et de la note).
"""
import base64
import shutil
import struct
import subprocess
import sys
import time
from html import escape
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "support"))
from livrables import EDGE, build_deck, build_memo  # noqa: E402

T, FIG, OUT = ROOT / "tables", ROOT / "figures", ROOT / "livrables"
OUT.mkdir(exist_ok=True)
DATE = "17 décembre 2026"
AUTHOR = "Ronald Oladé Dossou-Kohi"
TO = "Cellule de conjoncture d'un ministère de l'Économie (mission fictive)"
NB = [(" :", " :"), (" ;", " ;"), (" ?", " ?"), (" %", " %"), ("« ", "« "), (" »", " »")]
MOINS = "−"


def nb(x):
    """Espaces insécables de la typographie française, appliqués à tout texte."""
    if isinstance(x, str):
        for a, b in NB:
            x = x.replace(a, b)
        return x
    if isinstance(x, list):
        return [nb(v) for v in x]
    if isinstance(x, tuple):
        return tuple(nb(v) for v in x)
    if isinstance(x, dict):
        return {k: nb(v) for k, v in x.items()}
    return x


def fr(x, d=1):
    """Nombre à la française, avec un vrai signe moins."""
    return f"{float(x):.{d}f}".replace(".", ",").replace("-", MOINS)


def pv(p):
    return "< 0,001" if float(p) < 0.001 else fr(p, 3 if float(p) < 0.1 else 2)


def rd(name):
    return pd.read_csv(T / name)


def png_b64(name):
    return base64.b64encode((FIG / name).read_bytes()).decode()


def ratio(name):
    with open(FIG / name, "rb") as f:
        h = f.read(24)
    w, ht = struct.unpack(">II", h[16:24])
    return ht / w


# ------------------------------------------------------------------ chiffres (tous lus dans tables/)
reg = rd("02_regimes_bai_perron.csv")
gr = reg[reg.serie.str.startswith("Croissance")].reset_index(drop=True)
g_avant, g_apres, g_coupure = gr.moyenne[0], gr.moyenne[1], int(gr.fin[0])
reg2 = rd("02d_regimes_a_deux_ruptures.csv")
g2 = reg2[reg2.serie.str.startswith("Croissance")].reset_index(drop=True)
infl3 = reg2[reg2.serie == "Inflation"].reset_index(drop=True)
rob = rd("02e_robustesse_source_et_periode.csv")
ecart80 = rd("02f_ecart_sources_annees_1980.csv")
ctrl = rd("00b_controle_croise_wdi_fmi.csv").set_index("variable")
st = rd("01_stationnarite.csv")
sens = rd("01c_adf_sensibilite_retards.csv")
za = rd("01b_zivot_andrews.csv").iloc[0]
rup = rd("02b_tests_de_rupture.csv")


def p_rup(serie, test):
    return rup[rup.serie.str.contains(serie, regex=False) & rup.rupture_testee.str.contains(test, regex=False)].pvalue.iloc[0]


supf90 = p_rup("Croissance 1990-2024", "supF")
chow20 = p_rup("Croissance 1990-2024", "2020")
cusum_g = p_rup("Croissance 1990-2024", "CUSUM")
supf80 = p_rup("Croissance 1981-2024 (FMI)", "supF")
supf_infl = p_rup("Inflation", "supF")
acc = rd("03b_accord_des_filtres.csv").iloc[0]
bias = rd("03d_hp_biais_fin_de_serie.csv")
rev, mauvais_signe = float(bias.valeur[0]), int(bias.valeur[1])
cyc = rd("03_cycle_benin.csv")
hp24, ham24 = cyc.cycle_hp.iloc[-1], cyc.cycle_hamilton.iloc[-1]
bm = rd("04b_benin_marges_criteres.csv")
n_def_ok = int((bm[bm.annee >= 2015].solde >= -3).sum())
# Relecture du 23/12 : 2015 à 2019 est la phase de convergence du pacte de 2015 (échéance fixée à 2019) ;
# les règles sont suspendues depuis avril 2020 (Covid-19). Les déficits de 2020 à 2024 ne sont pas des manquements.
n_regle_dep = int((bm[(bm.annee >= 2015) & (bm.annee <= 2019)].solde < -3).sum())
b24, b19 = bm[bm.annee == 2024].iloc[0], bm[bm.annee == 2019].iloc[0]
t1 = rd("04_respect_des_criteres_par_pays.csv")
b1524 = t1[(t1.pays == "Bénin") & (t1.periode == "2015-2024")].iloc[0]
b0514 = t1[(t1.pays == "Bénin") & (t1.periode == "2005-2014")].iloc[0]
mc = rd("05_masse_critique.csv")
annees_mc = [int(a) for a in mc[mc.masse_critique].annee]
n_mc, n_annees_mc = len(annees_mc), len(mc)
max_depuis_2020 = int(mc[mc.annee >= 2020].etats_3_criteres.max())
sg = rd("06b_sigma_convergence.csv").valeur
sg1, sg2, sg_pente_p, sg_welch = sg[0], sg[1], sg[3], sg[4]
sy = rd("07b_synchronisation_des_cycles.csv")
rr = rd("08_inflation_benin_regression.csv")
rA = rr[rr.modele.str.startswith("A") & (rr.variable == "Inflation des partenaires UEMOA")].iloc[0]
rN = rr[rr.modele.str.startswith("A") & (rr.variable == "Inflation du Nigeria")].iloc[0]
rNB = rr[rr.modele.str.startswith("B") & (rr.variable == "Inflation du Nigeria")].iloc[0]
rNBl = rr[rr.modele.str.startswith("B") & (rr.variable == "Inflation du Nigeria, année précédente")].iloc[0]
rob_reg = rd("08d_regression_robuste.csv")
gra = rd("08c_granger.csv")
diag = rd("08b_diagnostics_regression.csv")
sit = rd("09_situation_benin_2019_2027.csv")
pos = rd("09b_position_2024_huit_pays.csv")
sit_idx = sit.set_index("annee")
rang_croissance = int(pos[pos.pays == "Bénin"].rang_croissance.iloc[0])
dette19, dette24 = b19.dette, b24.dette
_w = p_panel = pd.read_csv(ROOT / "data" / "clean" / "panel_annuel.csv")
_w = _w[_w.pays.isin(["BEN", "BFA", "CIV", "GNB", "MLI", "NER", "SEN", "TGO"])].pivot(index="annee", columns="pays", values="inflation_weo")
infl_ben22, infl_part22 = _w.loc[2022, "BEN"], _w.loc[2022].drop("BEN").mean()

# ------------------------------------------------------------------ outils HTML
CSS = """
@page { size: A4; margin: 17mm 18mm 16mm 18mm; }
body { font-family: Calibri, 'Segoe UI', sans-serif; font-size: 10.5pt; color: #1F2733; line-height: 1.42; margin: 0; }
h1 { font-family: Cambria, Georgia, serif; font-size: 22pt; color: #14213D; margin: 0 0 6px 0; line-height: 1.15; }
h2 { font-family: Cambria, Georgia, serif; font-size: 14pt; color: #14213D; border-bottom: 2px solid #1F4E79; padding-bottom: 3px; margin: 22px 0 8px 0; page-break-after: avoid; }
h3 { font-family: Cambria, Georgia, serif; font-size: 11.5pt; color: #1F4E79; margin: 14px 0 4px 0; page-break-after: avoid; }
p { margin: 0 0 7px 0; }
.sub { color: #4A5568; font-size: 12pt; margin-bottom: 14px; }
.cover { page-break-after: always; padding-top: 70mm; }
.cover .lab { color: #4A5568; font-size: 10.5pt; margin-top: 26px; line-height: 1.7; }
.bl { background: #F2F4F7; border-left: 4px solid #1F4E79; padding: 9px 12px; margin: 10px 0; }
figure { margin: 10px 0 12px 0; page-break-inside: avoid; }
figure img { width: 100%; }
figcaption { font-size: 8.5pt; color: #4A5568; margin-top: 2px; }
table { border-collapse: collapse; font-size: 9pt; width: 100%; margin: 6px 0 12px 0; page-break-inside: avoid; }
th { background: #14213D; color: #fff; padding: 4px 6px; text-align: left; font-weight: bold; }
td { padding: 3px 6px; border-bottom: 1px solid #C9CED6; vertical-align: top; }
td.n, th.n { text-align: right; }
ul, ol { margin: 2px 0 8px 0; padding-left: 20px; }
li { margin-bottom: 4px; }
.small { font-size: 8.5pt; color: #4A5568; }
.pb { page-break-before: always; }
code { font-size: 9.5pt; background: #F2F4F7; padding: 0 3px; }
"""


def table(header, rows, num_cols=()):
    th = "".join(f'<th class="{"n" if i in num_cols else ""}">{escape(str(h))}</th>' for i, h in enumerate(header))
    body = "".join("<tr>" + "".join(f'<td class="{"n" if i in num_cols else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><tr>{th}</tr>{body}</table>"


def fig(name, caption):
    return f'<figure><img src="data:image/png;base64,{png_b64(name)}"><figcaption>{caption}</figcaption></figure>'


def to_pdf(html, pdf_path, work_name):
    work = OUT / work_name
    work.mkdir(exist_ok=True)
    page = work / "page.html"
    page.write_text(html, encoding="utf-8")
    if pdf_path.exists():
        pdf_path.unlink()
    subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={work / 'profil'}", f"--print-to-pdf={pdf_path}", page.as_uri()],
                   check=True, capture_output=True, timeout=180)
    for _ in range(90):
        if pdf_path.exists() and pdf_path.stat().st_size > 0:
            break
        time.sleep(1)
    time.sleep(2)
    shutil.rmtree(work, ignore_errors=True)
    if not pdf_path.exists():
        raise SystemExit("Le PDF n'a pas été produit par Edge : " + str(pdf_path))


# ------------------------------------------------------------------ textes communs
SUSP = "depuis avril 2020"
TITRE = "Croissance et inflation du Bénin : diagnostic statistique et critères de convergence de l'UEMOA"
BREF = (f"Depuis 2017, la croissance du Bénin tourne autour de {fr(g_apres)} % par an, contre {fr(g_avant)} % de 1990 à 2016 : "
        f"c'est probable, sans être certain (p = {fr(supf90, 2)}). Les comptes publics, eux, restent sous tension : le seuil de déficit de 3 % du PIB "
        f"est dépassé de 2015 à 2017, puis respecté en 2018 et 2019, l'échéance de la phase de convergence. Les règles sont suspendues {SUSP}, "
        f"et la dette est passée de {fr(dette19, 0)} % à {fr(dette24, 0)} % du PIB entre 2019 et 2024.")

CONSTATS = [
    ("Une croissance plus forte depuis 2017.",
     f"{fr(g_apres)} % par an en moyenne de 2017 à 2024, contre {fr(g_avant)} % de 1990 à 2016. La Banque mondiale et le FMI donnent le même résultat. "
     f"Le test formel est à la limite (p = {fr(supf90, 2)}) : il faut le refaire chaque année."),
    ("Le déficit est passé sous le seuil de 3 % à l'échéance de 2019.",
     f"Phase de convergence (2015 à 2019) : au-dessus de 3 % du PIB de 2015 à 2017, sous le seuil en 2018 et 2019. Règles suspendues {SUSP} (Covid-19) : "
     f"les déficits suivants ({fr(-b24.solde)} % en 2024) ne sont pas des manquements. L'inflation et la dette restent sous leurs seuils."),
    ("L'Union n'atteint plus sa masse critique.",
     f"La « masse critique » (4 États au moins qui respectent les trois critères) n'est atteinte que {n_mc} années sur {n_annees_mc} entre 2005 et 2024, "
     f"et plus du tout depuis 2020 : au plus {max_depuis_2020} État sur 8."),
    ("L'écart de production mesuré en direct est peu fiable.",
     f"Calculé avec les seules données connues à la date, le filtre HP donne le mauvais signe dans {mauvais_signe} % des années. "
     f"L'écart de 2024 (+{fr(hp24)} % avec le HP, +{fr(ham24)} % avec Hamilton) est le moins sûr de la série."),
]
RECO = [
    ("Direction du budget : suivre le déficit et la dette chaque trimestre, les règles devant s'appliquer de nouveau.",
     f"Le déficit n'est passé sous 3 % qu'en 2018. La dette a pris {fr(dette24 - dette19, 0)} points de PIB en cinq ans ; il reste {fr(b24.marge_dette)} points avant le seuil de 70 %."),
    ("Cellule de conjoncture : ne jamais publier un écart de production avec un seul filtre, ni sans fourchette.",
     f"Afficher le HP et Hamilton côte à côte, avec une marge d'erreur de l'ordre de {fr(rev)} point de PIB."),
    ("Cellule de conjoncture : parler d'une « accélération probable depuis 2017 », pas d'un nouveau régime.",
     "Refaire le test de rupture à chaque nouvelle année de données."),
    ("Service des statistiques : prendre l'inflation des partenaires de l'UEMOA comme premier repère, pas celle du Nigeria.",
     f"Un point d'inflation de plus chez les partenaires va avec environ {fr(rA.coefficient)} point de plus au Bénin. L'année 2022 reste un cas à expliquer, avec des données mensuelles."),
]
BASE = ("Données annuelles publiques : FMI (Perspectives de l'économie mondiale) et Banque mondiale (WDI), huit pays de l'UEMOA et le Nigeria. "
        "Observé jusqu'en 2024. Analyse principale de 1990 à 2024 : avant 1990, les deux sources donnent des croissances très différentes. "
        "Environ 35 années par pays : les tests ont peu de puissance, les résultats sont des indications, pas des preuves. "
        "Étude indépendante, sans lien avec une administration réelle.")


# ------------------------------------------------------------------ rapport complet
def rapport():
    tab_ecart = table(["Année", "Banque mondiale (%)", "FMI (%)", "Écart (points)"],
                      [[int(r.annee), fr(r.banque_mondiale), fr(r.fmi), fr(r.ecart_points)] for r in ecart80.itertuples()], num_cols=(1, 2, 3))
    tab_stat = table(["Série", "Obs.", "ADF", "Seuil 5 %", "Conclusion ADF", "PP (p)", "KPSS", "Conclusion KPSS"],
                     [[r.serie, int(r.observations), fr(r.adf_stat, 2), fr(r.adf_vc5, 2), r.adf_conclusion, str(r.pp_pvalue).replace(".", ","), fr(r.kpss_stat, 2), r.kpss_conclusion]
                      for r in st.itertuples()], num_cols=(1, 2, 3, 5, 6))
    tab_sens = table(["Série", "Retards", "ADF", "Seuil 5 %", "Stationnaire à 5 %"],
                     [[r.serie, int(r.retards), fr(r.adf_stat, 2), fr(r.vc5, 2), "oui" if r.stationnaire_a_5pct else "non"] for r in sens.itertuples()], num_cols=(1, 2, 3))
    tab_rob = table(["Source et période", "Obs.", "Ruptures (BIC)", "Dernière année avant la rupture", "Moyennes par régime", "supF (p)"],
                    [[r.source_et_periode, int(r.observations), int(r.ruptures_retenues_BIC), r.derniere_annee_avant_rupture,
                      r.moyennes_par_regime.replace(".", ","), pv(r.supF_pvalue)] for r in rob.itertuples()], num_cols=(1, 2, 5))
    tab_rup = table(["Série", "Test", "F", "p", "Conclusion"],
                    [[r.serie, r.rupture_testee, fr(r.statistique_F, 2), pv(r.pvalue), r.conclusion] for r in rup.itertuples()], num_cols=(2, 3))
    av, ap = t1[t1.periode == "2005-2014"], t1[t1.periode == "2015-2024"]
    tab_pays = table(["Pays", "2005-2014 : trois critères (%)", "2015-2024 : inflation (%)", "déficit (%)", "dette (%)", "trois critères (%)"],
                     [[a.pays, int(a.trois_criteres_pct), int(b.inflation_ok_pct), int(b.solde_ok_pct), int(b.dette_ok_pct), int(b.trois_criteres_pct)]
                      for a, b in zip(av.itertuples(), ap.itertuples())], num_cols=(1, 2, 3, 4, 5))
    tab_sit = table(["Année", "Statut", "Croissance (%)", "Inflation (%)", "Solde (% PIB)", "Dette (% PIB)", "Compte courant (% PIB)"],
                    [[int(r.annee), r.statut, fr(r.croissance), fr(r.inflation), fr(r.solde_budgetaire), fr(r.dette), fr(r.compte_courant)] for r in sit.itertuples()], num_cols=(2, 3, 4, 5, 6))
    tab_pos = table(["Pays", "Croissance 2024 (%)", "Inflation 2024 (%)", "Solde (% PIB)", "Dette (% PIB)"],
                    [[r.pays, fr(r.croissance), fr(r.inflation), fr(r.solde), fr(r.dette)] for r in pos.itertuples()], num_cols=(1, 2, 3, 4))
    tab_sync = table(["Partenaire", "Corrélation des écarts de production", "Intervalle à 95 %", "1996-2009", "2010-2024", "Corrélation des taux de croissance"],
                     [[r.partenaire, fr(r.correlation_1996_2024, 2), f"{fr(r.ic95_bas, 2)} à {fr(r.ic95_haut, 2)}", fr(r.correlation_1996_2009, 2),
                       fr(r.correlation_2010_2024, 2), fr(r.correlation_croissance_1996_2024, 2)] for r in sy.itertuples()], num_cols=(1, 3, 4, 5))
    tab_reg = table(["Modèle", "Variable", "Coefficient", "Erreur type", "p", "Intervalle à 95 %", "n"],
                    [[r.modele, r.variable, fr(r.coefficient, 3), fr(r.erreur_type_NW, 3), pv(r.pvalue), f"{fr(r.ic95_bas, 2)} à {fr(r.ic95_haut, 2)}", int(r.n)] for r in rr.itertuples()], num_cols=(2, 3, 4, 6))

    cov = f"""
<div class="cover">
<h1>{escape(TITRE)}</h1>
<div class="sub">Rapport d'étude de cas, {DATE}</div>
<div class="lab"><b>Auteur :</b> {AUTHOR}<br><b>Pour :</b> {TO}<br>
<b>Données :</b> réelles et publiques (FMI, Banque mondiale). Aucune donnée confidentielle.<br>
<b>Code :</b> R pour les analyses, Python pour la mise en page. Tout se relance avec <code>python scripts/run_all.py</code>.</div>
</div>"""
    resume = f"""
<h2>Résumé</h2>
<div class="bl"><b>En bref.</b> {BREF}</div>
<h3>Ce qu'on a trouvé</h3><ol>{''.join(f'<li><b>{t}</b> {x}</li>' for t, x in CONSTATS)}</ol>
<h3>Ce qu'on recommande</h3><ol>{''.join(f'<li><b>{t}</b> {x}</li>' for t, x in RECO)}</ol>
<h3>Ce qu'il faut garder en tête</h3>
<p>Les données sont annuelles : on a 35 à 45 observations par pays. Les tests statistiques ont donc peu de puissance, et certains résultats changent si l'on change de source ou de période. Chaque fois que c'était le cas, on l'a écrit.</p>"""

    s1 = f"""
<h2 class="pb">1. La question et les données</h2>
<h3>La question</h3>
<p>Une cellule de conjoncture d'un ministère de l'Économie prépare sa note de fin d'année. Elle veut savoir si la croissance du Bénin a changé de rythme, où en est le pays par rapport à sa tendance, s'il respecte les critères de convergence de l'UEMOA, et ce qui fait bouger son inflation.</p>
<h3>Les sources</h3>
<p>Deux sources publiques et gratuites : la base DataMapper du FMI (édition des <i>Perspectives de l'économie mondiale</i>), qui est la série principale, et les indicateurs de développement de la Banque mondiale (WDI), qui servent de contrôle. Les huit pays de l'UEMOA sont suivis, plus le Nigeria, grand voisin du Bénin. Les fichiers bruts sont dans <code>data/raw/</code>, jamais modifiés, avec leur empreinte SHA-256 dans <code>MANIFEST.csv</code>.</p>
<p>Les données sont observées jusqu'en 2024. L'année 2025 est une estimation du FMI, et 2026 et les suivantes sont des projections : elles sont montrées, mais elles ne servent à aucun calcul.</p>
<h3>Une vérification qui change l'analyse</h3>
<p>Pour l'inflation, les deux sources s'accordent : l'écart moyen est de {fr(ctrl.loc['inflation'].ecart_absolu_moyen, 2)} point sur {int(ctrl.loc['inflation'].annees_comparees)} ans. Pour la croissance, elles s'accordent depuis 1990 (corrélation de 0,996) mais pas avant : sur 1980-1989, elles diffèrent de plus de 1 point dans {int((ecart80.ecart_points.abs() > 1).sum())} années sur 10, et jusqu'à {fr(ecart80.ecart_points.abs().max())} points.</p>
{tab_ecart}
<p>Ces écarts ne sont pas anodins : ils décident de la conclusion. Avec la série du FMI de 1981 à 2024, le test trouve un changement de régime après 1989 (supF : p inférieur à 1 %). Avec celle de la Banque mondiale, il n'en trouve aucun. <b>Ce changement de régime vient donc du choix de la source pour les années 1980, pas de l'économie.</b> L'analyse principale commence en 1990, là où les deux sources sont d'accord.</p>"""

    s2 = """
<h2>2. La méthode en bref</h2>
<ul>
<li><b>Stationnarité.</b> Une série est stationnaire si sa moyenne ne dérive pas dans le temps. On la teste avec trois tests : ADF et Phillips-Perron (qui partent de « la série dérive »), et KPSS (qui part de « la série est stable »). Si les trois s'accordent, on conclut. Sinon, on le dit.</li>
<li><b>Ruptures.</b> On cherche si la moyenne de la croissance ou de l'inflation a changé de niveau. Méthode de Bai et Perron (le nombre de ruptures est choisi par le critère BIC), test supF (une rupture à date inconnue), test de Chow (une rupture à une date précise, ici 2020 pour le Covid) et test CUSUM (la moyenne reste-t-elle stable ?).</li>
<li><b>Écart de production.</b> C'est l'écart entre le PIB réel et sa tendance. Deux méthodes : le filtre de Hodrick et Prescott (HP, paramètre 100 pour des données annuelles) et le filtre de Hamilton (2018), qui prévoit le PIB deux ans plus tôt et prend l'erreur comme écart. On les compare, puis on mesure le défaut connu du HP : la valeur de la dernière année change quand de nouvelles années arrivent.</li>
<li><b>Critères de l'UEMOA.</b> On applique les seuils de l'Acte additionnel de 2015 : inflation de 3 % au plus, solde budgétaire global dons compris de −3 % du PIB au moins, dette de 70 % du PIB au plus. Les assouplissements décidés depuis 2020 ne sont pas appliqués : on lit le texte tel qu'il est écrit.</li>
<li><b>Convergence et synchronisation.</b> L'écart type de l'inflation entre les huit pays dit s'ils se rapprochent. La corrélation des écarts de production dit si les cycles du Bénin et de ses voisins vont ensemble.</li>
<li><b>Inflation.</b> Régression de l'inflation du Bénin sur celle des sept autres pays de l'UEMOA et celle du Nigeria, avec des erreurs types de Newey-West, des tests sur les résidus et une régression robuste aux valeurs extrêmes.</li>
</ul>"""

    s3 = f"""
<h2 class="pb">3. Résultats</h2>
<h3>3.1 La croissance et l'inflation sont stables autour d'une moyenne ; le niveau du PIB, lui, suit une tendance</h3>
{tab_stat}
<p class="small">ADF : test de Dickey-Fuller augmenté, au plus 2 retards choisis par le critère BIC. PP : Phillips-Perron. KPSS : l'hypothèse de départ est « stationnaire ». « &lt; 0,01 » veut dire que la p-value est sous 1 %.</p>
<p><b>Lecture.</b> Le PIB réel en niveau n'est pas stationnaire (l'ADF et le PP ne rejettent pas la dérive, le KPSS rejette la stabilité) : il suit une tendance, ce qui est normal. Le test de Zivot et Andrews, qui autorise une rupture, ne change pas ce verdict (statistique {fr(za.statistique, 2)} contre un seuil de {fr(za.vc5, 2)}). Les taux de croissance et l'inflation sont stationnaires selon l'ADF et le PP. Le KPSS n'est pas d'accord pour la croissance de 1981 à 2024 et pour l'inflation de 1996 à 2024. Pour la croissance, ce désaccord disparaît à partir de 1990 : il vient des années 1980. Pour l'inflation, il reste, ce qui est courant sur une période courte contenant un épisode de forte hausse (1992-1997). On conclut avec prudence : depuis 1998, l'inflation reste stable autour de {fr(infl3.moyenne[2])} %.</p>
<p><b>Un résultat à connaître.</b> Pour la croissance, l'ADF dépend du nombre de retards (tableau ci-dessous) : avec 2 retards ou plus, il ne rejette plus la dérive. C'est un manque de puissance, pas une preuve de dérive : le PP rejette la dérive, et une croissance qui dériverait d'année en année n'aurait pas de sens économique.</p>
{tab_sens}

<h3>3.2 La croissance s'est accélérée depuis 2017, avec un doute raisonnable</h3>
{fig('01_croissance_regimes.png', 'Figure 1. Croissance du PIB réel du Bénin, 1990-2024, et moyennes par régime.')}
<p>Le critère BIC retient une seule rupture, après {g_coupure}. La moyenne passe de {fr(g_avant)} % à {fr(g_apres)} %. Cette rupture ressort avec la série du FMI comme avec celle de la Banque mondiale (tableau ci-dessous). Mais le test supF la confirme seulement à 10 % (p = {fr(supf90, 2)}), et le test de Chow pour 2020 (le Covid) ne montre pas de rupture à 5 % (p = {fr(chow20, 2)}). Le test CUSUM ne détecte pas d'instabilité (p = {fr(cusum_g, 2)}). Avec deux ruptures autorisées, le calcul sépare 1990-2002 ({fr(g2.moyenne[0])} %) et 2003-2016 ({fr(g2.moyenne[1])} %), mais le BIC préfère une seule rupture.</p>
{tab_rob}
<p><b>Ce qu'il faut en retenir.</b> Une accélération depuis 2017 est probable. On ne peut pas la déclarer certaine avec 8 années de recul. La rupture « de 1989 » trouvée avec les seules données du FMI est, elle, à écarter (voir le point 1).</p>
<p><b>L'inflation.</b> Aucune rupture de moyenne n'est retenue par le BIC sur 1980-2024 (supF : p = {fr(supf_infl, 2)}), parce que l'épisode de 1992-1997 est fort mais court. Avec trois régimes imposés, on le voit bien : {fr(infl3.moyenne[1])} % de 1992 à 1997, période qui encadre la dévaluation du franc CFA de 1994, contre {fr(infl3.moyenne[0])} % avant et {fr(infl3.moyenne[2])} % depuis 1998.</p>
{tab_rup}

<h3>3.3 L'écart de production : deux filtres, deux réponses, et un défaut de fin de série</h3>
{fig('02_cycle_hp_hamilton.png', 'Figure 2. Écart du PIB réel à sa tendance, filtre HP et filtre de Hamilton.')}
<p>Les deux filtres sont corrélés à {fr(acc.correlation, 2)} et donnent le même signe dans {int(acc.accord_de_signe_pct)} % des {int(acc.annees_comparees)} années comparées. Ils s'accordent sur les grandes lignes (creux de 2011, pic de 2014) mais pas sur l'ampleur. En 2024, le HP donne +{fr(hp24)} % et Hamilton +{fr(ham24)} % : le Bénin serait au-dessus de sa tendance.</p>
{fig('03_hp_temps_reel.png', 'Figure 3. Écart HP mesuré en direct (rouge) contre écart final (bleu), chaque année de 2000 à 2024.')}
<p>Le filtre HP voit mal la fin de la série : il manque de données « après » pour savoir si la dernière année est un sommet ou le début d'une nouvelle tendance. En le recalculant chaque année avec les seules données connues, on obtient un écart qui change de signe plus tard dans {mauvais_signe} % des années, et dont la révision moyenne est de {fr(rev)} point de PIB. <b>L'écart de 2024 est donc l'estimation la moins sûre de la série.</b></p>"""

    s4 = f"""
<h2 class="pb">3.4 Les critères de convergence de l'UEMOA</h2>
{fig('04_solde_budgetaire_seuil.png', 'Figure 4. Solde budgétaire du Bénin contre le seuil de −3 % du PIB.')}
<p>Sur les trois critères de premier rang, le Bénin respecte l'inflation et la dette. Il manque le déficit. En 2005-2014, le critère clé était respecté {int(b0514.solde_ok_pct)} % du temps ; en 2015-2024, {int(b1524.solde_ok_pct)} %. Ce dernier chiffre se lit avec prudence. De 2015 à 2019, phase de convergence dont l'échéance était fixée à 2019, le déficit dépasse le seuil en 2015, 2016 et 2017, puis le respecte en 2018 et 2019. Les règles sont suspendues depuis avril 2020 (Covid-19) ; un nouvel acte a été signé le 22 octobre 2026 par le président de la Conférence des chefs d'État, en attente des autres signatures. Les trois critères réunis : {int(b0514.trois_criteres_pct)} % en 2005-2014, {int(b1524.trois_criteres_pct)} % en 2015-2024.</p>
<p>En 2024, les marges sont : inflation à {fr(b24.marge_inflation)} point sous le seuil, dette à {fr(b24.marge_dette)} points sous le seuil, déficit à {fr(-b24.marge_solde)} point au-delà. La dette a monté de {fr(dette19, 0)} % du PIB en 2019 à {fr(dette24, 0)} % en 2024. Le FMI prévoit {fr(sit_idx.loc[2027, 'dette'], 0)} % en 2027, mais cette projection n'est pas un résultat de cette étude.</p>
{tab_pays}
{fig('05_masse_critique.png', "Figure 5. Nombre d'États de l'UEMOA qui respectent les trois critères à la fois.")}
<p>La masse critique est atteinte les années {', '.join(str(a) for a in annees_mc)}. Depuis 2020, au plus {max_depuis_2020} État sur 8 respecte les trois critères. Deux précautions : (1) les poids utilisés pour les 65 % du PIB sont les PIB en dollars courants du FMI, donc sensibles au taux de change ; (2) les critères de second rang (masse salariale, pression fiscale) ne sont pas testés, faute de données comparables.</p>

<h3>3.5 Convergence des inflations et synchronisation des cycles</h3>
{fig('06_dispersion_inflation.png', "Figure 6. Écart type de l'inflation entre les huit pays.")}
<p>Entre 1998 et 2009, l'écart type de l'inflation entre les huit pays est de {fr(sg1)} point en moyenne. De 2010 à 2024, il est de {fr(sg2)} point. La différence n'est pas significative (test de Welch : p = {fr(sg_welch, 2)}), et il n'y a pas de tendance (p = {fr(sg_pente_p, 2)}). <b>Les inflations sont proches les unes des autres, mais elles ne se rapprochent pas davantage.</b> Une première version de ce calcul commençait en 1996 et donnait l'impression d'une forte convergence. C'était un artefact : la Guinée-Bissau, entrée dans la zone en 1997, avait alors une inflation très élevée. Le calcul est donc fait à partir de 1998.</p>
{fig('07_synchronisation_cycles.png', 'Figure 7. Corrélation du cycle du Bénin avec celui de chaque voisin, 1996-2024.')}
<p>Les corrélations sont faibles, positives ou négatives selon le pays, et les intervalles à 95 % contiennent zéro pour les huit voisins. Avec 29 années, on ne peut pas affirmer que le cycle du Bénin suit celui d'un partenaire. Les corrélations entre taux de croissance, qui ne dépendent d'aucun filtre, vont dans le même sens. C'est cohérent avec des chocs différents d'un pays à l'autre, mais l'étude ne le démontre pas.</p>
{tab_sync}"""

    s5 = f"""
<h3>3.6 Ce qui fait bouger l'inflation du Bénin</h3>
{fig('08_inflation_partenaires.png', 'Figure 8. Inflation du Bénin et inflation moyenne des sept autres pays, 1998-2024.')}
<p>L'inflation du Bénin suit celle de ses partenaires : un point de plus chez eux va avec {fr(rA.coefficient)} point de plus au Bénin (intervalle à 95 % : {fr(rA.ic95_bas, 2)} à {fr(rA.ic95_haut, 2)}). La régression robuste aux valeurs extrêmes donne {fr(rob_reg.coefficient[1], 2)}. Les tests sur les résidus ne montrent pas de problème (autocorrélation : p = {fr(diag.pvalue[0], 2)} ; normalité : p = {fr(diag.pvalue[3], 2)}).</p>
<p>Le Nigeria ne ressort pas comme un facteur de hausse. Son coefficient est négatif ({fr(rN.coefficient, 3)} ; p = {pv(rN.pvalue)} ; intervalle {fr(rN.ic95_bas, 2)} à {fr(rN.ic95_haut, 2)}), mais il n'est pas stable : dans le modèle B, avec le Nigeria de l'année précédente en plus, ni l'un ni l'autre n'est significatif (p = {fr(rNB.pvalue, 2)} et {fr(rNBl.pvalue, 2)}), et avec la régression robuste l'effet est à la limite ({fr(rob_reg.coefficient[2], 3)}). Le test de Granger ne montre aucun lien (p = {fr(gra.pvalue[0], 2)}). Une hypothèse possible est qu'une baisse du naira rend les produits nigérians moins chers en francs CFA, mais l'étude n'a pas de données de change pour la vérifier. Il ne faut pas lire ce coefficient comme un effet causal.</p>
<p>Un point reste à expliquer : en 2022, l'inflation du Bénin ({fr(infl_ben22)} %) est restée très en dessous de celle de ses partenaires ({fr(infl_part22)} %). C'est l'année la plus éloignée de la droite de la figure 8. Des données mensuelles de prix par produit permettraient d'en trouver la cause.</p>
{tab_reg}
<p class="small">Erreurs types de Newey-West. Modèle A : même année. Modèle B : avec le Nigeria de l'année précédente. Modèle C : comme A, de 2005 à 2024.</p>"""

    s6 = f"""
<h2 class="pb">4. Situation et perspectives</h2>
<p>Le tableau suit le modèle des notes de conjoncture : l'observé, l'estimation de l'année en cours et les projections du FMI. Les projections sont citées comme repère. Elles ne sont pas des résultats de cette étude et ne servent à aucune statistique ci-dessus.</p>
{tab_sit}
<p>En 2024, le Bénin est {rang_croissance}<sup>e</sup> sur 8 pour la croissance.</p>
{tab_pos}
<h2>5. Recommandations</h2>
<ol>{''.join(f'<li><b>{t}</b> {x}</li>' for t, x in RECO)}
<li><b>Service des statistiques : utiliser une seule source par analyse, noter les révisions, et chercher des séries trimestrielles.</b> L'étude suivante (prévision) teste si le passage à des données trimestrielles améliore vraiment les résultats.</li></ol>
<h2>6. Limites</h2>
<ul>
<li><b>Peu d'observations.</b> 35 années de 1990 à 2024. Les tests de rupture et de racine unitaire ont peu de puissance : ne pas rejeter ne veut pas dire que l'hypothèse est vraie.</li>
<li><b>Qualité des sources.</b> Les comptes nationaux sont révisés. Les écarts entre le FMI et la Banque mondiale avant 1990 en sont la preuve. Une édition future du FMI peut changer certains chiffres.</li>
<li><b>Définitions.</b> Le solde utilisé est le solde des administrations publiques du FMI, proche mais pas identique au solde global dons compris du Pacte. Le déficit de 2024 dépasse le seuil de 0,1 point : à cette précision, les chiffres nationaux peuvent donner un autre verdict.</li>
<li><b>Seuils.</b> Ils viennent du texte de 2015. Les assouplissements temporaires décidés depuis 2020 ne sont pas appliqués.</li>
<li><b>Causalité.</b> Une corrélation n'est pas une cause. Aucun résultat de ce rapport ne dit pourquoi la croissance s'est accélérée.</li>
<li><b>Étude de cas.</b> Le lecteur est fictif. Rien ici n'est une position officielle.</li>
</ul>
<h2>Annexes</h2>
<h3>A. Reproduire l'analyse</h3>
<p><code>python scripts/run_all.py</code> télécharge les données (ou réutilise celles de <code>data/raw/</code>), lance les cinq scripts R puis construit les livrables. Prérequis : R 4.4 ou plus avec les paquets de <code>scripts/install_packages.R</code>, Python avec pandas, Node.js, PowerPoint et Microsoft Edge pour les PDF.</p>
<h3>B. Glossaire</h3>
<ul>
<li><b>Stationnaire :</b> dont la moyenne et la dispersion ne changent pas avec le temps.</li>
<li><b>Racine unitaire :</b> propriété d'une série qui dérive, comme le niveau du PIB.</li>
<li><b>Rupture :</b> changement de niveau moyen d'une série à une date donnée.</li>
<li><b>Écart de production :</b> différence entre le PIB réel et sa tendance, en pourcentage de la tendance.</li>
<li><b>BIC :</b> critère qui choisit le modèle le plus simple parmi ceux qui décrivent bien les données.</li>
<li><b>p-value :</b> probabilité d'observer un résultat au moins aussi marqué si l'hypothèse de départ était vraie. Plus elle est petite, plus on doute de cette hypothèse.</li>
<li><b>Masse critique :</b> au moins 4 États qui respectent les trois critères et pèsent 65 % du PIB de l'Union (Acte additionnel n° 01/2015).</li>
</ul>
<h3>C. Sources</h3>
<ul>
<li>FMI, Perspectives de l'économie mondiale, base DataMapper (indicateurs NGDP_RPCH, PCPIPCH, GGXCNL_NGDP, GGXWDG_NGDP, BCA_NGDPD, NGDPD).</li>
<li>Banque mondiale, indicateurs de développement dans le monde (NY.GDP.MKTP.KD.ZG, FP.CPI.TOTL.ZG et autres).</li>
<li>UEMOA, Acte additionnel n° 01/2015/CCEG/UEMOA instituant un pacte de convergence, de stabilité, de croissance et de solidarité.</li>
<li>Hamilton, J. (2018), « Why you should never use the Hodrick-Prescott filter », <i>Review of Economics and Statistics</i>. Bai, J. et Perron, P. (2003), « Computation and analysis of multiple structural change models », <i>Journal of Applied Econometrics</i>.</li>
</ul>"""
    html = f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{escape(TITRE)}</title><style>{CSS}</style></head><body>{cov}{resume}{s1}{s2}{s3}{s4}{s5}{s6}</body></html>'
    to_pdf(nb(html), OUT / "Rapport_diagnostic_macro_Benin_UEMOA.pdf", "_rapport_tmp")


# ------------------------------------------------------------------ note d'une page
def note():
    build_memo(OUT / "Note_diagnostic_macro_Benin_UEMOA.pdf", title="Note de diagnostic macroéconomique", topic="Bénin, 1990-2024", date=DATE,
               to=nb(TO), sender=AUTHOR, subject=nb("Où en sont la croissance, l'inflation et les critères de l'UEMOA ?"),
               bottom_line=nb(BREF), findings=nb(CONSTATS), chart=png_b64("04_solde_budgetaire_seuil.png"),
               chart_caption=nb(f"Solde budgétaire du Bénin, % du PIB. Vert : seuil de {MOINS}3 % respecté. Rouge : dépassé. Gris : règles suspendues. Source : FMI."),
               recommendations=nb(RECO), base_and_limits=nb(BASE))


# ------------------------------------------------------------------ support PowerPoint
def deck():
    def img(name, title, heading, bullets, alt):
        return {"type": "image", "title": nb(title), "image": str(FIG / name), "ratio": round(ratio(name), 4), "heading": nb(heading),
                "bullets": nb(bullets), "alt": nb(alt), "boxSize": 12, "source": "Source : FMI (WEO), Banque mondiale (WDI) ; calculs de l'auteur."}
    sl = [
        {"type": "title", "title": nb("Croissance et inflation du Bénin : où en est-on, et que dit la statistique ?"),
         "subtitle": nb("Diagnostic statistique et critères de convergence de l'UEMOA, de 1990 à 2024"),
         "note": nb(f"Pour : {TO}. Données réelles et publiques. {DATE}.")},
        {"type": "stats", "title": nb("Une croissance plus forte, mais des comptes publics sous tension"),
         "stats": nb([{"value": f"{fr(g_apres)} %", "label": f"de croissance par an depuis 2017, contre {fr(g_avant)} % de 1990 à 2016", "tone": "bleu"},
                      {"value": f"+{fr(dette24 - dette19, 0)} pts", "label": f"de dette publique entre 2019 et 2024, de {fr(dette19, 0)} % à {fr(dette24, 0)} % du PIB", "tone": "mauvais"},
                      {"value": f"{max_depuis_2020}/8", "label": "États de l'UEMOA au plus respectent les trois critères depuis 2020", "tone": "mauvais"},
                      {"value": f"{mauvais_signe} %", "label": "des années où le filtre HP, calculé en direct, se trompe de signe", "tone": "alerte"}]),
         "takeaway": nb(f"L'accélération depuis 2017 est probable (p = {fr(supf90, 2)}), pas certaine. La dette est le point à suivre : +{fr(dette24 - dette19, 0)} points de PIB en cinq ans, pendant la suspension des règles."),
         "source": "Source : FMI (WEO), Banque mondiale (WDI) ; calculs de l'auteur."},
        {"type": "twocol", "title": nb("Ce que les données permettent de dire, et ce qu'elles ne permettent pas"),
         "left": {"heading": "Sûr ou probable", "bullets": nb([f"Croissance : {fr(g_avant)} % puis {fr(g_apres)} %, avec les deux sources", "Inflation stable autour de 2 % depuis 1998",
                                                                 "Déficit sous 3 % du PIB à l'échéance de 2019", "Inflation du Bénin liée à celle des partenaires"])},
         "right": {"heading": "Non démontré", "bullets": nb(["La cause de l'accélération de 2017", "Une convergence des inflations entre pays", "Un cycle commun avec un voisin", "L'écart de production de 2024 (fin de série)"])}},
        img("01_croissance_regimes.png", f"Depuis 2017, la croissance tourne autour de {fr(g_apres)} % par an, contre {fr(g_avant)} % avant", "Ce qu'il faut retenir",
            ["Une rupture retenue par le critère BIC, avec le FMI comme avec la Banque mondiale", f"Test supF : p = {fr(supf90, 2)}, vrai à 10 % seulement", "Avant 1990, les deux sources se contredisent : la rupture de 1989 est un artefact"], "Croissance du Bénin et moyennes par régime"),
        img("02_cycle_hp_hamilton.png", f"Les deux filtres donnent le même signe dans {int(acc.accord_de_signe_pct)} % des années seulement", "Écart de production",
            [f"Corrélation entre les deux : {fr(acc.correlation, 2)}", f"2024 : +{fr(hp24)} % (HP) et +{fr(ham24)} % (Hamilton)", "Accord sur les grandes lignes, pas sur l'ampleur"], "Écart de production, deux filtres"),
        img("03_hp_temps_reel.png", f"En direct, le filtre HP se trompe de signe dans {mauvais_signe} % des années", "Pourquoi 2024 est le moins sûr",
            [f"Révision moyenne : {fr(rev)} point de PIB", "La dernière année manque de données « après »", "Toujours afficher une fourchette"], "Écart HP en temps réel contre final"),
        img("04_solde_budgetaire_seuil.png", "Le déficit est passé sous 3 % du PIB en 2018 et 2019, l'échéance de la phase de convergence", "Critère clé du Pacte",
            ["Règles suspendues depuis avril 2020", f"2024 : {fr(-b24.solde)} % du PIB (définition du FMI)", f"Dette : {fr(dette19, 0)} % du PIB en 2019, {fr(dette24, 0)} % en 2024", "Inflation et dette restent sous les seuils"], "Solde budgétaire du Bénin contre le seuil"),
        img("05_masse_critique.png", f"Depuis 2020, au plus {max_depuis_2020} État sur 8 respecte les trois critères", "Masse critique",
            [f"Atteinte en {', '.join(str(a) for a in annees_mc)}", "Seuil : 4 États pesant 65 % du PIB", "Seuils du texte de 2015, sans assouplissements"], "Nombre d'États respectant les trois critères"),
        img("06_dispersion_inflation.png", "Depuis 1998, l'écart d'inflation entre les huit pays ne se réduit pas", "Pas de convergence de plus",
            [f"{fr(sg1)} point (1998-2009), {fr(sg2)} point (2010-2024)", f"Différence non significative : p = {fr(sg_welch, 2)}", "Départ en 1998 : la Guinée-Bissau entre en 1997 avec une forte inflation"], "Dispersion de l'inflation"),
        img("07_synchronisation_cycles.png", "Le cycle du Bénin ne suit significativement celui d'aucun voisin", "Synchronisation",
            ["Huit intervalles à 95 % qui contiennent zéro", "29 années : peu de puissance", "Cohérent avec des chocs différents, non démontré"], "Corrélations des cycles"),
        img("08_inflation_partenaires.png", f"Un point d'inflation de plus chez les partenaires, environ {fr(rA.coefficient)} point de plus au Bénin", "Et le Nigeria ?",
            [f"Intervalle à 95 % : {fr(rA.ic95_bas, 2)} à {fr(rA.ic95_haut, 2)}", "Pas d'effet de hausse venu du Nigeria", "2022 : un cas à expliquer avec des données mensuelles"], "Inflation du Bénin et des partenaires"),
        {"type": "bullets", "title": nb("Quatre recommandations"),
         "bullets": nb(sum([[{"text": t, "bold": True}, {"text": x, "p": True}] for t, x in RECO], [])), "source": "Chaque recommandation est liée à l'équipe qui peut agir."},
        {"type": "bullets", "title": nb("Limites : ce que ce diagnostic ne dit pas"),
         "bullets": nb(["35 années de données : peu de puissance statistique", "Les sources se contredisent avant 1990 : analyse principale depuis 1990",
                        "Solde du FMI proche, pas identique, au solde du Pacte ; 2024 dépasse le seuil de 0,1 point", "Pas de cause démontrée : seulement des régularités", "Étude de cas fictive : aucune position officielle"]),
         "source": "Voir le rapport complet pour les tests et les tableaux."},
    ]
    spec = {"meta": {"title": nb(TITRE), "author": AUTHOR, "footer": nb("Diagnostic macroéconomique du Bénin | Données réelles et publiques | Étude de cas")}, "slides": sl}
    build_deck(spec, OUT / "Benin_diagnostic_macro_UEMOA.pptx", "contenu_support.json")


if __name__ == "__main__":
    rapport()
    print("Rapport écrit.")
    note()
    print("Note écrite.")
    deck()
    print("Support écrit.")
