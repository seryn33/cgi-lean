#!/usr/bin/env python3
"""Mettre à jour ou contrôler les README, les guides de démarrage, le journal et la citation."""
import argparse
from collections import Counter
from datetime import datetime
import json
import re
from math import sqrt
from pathlib import Path
from statistics import NormalDist
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.note.empreintes import TITRES
from tools.publication import inserer_explications as revue

VERSION = "1.0.0"
NOTE = ROOT / "docs/note/chiffres.json"
RESULTS = ROOT / "results"
LOT = RESULTS / "fraicheur_20261213"
LICENCES = ROOT / "docs/publication/licences/option-b"
FICHIERS = ("LICENSE", "LICENSE-DATA")


def lire(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verifier(condition, message):
    if not condition:
        raise ValueError(message)


def accord(controle, cle, k, fr):
    """Recalculer Wilson à partir des écarts et vérifier les valeurs archivées."""
    n = controle["n"]
    verifier(controle["methode_ic95"] == "Wilson" and 0 <= k <= n and n > 0,
             "Méthode ou effectif du contrôle incohérent")
    p = k / n
    z = NormalDist().inv_cdf(0.975)
    centre = p + z**2 / (2 * n)
    rayon = z * sqrt((p * (1 - p) + z**2 / (4 * n)) / n)
    bornes = [(centre + signe * rayon) / (1 + z**2 / n) for signe in (-1, 1)]
    a = controle[cle]
    verifier((a["k"], a["n"], a["taux"], a["ic95"]) ==
             (k, n, round(p, 3), [round(x, 3) for x in bornes]), f"Accord incohérent ({cle})")
    taux, bas, haut = [f"{100*x:.1f}" for x in [p, *bornes]]
    if fr:
        return f"{k}/{n} ({taux} %, IC à 95 % de Wilson de {bas} à {haut} %)".replace(".", ",")
    return f"{k}/{n} ({taux}%, Wilson 95% CI {bas}% to {haut}%)"


def mesures(fr):
    synthese = lire(RESULTS / "controles_aveugles.json")["par_version"]
    t = lire(NOTE)["controles"]
    s = t["synthese"]

    def nombre(cle):
        return f"{t[cle]:,}".replace(",", " " if fr else ",")

    regles, principales, elements = map(nombre, ("regles", "principales", "elements"))
    directes, autres, baremes = map(nombre, ("lectures_directes", "autres_principales", "baremes_hors_grille"))
    lignes_typage = []
    total = effectif = 0
    for version in ("v30", "v31"):
        nom = f"rules_control_{version}.json"
        controle = lire(RESULTS / nom)
        ecarts = controle["desaccords"]
        k = controle["n"] - len(ecarts)
        strict = accord(controle, "accord_global", k, fr)
        compatible = accord(controle, "accord_compatible", k + sum(r["compatible"] for r in ecarts), fr)
        guide = synthese[version]["guide"]
        total += k
        effectif += controle["n"]
        libelle = "Typage" if fr else "Rule typing"
        source = f'archive/work_l4v/{synthese[version]["archive"]}/controle_aveugle/GUIDE_{guide}.txt'
        verifier((ROOT / source).is_file(), f"Guide archivé absent en {version}")
        titre = f"{libelle} [{version}](results/{nom}), [guide {guide}]({source})"
        lignes_typage.extend([f"| {titre}, accord strict | {strict} |",
                              f"| {titre}, accord compatible | {compatible} |"] if fr else
                             [f"| {titre}, strict agreement | {strict} |",
                              f"| {titre}, compatible agreement | {compatible} |"])
    cumul = lire(RESULTS / "rules_control_v31_analyse.json")["comparaison"]["accord_strict_combine"]
    bilan = accord(dict(n=effectif, methode_ic95="Wilson", strict=cumul), "strict", total, fr)
    if fr:
        lignes_typage.append(f"| Cumul descriptif des deux tirages, accord strict | {bilan} |")
        texte = (
            f"**Population des deux tirages.** Les [{regles} règles publiées](results/rules_corrections_v30.json) "
            f"se répartissent en {principales} règles principales, {elements} éléments d’énumération et "
            f"{baremes} lignes de barème. Chaque ligne de tableau reçoit automatiquement l’étiquette `bareme` "
            "hors grille. Un même barème peut compter plusieurs lignes.\n\n"
            f"Sur les {principales} règles principales, [{directes} sont issues d’une lecture directe](results/rules_stats.json) "
            f"du CGI et de ses annexes. Elles forment la population de départ des deux tirages. Les {autres} autres "
            f"règles principales restent hors tirage. Chaque contrôle sélectionne {controle['n']} règles "
            f"après avoir retiré celles déjà tirées. Les deux tirages donnent **environ {s['bas']} à {s['haut']} % d’accord strict**. "
            f"Ces taux ne s’appliquent pas à l’ensemble des règles. L’objectif de {s['objectif']} % n’est pas atteint.\n\n"
            "Les règles classées selon le guide gardent leurs étiquettes v7. Un modèle de langage les a contrôlées à l’aveugle sous v7 en v30, puis "
            f"sous le guide candidat v8 en v31 sur {controle['n']} règles nouvelles. "
            "Le guide v8 n’est pas intégré à cette version. Ces tirages distincts sous deux guides différents "
            "ne démontrent aucune amélioration due à v8.\n\n"
            "Selon le [relevé historique](archive/work_l4v/work_l4v31bis/README.md), aucune révision proposée ne concernait "
            "les règles du tirage v31. Les 182 fichiers de clés archivés permettent de reproduire les scores de typage. "
            "Les règles concernées ne peuvent plus servir à un futur contrôle à l’aveugle. Ceci ne signifie pas que tous les autres fichiers expérimentaux sont distribués.\n\n"
            "L’accord strict exige la même étiquette principale. L’accord compatible accepte aussi un autre "
            "choix déclaré en cas d’ambiguïté. Le modèle de relecture et l’outil de typage appartiennent à la même "
            "famille de modèles et peuvent partager des erreurs. La marge est d’environ "
            f"± {s['marge']} points (moyenne arrondie des demi-largeurs des deux intervalles stricts séparés). "
            f"La demi-largeur de l’intervalle du cumul est d’environ {t['cumul_strict']['affichage']['demi_largeur'].replace('.', ',')} points. "
            "Ces mesures portent sur l’accord entre lectures, sans valider la justesse juridique des constats. "
            "Voir la [synthèse des contrôles](results/controles_aveugles.json).")
    else:
        lignes_typage.append(f"| Descriptive total across both samples, strict agreement | {bilan} |")
        texte = (
            f"**Sampling population.** The [{regles} published rules](results/rules_corrections_v30.json) "
            f"comprise {principales} main rules, {elements} enumeration items and {baremes} table rows "
            "automatically labelled `bareme` outside the guide. One schedule may span several rows.\n\n"
            f"Of the {principales} main rules, [{directes} were identified by direct reading](results/rules_stats.json) "
            f"of the CGI and its annexes. These formed the starting population for both draws. The other {autres} "
            f"main rules were excluded. Each draw selected {controle['n']} rules after excluding earlier samples. "
            f"The two samples show **about {s['bas']} to {s['haut']}% strict agreement**. These rates do not "
            f"apply to all published rules. The {s['objectif']}% target was missed.\n\n"
            "Rules classified using the guide retain their v7 labels. "
            "A language model checked the labels blind under v7 in v30, then used candidate guide "
            f"v8 on {controle['n']} new rules in v31. This release does not adopt v8. Two different "
            "samples under different guides cannot establish that v8 improves typing.\n\n"
            "According to the [historical record](archive/work_l4v/work_l4v31bis/README.md), none of the proposed label "
            "changes concerned the v31 sample. The 182 archived key files allow the typing scores to be reproduced. "
            "Rules covered by those keys cannot be used in a future blind check. This does not imply that all other experimental files are distributed.\n\n"
            "Strict agreement requires matching primary labels. Compatible agreement also counts a match "
            "on an alternative label for an ambiguous passage. The review and labelling tools belong "
            "to the same model family and may share errors. The margin is about "
            f"± {s['marge']} percentage points (the rounded mean of the half-widths of the two separate strict agreement intervals). "
            f"The pooled interval has a half-width of about {t['cumul_strict']['affichage']['demi_largeur']} percentage points. "
            "These figures describe agreement between readings and cannot establish legal accuracy. "
            "See the [blind check summary](results/controles_aveugles.json).")
    return "\n".join(lignes_typage) + "\n\n" + texte


def relecture(fr):
    donnees = revue.charger()
    minimum = f"{revue.SEUIL}/{revue.NB_CONTROLES}"
    if donnees is None:
        if fr:
            return (f"**En attente** · Les {revue.NB_EXPLICATIONS} explications en langage clair et le retour de la relecture "
                    f"humaine prévue sur Légifrance restent à recevoir. Le seuil est d’au moins {minimum} fiches conformes.")
        return (f"**Pending** · The {revue.NB_EXPLICATIONS} plain-language explanations and the planned human "
                f"Légifrance review are pending. At least {minimum} findings must conform.")
    score = f"{donnees['conformes']}/{revue.NB_CONTROLES}"
    ecarts = ", ".join(r["id"] for r in donnees["ecarts"])
    if fr:
        etat = "atteint" if donnees["seuil_atteint"] else "non atteint"
        return (f"Relecture humaine sur Légifrance · {score} fiches conformes, seuil de {minimum} {etat}. "
                f"Écarts · {ecarts or 'aucun'}. Les {len(donnees['explications'])} explications et les remarques "
                "figurent dans la [note](docs/note/NOTE-METHODOLOGIQUE.pdf).")
    etat = "met" if donnees["seuil_atteint"] else "missed"
    return (f"Human Légifrance review · {score} findings conform, threshold of {minimum} {etat}. "
            f"Discrepancies · {ecarts or 'none'}. See the [summary](docs/note/METHODOLOGY-SUMMARY.pdf) "
            f"for the {len(donnees['explications'])} explanations and review notes.")


def journal():
    note = lire(NOTE)
    cat, legi = note["catalogue"], note["legi"]
    statuts = cat["statuts"]
    cas = cat["derogation"]
    selection = note["echantillon"]
    return f"""## 1.0.0-rc7base

**E20.** Le 16/12/2026, le porteur du projet a confirmé l’exclusion de **{cas['id']}**. Au II, 1, a) de l’article {cas['source']} du CGI, la dérogation vaut « au titre de l’année {cas['annee']} ». La version `{cas['version']}`, en vigueur depuis le {cas['debut']}, conserve ce dispositif historique. La dernière version de l’article {cas['cible']} (`{cas['version_cible']}`, état ABROGE) a couru du {cas['debut_cible']} au {cas['fin_cible']} exclu. Elle couvrait donc toute l’année {cas['annee']}. L’[article 108, XIX, C, 1, de la loi n° 2010-1657 du 29 décembre 2010 de finances pour 2011](https://www.legifrance.gouv.fr/jorf/article_jo/JORFARTI000023315177) l’abroge à compter des impositions de 2011.

Le contrôle documentaire du 15 décembre 2026 par un agent IA du projet aboutit au même constat, « {cas['id']}, conforme à tort ». Cette conclusion repose sur la lecture temporelle du passage, sans lien LEGI explicite. Le théorème individuel vérifie la source au constat et les bornes de l’année dans l’intervalle fourni pour la cible. L’interprétation du renvoi reste hors de la preuve.

Sur les {cat['n']} fiches du [catalogue](catalogue/defauts.json), **{cat['maintenus']} constats sont retenus au {legi['date']}** ({statuts['actif']} actifs et {statuts['vigueur_differee']} à vigueur différée). Les autres fiches documentent {statuts['corrige_depuis']} cas corrigés depuis le {legi['origine']} et {statuts['ecarte']} faux positifs écartés. Les réserves sur {cat['reserves']['versions_introuvables'][0]} et {cat['reserves']['texte_incertain']} restent visibles. L’[échantillon](docs/echantillon/ECHANTILLON-30.pdf) conserve ses {selection['n']} fiches, dont {selection['maintenus']} retenues et une écartée ({cas['id']}).

La citation, les éditions et l’archive de l’édition distribuée (option B) de cette version portaient l’étiquette `1.0.0-rc7base`.

{relecture(True)}"""


def chiffres(fr):
    bilan = lire(LOT / "bilan.json")
    diff = lire(RESULTS / "diff_fraicheur_20261213.json")
    archives = lire(LOT / "archives.json")
    avant, apres = bilan["initial"], bilan["final"]
    stamp = datetime.fromisoformat(apres["fraicheur"])
    verifier(bilan["fraicheur"] == diff["fraicheur"] == archives["fraicheur"] == apres["fraicheur"]
             and archives["archives"][-1]["nom"] == stamp.strftime("LEGI_%Y%m%d-%H%M%S.tar.gz")
             and stamp.strftime("%d/%m/%Y à %H:%M:%S") in (ROOT / "NOTICE").read_text(encoding="utf-8"),
             "Dates de mise à jour incohérentes")
    fmt = "%d/%m/%Y" if fr else "%Y-%m-%d"
    debut = datetime.fromisoformat(avant["fraicheur"]).strftime(fmt)
    fin = stamp.strftime(fmt)
    lot = lire(LOT / "confirmed.json")
    lignes = [r for r in diff["defauts"] if any((r[v] or "").startswith("confirme")
                                                for v in ("verdict_avant", "verdict_apres"))]
    statuts = Counter(r["statut"] for r in lignes)
    actifs = {r["id"] for r in lignes if (r["verdict_apres"] or "").startswith("confirme")}
    initial = sum((r["verdict_avant"] or "").startswith("confirme") for r in lignes)
    prouves = sum(r["basis"] == "proved" for r in lot)
    verifier(initial == avant["confirmes"] and len(actifs) == len(lot) == apres["confirmes"]
             and actifs == {r["id"] for r in lot} and prouves == apres["confirmes_prouves"]
             and statuts == Counter(diff["confirmes"]["total"]), "Défauts confirmés incohérents")
    historique = lire(ROOT / "data/faults_final.json")
    anciens = [r for r in historique if r["screen"].startswith("confirme")]
    preuves_historiques = sum(r["basis"] == "proved" for r in anciens)
    theoremes = sum(l.startswith("theorem ") for f in (ROOT / "CgiLean").rglob("*.lean")
                    for l in f.read_text(encoding="utf-8").splitlines())
    verifier(theoremes > 0, "Aucun théorème dans CgiLean/")
    typage = mesures(fr)
    catalogue = ROOT / "catalogue/defauts.json"
    detail = ""
    if catalogue.exists():
        fiches = lire(catalogue)
        repartition = Counter(r["statut"] for r in fiches)
        verifier({r["id"] for r in fiches} == {r["id"] for r in lignes} and len(fiches) == len(lignes)
                 and {r["id"] for r in fiches if r["statut"] != "corrige_depuis"} == actifs
                 and set(repartition) <= {"actif", "vigueur_differee", "corrige_depuis", "ecarte"},
                 "Incohérence entre le catalogue et les confirmations LEGI")
        nombre, differe = repartition["actif"], repartition["vigueur_differee"]
        corrige, ecarte = repartition["corrige_depuis"], repartition["ecarte"]
        note = lire(NOTE)
        cat = note["catalogue"]
        verifier(note["publication"]["version"] == VERSION
                 and cat["n"] == len(fiches) and cat["statuts"] == repartition
                 and cat["classes"] == Counter(r["classe"] for r in fiches)
                 and cat["maintenus"] == nombre + differe == len(lot) - ecarte
                 and note["lean"]["theoremes"] == theoremes,
                 "Effectifs ou version de la note à actualiser")
        selection = note["echantillon"]
        ids = [r["id"] for r in selection["fiches"]]
        index = {r["id"]: r for r in fiches}
        statuts_selection = Counter(index[i]["statut"] for i in ids)
        verifier(len(set(ids)) == len(ids) == selection["n"] == revue.NB_CONTROLES
                 and selection["statuts"] == statuts_selection
                 and selection["maintenus"] == statuts_selection["actif"] + statuts_selection["vigueur_differee"]
                 and [i for i in ids if index[i]["statut"] == "ecarte"] == [cat["derogation"]["id"]]
                 and all(r["statut"] == index[r["id"]]["statut"] for r in selection["fiches"]),
                 "Statuts de l’échantillon à actualiser")
        detail = (f"| [Catalogue après relecture](catalogue/index.html) · {len(fiches)} fiches | "
                  f"**{nombre + differe} constats retenus au {fin}** ({nombre} actifs et {differe} à vigueur différée), "
                  f"{corrige} corrigés depuis le {debut} et {ecarte} écartés |\n"
                  if fr else f"| [Catalogue after review](catalogue/index.html) · {len(fiches)} records | "
                  f"**{nombre + differe} findings retained on {fin}** ({nombre} active and {differe} with a future date), "
                  f"{corrige} corrected since {debut} and {ecarte} excluded |\n")
    if fr:
        articles, renvois = (f"{apres[champ]:,}".replace(",", " ") for champ in ("articles", "renvois"))
        return f"""| Mesure | Résultat |
| --- | --- |
| Corpus LEGI au {fin} | {articles} articles et {renvois} renvois |
| Bilan du {fin} avant relecture | {len(lot)} confirmés sur {apres['candidats']} candidats, dont {prouves} avec preuve structurelle |
| Évolution du bilan depuis le {debut} | {initial} confirmés au départ, {statuts['inchangé']} inchangés, {statuts['corrigé_depuis']} corrigés depuis, {statuts['nouveau']} nouveaux et {statuts['modifié']} modifiés |
| Registre historique distinct | {len(anciens)} confirmés sur {len(historique)} candidats, dont {preuves_historiques} avec preuve structurelle |
{detail}| Projet Lean à la racine | {theoremes} déclarations Lean vérifiées |
{typage}"""
    return f"""| Measure | Result |
| --- | --- |
| LEGI corpus on {fin} | {apres['articles']:,} articles and {apres['renvois']:,} cross-references |
| Report on {fin} before review | {len(lot)} confirmed out of {apres['candidats']} candidates, including {prouves} with a structural proof |
| Changes in the report since {debut} | {initial} confirmed at baseline, {statuts['inchangé']} unchanged, {statuts['corrigé_depuis']} since corrected, {statuts['nouveau']} new and {statuts['modifié']} modified |
| Separate historical register | {len(anciens)} confirmed out of {len(historique)} candidates, including {preuves_historiques} with a structural proof |
{detail}| Root Lean project | {theoremes} checked Lean declarations |
{typage}"""


def fiche_exemple():
    fiches = lire(ROOT / "catalogue/defauts.json")
    return next(f for f in fiches if f["id"] == "HIE-01-0002")


def exemple_citation(fr):
    f = fiche_exemple()
    source = "annexe II du CGI" if fr else "CGI, Annex II"
    return (f"Samuel De Queiroz (Prompt ID), *CGI Lean*, version {VERSION}. "
            f"LEGI, {f['date_constat']}, {source}, art. {f['article_source']}, "
            f"`{f['version_source']}`, `{f['id']}`.")


def mesures_demarrage(fr):
    """Combiner le relevé à froid et les résultats de cette livraison."""
    releve = lire(ROOT / "docs/publication/DEMARRAGE.json")
    page = releve["catalogue"]
    essais = releve["commandes"]
    fiches = lire(ROOT / "catalogue/defauts.json")
    f = fiche_exemple()
    statuts = Counter(r["statut"] for r in fiches)
    retenus = statuts["actif"] + statuts["vigueur_differee"]
    legi = lire(NOTE)["legi"]
    actifs = sum(r["statut"] == "actif" and r["code"] == f["code"]
                 and r["article_source"] == f["article_source"] for r in fiches)
    listes = (RESULTS / "sha256_fraicheur_20261213_a.txt", RESULTS / "sha256_controles_aveugles.txt",
              ROOT / "docs/publication/CATALOGUE.sha256")
    sorties_legi, controles, catalogue = (len(p.read_text(encoding="utf-8").splitlines()) for p in listes)
    lean = (ROOT / "lean-toolchain").read_text(encoding="utf-8").strip()
    verifier(lean == releve["lean"], "Refaire les mesures avec la version Lean prescrite")
    octets = (ROOT / "catalogue/index.html").stat().st_size

    def nombre(x):
        return str(x).replace(".", ",") if fr else str(x)

    def mesure(cle):
        m = essais[cle]
        return f"{nombre(m['secondes'])} s | {nombre(round(m['pic_delta_Kio'] / 1024, 1))} {mio}"

    mio, kio, gio = ("Mio", "Kio", "Gio") if fr else ("MiB", "KiB", "GiB")
    taille = nombre(round(releve["archives_octets"] / 2**30, 2))
    environnement = (f"macOS {releve['architecture']}, Python {releve['python']}, SQLite {releve['sqlite']}, "
                     f"Lean {lean.split(':v')[-1]}")
    if fr:
        titre = "Résultat attendu | Temps | Disque"
        recherche = f"Page · une fiche sur {len(fiches)}"
        article = f"{actifs} constats actifs"
        compteurs = (f"{retenus} retenus au {legi['date']} ({statuts['actif']} actifs et "
                     f"{statuts['vigueur_differee']} à vigueur différée), "
                     f"{statuts['corrige_depuis']} corrigés depuis le {legi['origine']} et {statuts['ecarte']} écartés")
        bilan = f"{sorties_legi} sorties LEGI, {controles} contrôles, {catalogue} fichiers du catalogue"
        note = (f"[Mesures à froid](publication/DEMARRAGE.json) sur {environnement}. "
                f"Les durées et les pics d’espace supplémentaire proviennent du relevé d’origine, hors archives ({taille} {gio}). "
                f"La recherche JavaScript simulée portait sur une page de {nombre(round(page['octets']/1024, 1))} {kio}, hors affichage. "
                "La ligne « Page » donne la taille actuelle du fichier. Le rejeu mesuré vérifiait cinq fichiers du catalogue, avant l’ajout de la relecture des cibles.")
    else:
        titre = "Expected result | Time | Disk"
        recherche = f"Page · one record out of {len(fiches)}"
        article = f"{actifs} active findings"
        compteurs = (f"{retenus} retained on {legi['fraicheur'][:10]} ({statuts['actif']} active and "
                     f"{statuts['vigueur_differee']} with a future date), "
                     f"{statuts['corrige_depuis']} corrected since {legi['initial']['fraicheur'][:10]} "
                     f"and {statuts['ecarte']} excluded")
        bilan = f"{sorties_legi} LEGI outputs, {controles} checks, {catalogue} catalogue files"
        note = (f"[Cold runs](publication/DEMARRAGE.json) on {environnement}. "
                f"Timings and peak extra space come from the original measurements, excluding archives ({taille} {gio}). "
                f"The simulated JavaScript search used a {nombre(round(page['octets']/1024, 1))} {kio} page, excluding rendering. "
                "The page row gives the current file size. The measured rebuild checked five catalogue files before the target review was added.")
    return f"""| {titre} |
| --- | ---: | ---: |
| {recherche} | {nombre(page['secondes'])} s | {nombre(round(octets/1024, 1))} {kio} |
| [{article}](../examples/article.txt) | {mesure('article')} |
| [{compteurs}](../examples/compteurs.txt) | {mesure('compteurs')} |
| [`{f['theoreme']}`](../examples/preuve.txt) | {mesure('preuve')} |
| {bilan} | {mesure('legi')} |

{note}"""


def verifier_licences():
    for nom in FICHIERS:
        verifier((ROOT / nom).read_bytes() == (LICENCES / nom).read_bytes(),
                 f"{nom} ne correspond pas à l’option B")


def verifier_licences_editions():
    """Vérifier le renvoi aux deux licences de la racine."""
    for titre in TITRES:
        texte = (ROOT / "docs" / (titre + ".html")).read_text(encoding="utf-8")
        verifier("LICENSE" in texte.replace("LICENSE-DATA", "") and "LICENSE-DATA" in texte
                 and not re.search(r"licence[^.<>]{0,40}(?:en attente|pending)", texte, re.I),
                 f"Vérifier les mentions de licence dans {titre}")


def licence(fr):
    if fr:
        return ("Le [code](LICENSE) relève de la licence Apache-2.0 et les [données produites](LICENSE-DATA) "
                "de la Licence Ouverte Etalab 2.0.")
    return ("[Code](LICENSE) is licensed under Apache-2.0 and [project data](LICENSE-DATA) "
            "under the Etalab Open Licence 2.0.")


def remplacer(texte, bloc, corps):
    debut, fin = f"<!-- {bloc} -->", f"<!-- /{bloc} -->"
    verifier(texte.count(debut) == texte.count(fin) == 1 and texte.index(debut) < texte.index(fin),
             f"Délimiteurs du bloc {bloc} invalides")
    return texte.split(debut)[0] + debut + "\n" + corps + "\n" + fin + texte.split(fin)[1]


def citation(texte):
    fin = lire(LOT / "bilan.json")["final"]
    jour = datetime.fromisoformat(fin["fraicheur"]).date()
    statuts = Counter(f["statut"] for f in lire(ROOT / "catalogue/defauts.json"))
    retenus = statuts["actif"] + statuts["vigueur_differee"]
    resume = (f"Au {jour}, le bilan LEGI de CGI Lean confirme {fin['confirmes']} signalements "
              f"sur {fin['candidats']} candidats. Le catalogue retient {retenus} constats documentaires, sans validation juridique.")
    verifier(re.findall(r"^license:(.*)$", texte, re.M) == [' "Apache-2.0"']
             and re.search(r"^message: .*Licence Ouverte Etalab 2\.0", texte, re.M),
             "Licences du code ou des données absentes ou incorrectes dans CITATION.cff")
    texte, n = re.subn(r"^abstract:.*$", f'abstract: "{resume}"', texte, flags=re.M)
    verifier(n == 1, "Résumé absent ou dupliqué dans CITATION.cff")
    texte, n = re.subn(r"^(# )?version:.*$", lambda m: f'{m[1] or ""}version: "{VERSION}"', texte, flags=re.M)
    verifier(n == 1, "Version absente ou dupliquée dans CITATION.cff")
    return texte


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="signaler les écarts sans écrire")
    mode.add_argument("--licence", choices=["B"], help="installer la paire et mettre à jour les README")
    args = parser.parse_args()
    if args.check:
        verifier_licences_editions()
    sorties = {}
    if args.licence:
        for nom in FICHIERS:
            sorties[ROOT / nom] = (LICENCES / nom).read_bytes()
    else:
        verifier_licences()
        chemin = ROOT / "CITATION.cff"
        sorties[chemin] = citation(chemin.read_text(encoding="utf-8")).encode()
        chemin = ROOT / "CHANGELOG.md"
        sorties[chemin] = remplacer(chemin.read_text(encoding="utf-8"), "rc7", journal()).encode()
    for nom, fr in (("README.md", True), ("README.en.md", False)):
        chemin = ROOT / nom
        texte = chemin.read_text(encoding="utf-8")
        if not args.licence:
            texte = remplacer(texte, "chiffres", chiffres(fr))
            texte = remplacer(texte, "relecture", relecture(fr))
            texte = remplacer(texte, "citation", exemple_citation(fr))
            guide = ROOT / "docs" / ("DEMARRAGE.md" if fr else "GETTING-STARTED.md")
            contenu = guide.read_text(encoding="utf-8")
            sorties[guide] = remplacer(contenu, "mesures", mesures_demarrage(fr)).encode()
        sorties[chemin] = remplacer(texte, "licence", licence(fr)).encode()
    ecarts = [p for p, contenu in sorties.items() if not p.exists() or p.read_bytes() != contenu]
    if args.check and ecarts:
        noms = ", ".join(p.name for p in ecarts)
        raise SystemExit(f"Régénérer {noms} avec tools/publication/chiffres.py")
    for p in ecarts:
        p.write_bytes(sorties[p])
    if ecarts:
        print("Fichiers mis à jour", ", ".join(p.name for p in ecarts))
    else:
        print("README, guides, journal et citation vérifiés")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as erreur:
        raise SystemExit(str(erreur)) from erreur
