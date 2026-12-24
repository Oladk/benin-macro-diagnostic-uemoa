"""Construit les livrables à partir des tableaux de tables/ et des figures de figures/ (écrits par les scripts R).

    1. livrables/Rapport_diagnostic_macro_Benin_UEMOA.pdf  (rapport complet)
    2. livrables/Note_diagnostic_macro_Benin_UEMOA.pdf     (note d'une page)
    3. livrables/Benin_diagnostic_macro_UEMOA.pptx et .pdf (support de restitution)

Aucun chiffre n'est écrit à la main : ils viennent tous des tableaux. Seuls quelques faits externes sont écrits
dans le texte, avec leur source (seuils du Pacte de convergence de 2015, entrée de la Guinée-Bissau en 1997,
dévaluation du franc CFA en 1994, suspension du Pacte en 2020, nouveau pacte signé en octobre 2026,
nouvelle mesure du PIB en juin 2026).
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
from livrables import EDGE, build_deck  # noqa: E402
from note_simple import build_note, image  # noqa: E402

T, FIG, OUT = ROOT / "tables", ROOT / "figures", ROOT / "livrables"
OUT.mkdir(exist_ok=True)
DATE = "24 décembre 2026"
AUTHOR = "Ronald Oladé Dossou-Kohi"
TO = "Une équipe d'économistes (cas fictif)"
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
dt = rd("10_dette_benin_ancien_nouveau_pib.csv").set_index("annee")
d19, d24 = dt.dette_nouveau_pib[2019], dt.dette_nouveau_pib[2024]
marge24, def24n = 70 - d24, -dt.solde_nouveau_pib[2024]
eff_def, eff_pib, reste = dt.effet_deficit.sum(), -dt.effet_croissance_du_pib.sum(), dt.non_explique.sum()
inc = rd("02g_incertitude_date_rupture.csv").valeur
# Première année du nouveau rythme : l'année qui suit la dernière année avant la rupture
date_bas, date_haut, p_sans20, g1214, g1516 = int(inc[0]) + 1, int(inc[2]) + 1, inc[5], inc[6], inc[7]
# Relecture du 23/12 : 2015 à 2019 est la phase de convergence du pacte de 2015 (échéance fixée à 2019) ;
# les règles sont suspendues depuis avril 2020 (Covid-19). Les déficits de 2020 à 2024 ne sont pas des manquements.
n_regle_dep = int((bm[(bm.annee >= 2015) & (bm.annee <= 2019)].solde < -3).sum())
b24, b19 = bm[bm.annee == 2024].iloc[0], bm[bm.annee == 2019].iloc[0]
t1 = rd("04_respect_des_criteres_par_pays.csv")
b1524 = t1[(t1.pays == "Bénin") & (t1.periode == "2015-2024")].iloc[0]
b0514 = t1[(t1.pays == "Bénin") & (t1.periode == "2005-2014")].iloc[0]
mc = rd("05_masse_critique.csv")
annees_mc = [int(a) for a in mc[mc.masse_critique == "oui"].annee]
part_mc = mc[mc.annee == 2019].part_pib_pct.iloc[0]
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
BREF = (f"Depuis 2017, la croissance du Bénin tourne autour de {fr(g_apres)} % par an, contre {fr(g_avant)} % de 1990 à 2016. "
        f"C'est probable, sans être certain (p = {fr(supf90, 2)}). La dette, elle, a augmenté plus vite que le PIB nominal (aux prix du moment) : de {fr(dette19, 0)} % à {fr(dette24, 0)} % entre 2019 et 2024 "
        f"avec l'ancien PIB, de {fr(d19, 0)} % à {fr(d24, 0)} % avec le PIB revu en 2026 (notre calcul). Les règles de l'UEMOA sont suspendues {SUSP}.")

CONSTATS = [
    ("Une croissance plus forte depuis 2017, mais un début incertain.",
     f"{fr(g_apres)} % par an de 2017 à 2024, contre {fr(g_avant)} % de 1990 à 2016 (p = {fr(supf90, 2)}). Selon le calcul, le début se situe entre {date_bas} et {date_haut}. "
     f"La croissance atteignait déjà {fr(g1214)} % en 2012-2014, avant de tomber à {fr(g1516)} % en 2015-2016."),
    ("Une hausse de la dette que les déficits n'expliquent pas entièrement.",
     f"De 2019 à 2024 (ancien PIB), les déficits ajoutent {fr(eff_def)} points et la croissance du PIB en retire {fr(eff_pib)}. "
     f"Il reste {fr(reste)} points non expliqués, dont {fr(dt.non_explique[2021])} en 2021, année où le FMI compte de gros prêts de l'État à des entreprises publiques. Le déficit de 2024 est de {fr(-b24.solde)} % de l'ancien PIB, environ {fr(def24n)} % du nouveau."),
    ("L'Union n'a réuni les conditions du Pacte qu'en 2019.",
     f"Il faut 4 États aux trois critères, pesant 65 % du PIB. De 2015 à 2019, ce n'est vrai qu'en 2019, de justesse ({fr(part_mc)} %). "
     f"Le Conseil des ministres de l'UEMOA indique une deuxième fois en 2025, hors de notre période."),
    ("L'écart de production de la dernière année est peu fiable.",
     f"En s'arrêtant à chaque date, mais avec les données corrigées d'aujourd'hui, le filtre HP donne le mauvais signe dans {mauvais_signe} % des années. "
     f"L'écart de 2024 (+{fr(hp24)} % avec le HP, +{fr(ham24)} % avec Hamilton) est le moins sûr."),
]
RECO = [
    ("Finances publiques : suivre la dette, le déficit et les prêts aux entreprises publiques.",
     f"Avec le nouveau PIB, la dette de 2024 est à environ {fr(marge24, 0)} points sous le seuil de 70 %. Cette marge vient en partie d'un changement de mesure."),
    ("Économistes : ne jamais publier un écart de production avec un seul filtre.",
     f"Afficher le HP et Hamilton côte à côte, et rappeler que le HP est révisé de {fr(rev)} point en moyenne."),
    ("Économistes : parler d'une « accélération probable », pas d'un nouveau régime.",
     "Refaire le test de rupture à chaque nouvelle année de données."),
    ("Prévision des prix : prendre l'inflation des partenaires de l'UEMOA comme premier repère, pas celle du Nigeria.",
     f"Un point de plus chez les partenaires va avec environ {fr(rA.coefficient)} point de plus au Bénin."),
]
BASE = ("Données annuelles publiques : FMI (Perspectives de l'économie mondiale) et Banque mondiale (WDI), huit pays de l'UEMOA et le Nigeria. "
        "Observé jusqu'en 2024. Croissance étudiée de 1990 à 2024 : avant 1990, les deux sources se contredisent. Inflation étudiée depuis 1980 : les deux sources s'accordent. "
        "Environ 35 années par pays : les résultats sont des indications, pas des preuves. "
        "Un nouveau pacte a été signé le 22 octobre 2026 par le président de la Conférence des chefs d'État ; son texte n'a pas été lu. "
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
    ap = t1[t1.periode == "2015-2019"]
    tab_pays = table(["Pays, de 2015 à 2019", "Inflation (années sur 5)", "Déficit (années sur 5)", "Dette (années sur 5)", "Trois critères (années sur 5)"],
                     [[b.pays] + [round(v / 20) for v in (b.inflation_ok_pct, b.solde_ok_pct, b.dette_ok_pct, b.trois_criteres_pct)]
                      for b in ap.itertuples()], num_cols=(1, 2, 3, 4))
    tab_sit = table(["Année", "Statut", "Croissance (%)", "Inflation (%)", "Solde (% PIB)", "Dette (% PIB)", "Compte courant (% PIB)"],
                    [[int(r.annee), r.statut, fr(r.croissance), fr(r.inflation), fr(r.solde_budgetaire), fr(r.dette), fr(r.compte_courant)] for r in sit.itertuples()], num_cols=(2, 3, 4, 5, 6))
    tab_dette = table(["Année", "Dette, ancien PIB", "Dette, nouveau PIB", "Déficit, ancien PIB", "Déficit, nouveau PIB", "Ajouté par le déficit", "Effet de la croissance du PIB", "Non expliqué"],
                      [[int(a), fr(r.dette_ancien_pib), fr(r.dette_nouveau_pib), fr(-r.solde_ancien_pib), fr(-r.solde_nouveau_pib)]
                       + [("" if pd.isna(v) else fr(v)) for v in (r.effet_deficit, r.effet_croissance_du_pib, r.non_explique)] for a, r in dt.iterrows()], num_cols=(1, 2, 3, 4, 5, 6, 7))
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
<p>Une équipe d'économistes (cas fictif) prépare une note de fin d'année. Elle veut savoir si la croissance du Bénin a changé de rythme, où en est le pays par rapport à sa tendance, s'il respecte les critères de convergence de l'UEMOA, et ce qui fait bouger son inflation.</p>
<h3>Les sources</h3>
<p>Deux sources publiques et gratuites : la base DataMapper du FMI (édition des <i>Perspectives de l'économie mondiale</i>), qui est la série principale, et les indicateurs de développement de la Banque mondiale (WDI), qui servent de contrôle. Les huit pays de l'UEMOA sont suivis, plus le Nigeria, grand voisin du Bénin. Les fichiers bruts sont dans <code>data/raw/</code>, jamais modifiés, avec leur empreinte SHA-256 dans <code>MANIFEST.csv</code>.</p>
<p>Les données sont observées jusqu'en 2024. L'année 2025 est une estimation du FMI, et 2026 et les suivantes sont des projections : elles sont montrées, mais elles ne servent à aucun calcul.</p>
<p><b>Un PIB mesuré autrement depuis 2026.</b> En juin 2026, le Bénin a revu la mesure de son PIB : +25,2 % pour l'année 2023, selon l'institut national de statistique cité par la presse. La Banque mondiale publie déjà ce nouveau PIB : 14 020 milliards de FCFA pour 2023. L'ancien chiffre officiel était d'environ 11 200 milliards, d'où les +25,2 %. Mais le FMI utilisait déjà un PIB plus élevé, 11 938 milliards. Par rapport au FMI, la hausse n'est donc que de 17 % : c'est ce rapport (1,17 pour 2023) qui sert à convertir les ratios. Les ratios du FMI utilisés ici (dette, déficit, compte courant) sont encore calculés avec l'ancien. On donne donc les deux lectures pour la dette et le déficit de 2024. La croissance, elle, change peu : la série actuelle de la Banque mondiale donne presque les mêmes moyennes.</p>
<p><b>Le déficit du Bénin de 2021 à 2024.</b> Le FMI a refait ces comptes pour y inclure 22 prêts extérieurs passés à des entreprises publiques. On utilise son solde global, dons et prêts nets compris, qui suit la définition de l'UEMOA. Cette vérification n'a pas été faite pour les sept autres pays.</p>
<h3>Une vérification qui change l'analyse</h3>
<p>Pour l'inflation, les deux sources s'accordent : l'écart moyen est de {fr(ctrl.loc['inflation'].ecart_absolu_moyen, 2)} point sur {int(ctrl.loc['inflation'].annees_comparees)} ans. Pour la croissance, elles s'accordent depuis 1990 (corrélation de 0,996) mais pas avant : sur 1980-1989, elles diffèrent de plus de 1 point dans {int((ecart80.ecart_points.abs() > 1).sum())} années sur 10, et jusqu'à {fr(ecart80.ecart_points.abs().max())} points.</p>
{tab_ecart}
<p>Ces écarts ne sont pas anodins : ils décident de la conclusion. Avec la série du FMI de 1981 à 2024, le test trouve un changement de régime après 1989 (supF : p inférieur à 1 %). Avec celle de la Banque mondiale, il n'en trouve aucun. <b>Ce changement de régime vient donc du choix de la source pour les années 1980, pas de l'économie.</b> L'analyse principale commence en 1990, là où les deux sources sont d'accord.</p>"""

    s2 = """
<h2>2. La méthode en bref</h2>
<ul>
<li><b>Stationnarité.</b> Une série est stationnaire si sa moyenne ne dérive pas dans le temps. On la teste avec trois tests : ADF et Phillips-Perron (qui partent de « la série dérive »), et KPSS (qui part de « la série est stable »). Si les trois s'accordent, on conclut. Sinon, on le dit.</li>
<li><b>Ruptures.</b> On cherche si la moyenne de la croissance ou de l'inflation a changé de niveau. Méthode de Bai et Perron (le nombre de ruptures est choisi par le critère BIC), test supF (une rupture à date inconnue), test de Chow (une rupture à une date précise, ici 2020 pour le Covid) et test CUSUM (la moyenne reste-t-elle stable ?).</li>
<li><b>Écart de production.</b> C'est l'écart entre le PIB réel et sa tendance. Deux méthodes : le filtre de Hodrick et Prescott (HP, paramètre 100 pour des données annuelles) et le filtre de Hamilton (2018), qui prévoit le PIB deux ans plus tôt et prend l'erreur comme écart. On les compare, puis on mesure le défaut connu du HP : la valeur de la dernière année change quand de nouvelles années arrivent. Ce test utilise les données corrigées d'aujourd'hui, pas celles publiées à l'époque : le défaut réel est sans doute plus grand.</li>
<li><b>Critères de l'UEMOA.</b> On applique les seuils de l'Acte additionnel de 2015 : inflation de 3 % au plus, solde budgétaire global dons compris de −3 % du PIB au moins, dette de 70 % du PIB au plus. Le Pacte visait 2019 pour le déficit et la dette. Le verdict sur l'Union ne porte donc que sur 2015 à 2019. Les autres années sont montrées comme repère.</li>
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
<p>Le critère BIC retient une seule rupture, après {g_coupure}. La moyenne passe de {fr(g_avant)} % à {fr(g_apres)} %. Cette rupture ressort avec la série du FMI comme avec celle de la Banque mondiale (tableau ci-dessous). Mais le test supF rejette l'absence de rupture au seuil de 10 %, pas à celui de 5 % (p = {fr(supf90, 2)}), et le test de Chow pour 2020 (le Covid) ne montre pas de rupture à 5 % (p = {fr(chow20, 2)}). Le test CUSUM ne détecte pas d'instabilité (p = {fr(cusum_g, 2)}). Avec deux ruptures autorisées, le calcul sépare 1990-2002 ({fr(g2.moyenne[0])} %) et 2003-2016 ({fr(g2.moyenne[1])} %), mais le BIC préfère une seule rupture. Ce choix est lui-même serré : le BIC vaut {fr(inc[4])} avec une rupture et {fr(inc[3])} sans.</p>
<p><b>Le début de l'accélération est incertain.</b> L'intervalle à 95 % sur la première année du nouveau rythme va de {date_bas} à {date_haut}, donc au-delà de nos données. La croissance atteignait déjà {fr(g1214)} % en 2012-2014, avant de tomber à {fr(g1516)} % en 2015-2016. Sans l'année 2020, le test devient plus net (p = {fr(p_sans20, 2)}).</p>
{tab_rob}
<p><b>Ce qu'il faut en retenir.</b> Une accélération depuis 2017 est probable. On ne peut pas la déclarer certaine avec 8 années de recul. La rupture « de 1989 » trouvée avec les seules données du FMI est, elle, à écarter (voir le point 1).</p>
<p><b>L'inflation.</b> Aucune rupture de moyenne n'est retenue par le BIC sur 1980-2024 (supF : p = {fr(supf_infl, 2)}), parce que l'épisode de 1992-1997 est fort mais court. Avec trois régimes imposés, on le voit bien : {fr(infl3.moyenne[1])} % de 1992 à 1997, période qui encadre la dévaluation du franc CFA de 1994, contre {fr(infl3.moyenne[0])} % avant et {fr(infl3.moyenne[2])} % depuis 1998.</p>
{tab_rup}

<h3>3.3 L'écart de production : deux filtres, deux réponses, et un défaut de fin de série</h3>
{fig('02_cycle_hp_hamilton.png', 'Figure 2. Écart du PIB réel à sa tendance, filtre HP et filtre de Hamilton.')}
<p>Les deux filtres sont corrélés à {fr(acc.correlation, 2)} et donnent le même signe dans {int(acc.accord_de_signe_pct)} % des {int(acc.annees_comparees)} années comparées. Ils s'accordent sur les grandes lignes (creux de 2011, pic de 2014) mais pas sur l'ampleur. En 2024, le HP donne +{fr(hp24)} % et Hamilton +{fr(ham24)} % : le Bénin serait au-dessus de sa tendance.</p>
{fig('03_hp_temps_reel.png', 'Figure 3. Écart HP calculé en s\'arrêtant à chaque année (rouge) contre écart final (bleu), de 2000 à 2024.')}
<p>Le filtre HP voit mal la fin de la série : il manque de données « après » pour savoir si la dernière année est un sommet ou le début d'une nouvelle tendance. En le recalculant en s'arrêtant à chaque année, mais avec les données corrigées d'aujourd'hui, on obtient un écart qui change de signe plus tard dans {mauvais_signe} % des années, et dont la révision moyenne est de {fr(rev)} point de PIB. <b>L'écart de 2024 est donc l'estimation la moins sûre de la série.</b></p>"""

    s4 = f"""
<h2 class="pb">3.4 Les critères de convergence de l'UEMOA</h2>
{fig('04_solde_budgetaire_seuil.png', 'Figure 4. Solde budgétaire du Bénin contre le seuil de −3 % du PIB.')}
<p>Le Pacte de 2015 fixait trois critères de premier rang, avec une phase de convergence de 2015 à 2019. Le Bénin respecte l'inflation et la dette chaque année de cette phase. Son déficit dépasse 3 % du PIB en 2015, 2016 et 2017, revient à 3 % en 2018, puis à {fr(-b19.solde)} % en 2019, l'année visée. Dépasser 3 % avant 2019 n'était donc pas, à lui seul, un manquement.</p>
<p>Les règles sont suspendues depuis le 27 avril 2020 (Covid-19). Un nouveau pacte a été signé le 22 octobre 2026 par le président de la Conférence des chefs d'État. D'autres signatures étaient attendues. Les règles étant suspendues, nous ne disons pas si le pays est en faute depuis 2020.</p>
<p><b>Le déficit depuis 2021.</b> En 2021, le FMI donne 2,5 % sans les prêts de l'État aux entreprises publiques, et {fr(-dt.solde_ancien_pib[2021])} % avec eux. C'est le second chiffre qui suit la définition de l'UEMOA. Viennent ensuite {fr(-dt.solde_ancien_pib[2022])} % en 2022, {fr(-dt.solde_ancien_pib[2023])} % en 2023 et {fr(-b24.solde)} % en 2024. Ce dernier chiffre est calculé avec l'ancien PIB ; avec le nouveau, il est d'environ {fr(def24n)} % (notre calcul).</p>
<h3>La dette a augmenté plus vite que le PIB nominal</h3>
<p>Dans les données du FMI, la dette passe de {fr(dette19, 0)} % à {fr(dette24, 0)} % du PIB entre 2019 et 2024. Ces chiffres utilisent l'ancien PIB. Avec le nouveau PIB, notre calcul donne {fr(d19, 0)} % puis {fr(d24, 0)} %. La hausse reste forte : environ {fr(d24 - d19, 0)} points. La dette de 2024 est à environ {fr(marge24, 0)} points sous le seuil de 70 %, et cette marge vient en partie d'un changement de mesure. Pour 2023, notre calcul donne {fr(dt.dette_nouveau_pib[2023])} %, alors que la presse, qui cite l'institut national de statistique, donne 46,4 %. L'écart vient probablement des prêts aux entreprises publiques, que le FMI compte dans la dette ; nous n'avons pas pu le vérifier.</p>
{tab_dette}
<p class="small">Dette et déficit en % du PIB. Les trois dernières colonnes sont en points d'ancien PIB. Sources : FMI, Banque mondiale ; calculs de l'auteur.</p>
<p>De 2019 à 2024, les déficits ajoutent {fr(eff_def)} points et la croissance du PIB en retire {fr(eff_pib)}. Il reste {fr(reste)} points que ces deux causes n'expliquent pas, dont {fr(dt.non_explique[2021])} en 2021. Une partie peut venir de la mesure : le FMI signale des prêts remis dans la dette de l'État et des oublis corrigés pour 2021 à 2024. L'étude ne permet pas de faire le partage.</p>
{tab_pays}
<p class="small">Nombre d'années où chaque seuil est tenu pendant la phase de convergence. Avant 2015, d'autres critères s'appliquaient ; depuis 2020, les règles sont suspendues.</p>
{fig('05_masse_critique.png', "Figure 5. Nombre d'États de l'UEMOA qui respectent les trois critères à la fois.")}
<p>Le Pacte parle de « masse critique » : au moins 4 États qui respectent les trois critères et pèsent 65 % du PIB. Pendant la phase de convergence (2015 à 2019), l'Union n'a réuni ces conditions qu'en 2019, de justesse : 4 États et {fr(part_mc)} % du PIB. Le Conseil des ministres de l'UEMOA indique qu'elles l'ont été une deuxième fois en 2025, hors de notre période. Depuis 2020, au plus {max_depuis_2020} État sur 8 passe les trois seuils, mais les règles sont suspendues. Trois précautions : (1) les poids sont les PIB en dollars courants du FMI, en ancienne base ; (2) les critères de second rang (masse salariale, pression fiscale) ne sont pas testés ; (3) avant 2015, d'autres critères s'appliquaient.</p>

<h3>3.5 Convergence des inflations et synchronisation des cycles</h3>
{fig('06_dispersion_inflation.png', "Figure 6. Écart type de l'inflation entre les huit pays.")}
<p>Entre 1998 et 2009, l'écart type de l'inflation entre les huit pays est de {fr(sg1)} point en moyenne. De 2010 à 2024, il est de {fr(sg2)} point. La différence n'est pas significative (test de Welch : p = {fr(sg_welch, 2)}), et il n'y a pas de tendance (p = {fr(sg_pente_p, 2)}). <b>Les inflations sont proches les unes des autres, mais elles ne se rapprochent pas davantage.</b> Une première version de ce calcul commençait en 1996 et donnait l'impression d'une forte convergence. C'était un artefact : la Guinée-Bissau, entrée dans la zone en 1997, avait alors une inflation très élevée. Le calcul est donc fait à partir de 1998.</p>
{fig('07_synchronisation_cycles.png', 'Figure 7. Corrélation du cycle du Bénin avec celui de chaque voisin, 1996-2024.')}
<p>Les corrélations sont faibles, positives ou négatives selon le pays, et les intervalles à 95 % contiennent zéro pour les huit voisins. Avec 29 années, on ne peut pas affirmer que le cycle du Bénin suit celui d'un partenaire. Les corrélations entre taux de croissance, qui ne dépendent d'aucun filtre, vont dans le même sens. C'est cohérent avec des chocs différents d'un pays à l'autre, mais l'étude ne le démontre pas.</p>
{tab_sync}"""

    s5 = f"""
<h3>3.6 Ce qui fait bouger l'inflation du Bénin</h3>
{fig('08_inflation_partenaires.png', 'Figure 8. Inflation du Bénin et inflation moyenne des sept autres pays, 1998-2024.')}
<p>L'inflation du Bénin suit celle de ses partenaires : à inflation nigériane égale, un point de plus chez eux va avec {fr(rA.coefficient)} point de plus au Bénin (intervalle à 95 % : {fr(rA.ic95_bas, 2)} à {fr(rA.ic95_haut, 2)}). La régression robuste aux valeurs extrêmes donne {fr(rob_reg.coefficient[1], 2)}. Les tests sur les résidus ne montrent pas de problème (autocorrélation : p = {fr(diag.pvalue[0], 2)} ; normalité : p = {fr(diag.pvalue[3], 2)}).</p>
<p>Le Nigeria ne ressort pas comme un facteur de hausse. Son coefficient est négatif ({fr(rN.coefficient, 3)} ; p = {pv(rN.pvalue)} ; intervalle {fr(rN.ic95_bas, 2)} à {fr(rN.ic95_haut, 2)}), mais il n'est pas stable : dans le modèle B, avec le Nigeria de l'année précédente en plus, ni l'un ni l'autre n'est significatif (p = {fr(rNB.pvalue, 2)} et {fr(rNBl.pvalue, 2)}), et avec la régression robuste l'effet est à la limite ({fr(rob_reg.coefficient[2], 3)}). Le test de Granger ne montre aucun lien (p = {fr(gra.pvalue[0], 2)}). Une hypothèse possible est qu'une baisse du naira rend les produits nigérians moins chers en francs CFA, mais l'étude n'a pas de données de change pour la vérifier. Il ne faut pas lire ce coefficient comme un effet causal.</p>
<p>Un point reste à expliquer : en 2022, l'inflation du Bénin ({fr(infl_ben22)} %) est restée très en dessous de celle de ses partenaires ({fr(infl_part22)} %). C'est l'année la plus éloignée de la droite de la figure 8 (cette droite ne tient pas compte du Nigeria : sa pente est de 0,6). Des données mensuelles de prix par produit permettraient d'en trouver la cause.</p>
{tab_reg}
<p class="small">Erreurs types de Newey-West. Modèle A : même année. Modèle B : avec le Nigeria de l'année précédente. Modèle C : comme A, de 2005 à 2024.</p>"""

    s6 = f"""
<h2 class="pb">4. Situation et perspectives</h2>
<p>Le tableau suit le modèle des notes de conjoncture : l'observé, l'estimation de l'année en cours et les projections du FMI. Les projections sont citées comme repère. Elles ne sont pas des résultats de cette étude et ne servent à aucune statistique ci-dessus. Tous les ratios de ce tableau utilisent l'ancien PIB, et le solde est celui des Perspectives, sans les prêts nets aux entreprises publiques (voir le point 3.4).</p>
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
<li><b>Définitions.</b> Le solde est celui des Perspectives du FMI, sauf pour le Bénin de 2021 à 2024 (solde global du rapport 2026, prêts nets compris). Pour les sept autres pays, cette différence de définition n'a pas été vérifiée.</li>
<li><b>Seuils.</b> Ils viennent du texte de 2015. Les règles sont suspendues depuis avril 2020. Le texte du nouveau pacte n'a pas été lu.</li>
<li><b>Nouveau PIB.</b> Les ratios en nouveau PIB sont nos conversions, pas des chiffres officiels. La note de l'institut national de statistique n'a pas pu être ouverte : la hausse de 25,2 % est citée d'après la presse, et le PIB qui en résulte vient de la Banque mondiale.</li>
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
<h3>C. Sources</h3><div class="small">
<ul>
<li>FMI, Perspectives de l'économie mondiale, base DataMapper (indicateurs NGDP_RPCH, PCPIPCH, GGXCNL_NGDP, GGXWDG_NGDP, BCA_NGDPD, NGDPD).</li>
<li>Banque mondiale, indicateurs de développement dans le monde (NY.GDP.MKTP.KD.ZG, FP.CPI.TOTL.ZG et autres).</li>
<li>FMI, rapport 2026 sur le Bénin (tableaux 1 et 3, paragraphes 4, 13 et 21) : solde global, prêts nets et dette révisée.</li>
<li>BCEAO, communiqué du Conseil des ministres de l'Union du 3 juillet 2026 : conditions de convergence réunies en 2019 et 2025. Décision du 27 avril 2020 : suspension du Pacte.</li>
<li>Presse, juin 2026, citant l'institut national de statistique : PIB de 2023 relevé de 25,2 %, dette de 46,4 % du nouveau PIB.</li>
<li>UEMOA, Acte additionnel n° 01/2015/CCEG/UEMOA instituant un pacte de convergence, de stabilité, de croissance et de solidarité.</li>
<li>Hamilton, J. (2018), « Why you should never use the Hodrick-Prescott filter », <i>Review of Economics and Statistics</i>. Bai, J. et Perron, P. (2003), « Computation and analysis of multiple structural change models », <i>Journal of Applied Econometrics</i>.</li>
</ul></div>"""
    html = f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{escape(TITRE)}</title><style>{CSS}</style></head><body>{cov}{resume}{s1}{s2}{s3}{s4}{s5}{s6}</body></html>'
    to_pdf(nb(html), OUT / "Rapport_diagnostic_macro_Benin_UEMOA.pdf", "_rapport_tmp")


# ------------------------------------------------------------------ note d'une page
def graphique_dette():
    """Dette du Bénin selon l'ancien et le nouveau PIB, 2019-2024."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    f, ax = plt.subplots(figsize=(7.4, 1.95))
    for col, coul, nom, haut in (("dette_ancien_pib", "#1F4E79", "ancien PIB", 2.6), ("dette_nouveau_pib", "#9DB4D3", "PIB recalculé", -5.6)):
        ax.plot(dt.index, dt[col], color=coul, linewidth=2.4, marker="o", markersize=4)
        for a, dy in ((2019, haut), (2024, haut)):
            ax.text(a, dt[col][a] + dy, f"{fr(dt[col][a], 0)} %", ha="center", fontsize=10, fontweight="bold", color=coul if col == "dette_ancien_pib" else "#5F7FA8")
        ax.text(2024.15, dt[col][2024], nom, va="center", fontsize=10, color=coul if col == "dette_ancien_pib" else "#5F7FA8")
    ax.plot([2018.7, 2024.1], [70, 70], color="#888888", linewidth=1, linestyle="--")
    ax.text(2024.15, 70, "plafond : 70 %", va="center", fontsize=10, color="#555555")
    ax.set(xlim=(2018.7, 2025.4), ylim=(25, 74), xticks=list(dt.index), yticks=[])
    ax.tick_params(length=0, labelsize=10)
    for c in ("top", "right", "left"):
        ax.spines[c].set_visible(False)
    f.tight_layout(pad=0.3)
    return image(f)


def note():
    """Écrite pour quelqu'un qui découvre l'étude : pas de terme technique sans explication."""
    build_note(
        OUT / "Note_diagnostic_macro_Benin_UEMOA.pdf",
        titre=nb("Bénin : la croissance est plus forte depuis 2017, mais la dette monte plus vite que l'économie"),
        qui=nb(f"Étude personnelle de {AUTHOR}, ingénieur statisticien économiste. {DATE}. J'ai réuni les chiffres de huit pays, "
               "comparé deux sources, recalculé la dette et testé la part du hasard. Outils : R, Python, Excel."),
        question=nb("Le Bénin partage sa monnaie, le franc CFA, avec sept autres pays : c'est l'UEMOA. Cette union fixe des règles communes : l'État ne doit pas dépenser "
                    "beaucoup plus qu'il ne gagne (déficit d'au plus 3 % du PIB) et sa dette ne doit pas dépasser 70 % du PIB. Le PIB est la valeur de tout ce que le pays produit en un an. "
                    "L'économie du Bénin va-t-elle mieux qu'avant, sa dette est-elle sous contrôle, et d'où viennent ses hausses de prix ?"),
        reponse=nb(f"<b>Oui pour la croissance : {fr(g_apres)} % par an depuis 2017, contre {fr(g_avant)} % avant. Pour la dette, il faut rester attentif.</b> "
                   f"Elle est passée de {fr(dette19, 0)} % à {fr(dette24, 0)} % du PIB en cinq ans. Elle reste sous le plafond de 70 %, mais l'écart s'est réduit de {fr(dette24 - dette19, 0)} points. "
                   "Pour les prix, le Bénin suit surtout les autres pays de l'UEMOA."),
        graphique_titre=nb("La dette de l'État, en % du PIB : elle monte, quelle que soit la façon de compter le PIB"),
        graphique=graphique_dette(),
        constats=nb([
            ("L'accélération est probable, pas certaine.",
             "Un tel écart peut encore arriver par hasard, même si c'est peu probable. "
             f"La croissance avait déjà atteint {fr(g1214)} % en 2012-2014, puis elle était retombée."),
            ("Les déficits n'expliquent pas toute la hausse de la dette.",
             f"Une somme égale à {fr(reste, 0)} % du PIB, sur cinq ans, reste sans explication. Le plus gros morceau date de 2021, année où le FMI signale de gros prêts de l'État à des entreprises publiques."),
            ("Les prix au Bénin bougent surtout avec ceux des autres pays de l'UEMOA.",
             f"Quand la hausse des prix y gagne un point, elle gagne environ {fr(rA.coefficient)} point au Bénin la même année. Une hausse des prix au Nigeria voisin, elle, ne s'accompagne pas d'une hausse au Bénin."),
        ]),
        recommandations=nb([
            ("Suivre ensemble la dette, le déficit et les prêts aux entreprises publiques.", "Le déficit seul ne montre pas tout."),
            ("Ne pas annoncer trop vite un changement durable de la croissance.", "Refaire le calcul chaque année."),
            ("Pour prévoir les prix au Bénin, regarder d'abord les pays de l'UEMOA, pas le Nigeria.",
             "Pas comme seul repère."),
        ]),
        reserves=nb([
            f"En 2026, le Bénin a recalculé son PIB : il est plus grand qu'on ne le pensait. La même dette pèse alors {fr(d24, 0)} % du PIB en 2024, au lieu de {fr(dette24, 0)} % (mon calcul, courbe claire du graphique). Elle paraît plus légère, mais elle n'a pas baissé.",
            f"Les règles de l'UEMOA sont suspendues {SUSP} : 70 % sert ici de repère. De nouvelles règles ont été signées le 22 octobre 2026 ; leurs seuils restent à vérifier.",
            "Environ 35 années par pays : ce sont des indications, pas des preuves.",
        ]),
        sources=nb("Sources : FMI et Banque mondiale. Étude indépendante, sans lien avec une administration. Rapport complet, tableaux et code : github.com/Oladk/benin-macro-diagnostic-uemoa"))


# ------------------------------------------------------------------ support PowerPoint
def deck():
    def img(name, title, heading, bullets, alt):
        return {"type": "image", "title": nb(title), "image": str(FIG / name), "ratio": round(ratio(name), 4), "heading": nb(heading),
                "bullets": nb(bullets), "alt": nb(alt), "boxSize": 12, "source": "Source : FMI (WEO), Banque mondiale (WDI) ; calculs de l'auteur."}
    sl = [
        {"type": "title", "title": nb("Croissance et inflation du Bénin : où en est-on, et que dit la statistique ?"),
         "subtitle": nb("Diagnostic statistique et critères de convergence de l'UEMOA, de 1990 à 2024"),
         "note": nb(f"Pour : {TO}. Données réelles et publiques. {DATE}.")},
        {"type": "stats", "title": nb("Une croissance plus forte, mais la dette a augmenté plus vite que le PIB nominal"),
         "stats": nb([{"value": f"{fr(g_apres)} %", "label": f"de croissance par an depuis 2017, contre {fr(g_avant)} % de 1990 à 2016", "tone": "bleu"},
                      {"value": f"+{fr(d24 - d19, 0)} pts", "label": f"de dette de 2019 à 2024 : de {fr(d19, 0)} % à {fr(d24, 0)} % du nouveau PIB ({fr(dette19, 0)} % à {fr(dette24, 0)} % de l'ancien)", "tone": "mauvais"},
                      {"value": "1 sur 5", "label": "année de la phase 2015-2019 où l'Union réunit les conditions du Pacte : 2019", "tone": "bleu"},
                      {"value": f"{mauvais_signe} %", "label": "des années où le filtre HP, arrêté à cette date, se trompe de signe", "tone": "alerte"}]),
         "takeaway": nb(f"L'accélération depuis 2017 est probable (p = {fr(supf90, 2)}), pas certaine. La dette est le point à suivre, avec les prêts aux entreprises publiques."),
         "source": "Source : FMI (WEO), Banque mondiale (WDI) ; calculs de l'auteur."},
        {"type": "twocol", "title": nb("Ce que les données permettent de dire, et ce qu'elles ne permettent pas"),
         "left": {"heading": "Sûr ou probable", "bullets": nb([f"Croissance : {fr(g_avant)} % puis {fr(g_apres)} %, avec les deux sources", "Inflation stable autour de 2 % depuis 1998",
                                                                 "Déficit de 0,5 % du PIB en 2019, l'année visée", "Inflation du Bénin liée à celle des partenaires"])},
         "right": {"heading": "Non démontré", "bullets": nb(["La cause de l'accélération de 2017", "Une convergence des inflations entre pays", "Un cycle commun avec un voisin", "L'écart de production de 2024 (fin de série)"])}},
        img("01_croissance_regimes.png", f"Depuis 2017, la croissance tourne autour de {fr(g_apres)} % par an, contre {fr(g_avant)} % avant", "Ce qu'il faut retenir",
            ["Une rupture retenue par le critère BIC, avec le FMI comme avec la Banque mondiale", f"Test supF : p = {fr(supf90, 2)}, absence de rupture rejetée à 10 %, pas à 5 %", f"Début incertain : entre {date_bas} et {date_haut}", "Avant 1990, les deux sources se contredisent : la rupture de 1989 est un artefact"], "Croissance du Bénin et moyennes par régime"),
        img("02_cycle_hp_hamilton.png", f"Les deux filtres donnent le même signe dans {int(acc.accord_de_signe_pct)} % des années seulement", "Écart de production",
            [f"Corrélation entre les deux : {fr(acc.correlation, 2)}", f"2024 : +{fr(hp24)} % (HP) et +{fr(ham24)} % (Hamilton)", "Accord sur les grandes lignes, pas sur l'ampleur"], "Écart de production, deux filtres"),
        img("03_hp_temps_reel.png", f"Arrêté à chaque date, le filtre HP se trompe de signe dans {mauvais_signe} % des années", "Pourquoi 2024 est le moins sûr",
            [f"Révision moyenne : {fr(rev)} point de PIB", "La dernière année manque de données « après »", "Données corrigées d'aujourd'hui, pas celles de l'époque"], "Écart HP arrêté à chaque date contre final"),
        img("04_solde_budgetaire_seuil.png", "Le déficit revient à 3 % du PIB en 2018, puis à 0,5 % en 2019, l'année visée par le Pacte", "Critère clé du Pacte",
            ["Règles suspendues depuis avril 2020 ; nouveau pacte signé le 22 octobre 2026, d'autres signatures attendues", f"2021 : {fr(-dt.solde_ancien_pib[2021])} % avec les prêts aux entreprises publiques, 2,5 % sans", f"2024 : {fr(-b24.solde)} % de l'ancien PIB, environ {fr(def24n)} % du nouveau"], "Solde budgétaire du Bénin contre le seuil"),
        img("05_masse_critique.png", "De 2015 à 2019, l'Union ne réunit les conditions du Pacte qu'en 2019", "Masse critique",
            ["Seuil : 4 États pesant 65 % du PIB", f"2019 : 4 États et {fr(part_mc)} %, de justesse", "2025 : deuxième fois, selon le Conseil des ministres", "Gris : hors phase, simple repère"], "Nombre d'États respectant les trois critères"),
        img("06_dispersion_inflation.png", "Depuis 1998, l'écart d'inflation entre les huit pays ne se réduit pas", "Pas de convergence de plus",
            [f"{fr(sg1)} point (1998-2009), {fr(sg2)} point (2010-2024)", f"Différence non significative : p = {fr(sg_welch, 2)}", "Départ en 1998 : la Guinée-Bissau entre en 1997 avec une forte inflation"], "Dispersion de l'inflation"),
        img("07_synchronisation_cycles.png", "Le cycle du Bénin ne suit significativement celui d'aucun voisin", "Synchronisation",
            ["Huit intervalles à 95 % qui contiennent zéro", "29 années : peu de puissance", "Cohérent avec des chocs différents, non démontré"], "Corrélations des cycles"),
        img("08_inflation_partenaires.png", "L'inflation du Bénin suit celle de ses partenaires de l'UEMOA", "Et le Nigeria ?",
            [f"Un point de plus chez eux : +{fr(rA.coefficient)} point au Bénin, à inflation nigériane égale (intervalle : {fr(rA.ic95_bas, 2)} à {fr(rA.ic95_haut, 2)})", "Pas d'effet de hausse venu du Nigeria", "2022 : un cas à expliquer avec des données mensuelles"], "Inflation du Bénin et des partenaires"),
        {"type": "bullets", "title": nb("Quatre recommandations"),
         "bullets": nb(sum([[{"text": t, "bold": True}, {"text": x, "p": True}] for t, x in RECO], [])), "source": "Le détail est dans la note et le rapport."},
        {"type": "bullets", "title": nb("Limites : ce que ce diagnostic ne dit pas"),
         "bullets": nb(["35 années de données : peu de puissance statistique", "Les sources se contredisent avant 1990 : analyse principale depuis 1990",
                        "Ratios en ancien PIB ; ceux en nouveau PIB sont nos conversions, pas des chiffres officiels", "Solde du Pacte vérifié pour le Bénin seulement, pas pour les sept autres pays", "Pas de cause démontrée : seulement des régularités", "Étude de cas fictive : aucune position officielle"]),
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
