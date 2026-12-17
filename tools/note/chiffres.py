"""Chiffres publiables, calculés hors ligne à partir des états figés du dépôt."""
from collections import Counter
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.note import controles, releve
from tools.publication import inserer_explications as revue
from tools.publication.chiffres import VERSION

JSON = ROOT / "docs/note/chiffres.json"
SELECTION = ROOT / "catalogue/echantillon.csv"
CODES = dict(cgi="CGI", an1="Annexe I", an2="Annexe II", an3="Annexe III",
             an4="Annexe IV", lpf="LPF")
STATUTS = dict(actif="Actif", vigueur_differee="Maintenu avec date future",
               ecarte="Écarté", corrige_depuis="Corrigé depuis")


def lire(path):
    return json.loads((ROOT / path).read_bytes())


def unique(valeurs):
    valeur, = set(valeurs)
    return valeur


def date_fr(iso):
    return datetime.fromisoformat(iso).strftime("%d/%m/%Y")


def repartition(lignes):
    return dict(n=len(lignes), classes=Counter(r["classe"] for r in lignes),
                statuts=Counter(r["statut"] for r in lignes),
                codes=Counter(r["code"] for r in lignes),
                croisement={c: Counter(r["statut"] for r in lignes if r["classe"] == c)
                            for c in sorted({r["classe"] for r in lignes})})


def echantillon(index, confirmations, arrete, derogation):
    with SELECTION.open(encoding="utf-8", newline="") as f:
        ids = [row["id"] for row in csv.DictReader(f)]
    explications = lire("tools/note/explications.json")
    # Bornes textuelles choisies pour garder un passage continu du contexte XML.
    bornes = lire("tools/note/passages.json")
    if len(set(ids)) != len(ids) or set(ids) != set(explications) or set(ids) != set(bornes):
        raise ValueError("Sélection, extraits et explications désynchronisés")
    # La sélection est antérieure à la décision sur la dérogation. Garder la fiche à sa place.
    if {i for i in ids if index[i]["statut"] not in {"actif", "vigueur_differee"}} != {derogation["id"]}:
        raise ValueError("Revoir les statuts de la sélection de relecture")
    fiches = []
    for ident in ids:
        r, preuve = index[ident], confirmations[ident]
        contexte = preuve["context"]
        debut, fin = bornes[ident]
        i = contexte.index(debut)
        j = contexte.index(fin, i) + len(fin)
        texte = contexte[i:j]
        if (preuve["source_id"] != r["version_source"] or preuve["quote"] != r["extrait"]
                or r["extrait"] not in texte or "[…]" in texte or len(texte.split()) > 60):
            raise ValueError(f"Vérifier le passage de {ident}")
        if re.search(r"\d", explications[ident]):
            raise ValueError(f"Nombre littéral dans le brouillon de {ident}")
        champs = dict(r, arrete=arrete, derogation=derogation,
                      debut_futur=date_fr(r["debut_futur"]) if r["debut_futur"] else "")
        if (not r["url_cible"]) != (r["classe"] == "TMP"):
            raise ValueError(f"Aucune version liée pour {ident}")
        fiches.append(dict(**r, passage=texte, explication=explications[ident].format_map(champs)))
    # Budget de lecture éditoriale, une demi-minute par fiche, hors consultation web.
    selection = repartition(fiches)
    return dict(**selection, fiches=fiches, minutes=(len(fiches)+1) // 2,
                maintenus=selection["statuts"]["actif"] + selection["statuts"]["vigueur_differee"],
                mots=sum(len(f[k].split()) for f in fiches for k in ("passage", "explication")))


def bilan_preuves(lot, confirmations, fin):
    with (ROOT / lot / "proved.csv").open(encoding="utf-8", newline="") as flux:
        preuves = list(csv.DictReader(flux))
    ids = {r["id"] for r in preuves}
    communes = ids.intersection(confirmations)
    if (len(ids) != len(preuves) or any(r["basis"] != "proved" for r in preuves)
            or communes != {k for k, r in confirmations.items() if r["basis"] == "proved"}
            or communes != {r["id"] for r in preuves if r["screen"] == "confirme_double"}
            or len(communes) != fin["confirmes_prouves"]
            or confirmations.keys() - ids != {k for k, r in confirmations.items() if r["basis"] == "reading"}):
        raise ValueError("Écart entre les preuves et les confirmations du bilan daté")
    incertain, = ids - communes
    if {r["id"] for r in preuves if r["screen"] == "incertain"} != {incertain}:
        raise ValueError("Statut inattendu pour la preuve hors confirmations")
    return dict(total=len(preuves), incertain=incertain, lectures=len(confirmations) - len(communes))


def calculer():
    catalogue = lire("catalogue/defauts.json")
    index = {x["id"]: x for x in catalogue}
    horodatage = unique(r["fraicheur"] for r in catalogue)
    date = datetime.fromisoformat(horodatage)
    suffixe = date.strftime("%Y%m%d")
    lot = Path("results") / ("fraicheur_" + suffixe)
    bilan = lire(lot / "bilan.json")
    diff = lire(f"results/diff_fraicheur_{suffixe}.json")
    manifeste = lire(lot / "archives.json")
    archives = manifeste["archives"]
    debut, fin = bilan["initial"], bilan["final"]
    if (unique(x["fraicheur"] for x in (bilan, fin, manifeste, diff)) != horodatage
            or debut["fraicheur"] != diff["fraicheur_initiale"]
            or not archives[0]["nom"].startswith("Freemium_legi_global_")
            or archives[-1]["nom"] != date.strftime("LEGI_%Y%m%d-%H%M%S.tar.gz")
            or len({a["nom"] for a in archives}) != len(archives)):
        raise ValueError("Livraisons LEGI incohérentes")
    comptes = {}
    for nom, champ in (("tous", "compteurs"), ("retenus", "confirmes")):
        lignes = [r for r in diff["defauts"] if nom == "tous" or r["id"] in index]
        comptes[nom] = Counter(x["statut"] for x in lignes)
        if comptes[nom] != Counter(diff[champ]["total"]):
            raise ValueError("Compteurs du diff incohérents")
        comptes[nom].update({k: 0 for k in diff[champ]["total"]})
        comptes[nom]["total"] = len(lignes)
    ids = {x["id"] for x in diff["defauts"] if any(
        (x[k] or "").startswith("confirme") for k in ("verdict_avant", "verdict_apres"))}
    defauts = lire(lot / "faults.json")
    confirmations = {x["id"]: x for x in lire(lot / "confirmed.json")}
    if (ids != set(index) or len(index) != len(catalogue)
            or set(confirmations) != {k for k, v in index.items() if v["statut"] != "corrige_depuis"}
            or len(confirmations) != fin["confirmes"] or len(defauts) != fin["candidats"]
            or Counter(x["screen"] for x in defauts) != fin["verdicts"]
            or len(lire(lot / "refs.json")) != fin["renvois"]):
        raise ValueError("Catalogue, verdicts et bilan divergents")
    controles_final = lire(lot / "controles_final.json")
    controles_xml = controles_final["controle_xml"]
    if len(controles_xml) != fin["controles"] or sum(r["agree"] for r in controles_xml) != fin["accords"]:
        raise ValueError("Contrôles XML incohérents")
    ecart = unique(r["id"] for r in controles_xml if not r["agree"])
    rejet, = [r for r in defauts if r["id"] == ecart and r["screen"] == "rejete"]
    if any(r["statut"] not in STATUTS for r in catalogue):
        raise ValueError("Statut de fiche inconnu")
    reclasses = [k for k, r in confirmations.items() if r["family"] != index[k]["classe"]]
    if any((confirmations[k]["family"], index[k]["classe"], index[k]["code_cible"]) !=
           ("REF", "HIE", "cgi") for k in reclasses):
        raise ValueError("Reclassement non documenté")
    divergents = sum(bool(r.get("cid_cite") and r.get("cid_attendu") and
                          r["cid_cite"] != r["cid_attendu"] and r["agree"]) for r in controles_xml)
    corr = [r for r in catalogue if r["statut"] == "corrige_depuis"]
    differe = [r for r in catalogue if r["statut"] == "vigueur_differee"]
    etats = {r["id"]: r["etat_source_au_terme"] for r in diff["defauts"]
             if r["statut"] == "corrigé_depuis" and r["id"] in index}
    if (etats != {r["id"]: r["etat_source"] for r in corr}
            or set(etats.values()) != {"MODIFIE", "ABROGE"}
            or any(bool(r["url_correction"]) != (etats[r["id"]] == "MODIFIE") for r in corr)):
        raise ValueError("État des corrections non confirmé par le diff")
    modifie = [r for r in corr if r["etat_source"] == "MODIFIE"]
    borne = max(r["fin_source"] for r in differe if r["fin_source"])
    acte = unique(r["acte_correcteur"] for r in corr)
    fichier = unique(r["fichier_lean"] for r in catalogue)
    theoremes = re.findall(r"^theorem (\w+) ", (ROOT / fichier).read_text(), re.M)
    if (len(theoremes) != len(catalogue)
            or {"CgiLean.Catalogue." + t for t in theoremes} != {r["theoreme"] for r in catalogue}):
        raise ValueError("Théorèmes individuels incohérents")
    cas = lire("results/relecture_cibles_divergentes.json")["cas"]
    # Le relevé historique précède les décisions de relecture du catalogue.
    retenus = {i for i, r in index.items() if r["statut"] in {"actif", "vigueur_differee"}}
    reserves = dict(
        texte_incertain=unique(i for i, r in cas.items() if i in retenus and r["classement"] == "parent incertain"),
        versions_introuvables=sorted(i for i, r in cas.items() if i in retenus and r["classement"] == "version invérifiable"))
    # Références relevées lors de la vérification LEGI par le pilotage.
    faux = index["REF-01-0059"]
    if faux["statut"] != "ecarte" or faux["version_source"] != "LEGIARTI000053543390":
        raise ValueError("Revoir le cas de numérotation dans la note")
    lecture = dict(id=faux["id"], source=faux["article_source"], version=faux["version_source"],
        debut=date_fr(faux["debut_source"]), numero=cas[faux["id"]]["cible"],
        cible=faux["cible"], version_cible=faux["version_cible"], debut_cible="06/06/2015",
        fin_cible="01/01/2999", voisin="LEGIARTI000030783682", tourisme="L441-1",
        precedent="LEGIARTI000030021470", debut_precedent="01/01/2015")
    historique = index["REF-01-0024"]
    preuve = controles_final["preuves"][historique["id"]]
    controle, = [r for r in controles_xml if r["id"] == historique["id"]]
    if (historique["statut"] != "ecarte" or historique["reserve"] or controle["dila_citation_link"]
            or not preuve["source_id"] == historique["version_source"] == "LEGIARTI000034596360"
            or not preuve["id"] == historique["version_cible"] == "LEGIARTI000006312331"
            or (preuve["etat"], preuve["fin"]) != ("ABROGE", "2011-01-01")):
        raise ValueError("Revoir la dérogation historique dans la note")
    derogation = dict(id=historique["id"], source=historique["article_source"],
        version=historique["version_source"], debut=date_fr(historique["debut_source"]),
        cible=historique["cible"], version_cible=historique["version_cible"],
        debut_cible="31/03/2000", fin_cible=date_fr(preuve["fin"]), annee=2010)
    observation = cas[reserves["texte_incertain"]]["observations"][date.date().isoformat()]
    article, = [v for v in observation["versions"]["JORFTEXT000000864438"] if v["en_vigueur"]]
    arrete = dict(date="14 juin 1982", version=article["id"],
                  debut=date_fr(article["debut"]), fin=date_fr(article["fin"]))
    bilan_catalogue = dict(**repartition(catalogue), reserves=reserves,
        maintenus=len(retenus), lecture=lecture, derogation=derogation, arrete=arrete,
        reclasses=len(reclasses), accords_divergents=divergents,
        fin_source=sum(bool(r["fin_source"]) for r in differe),
        debut_cible=sum(r["objet_futur"] == "cible" for r in differe),
        modifie=len(modifie), abroge=sum(etat == "ABROGE" for etat in etats.values()),
        borne=date_fr(borne), occurrences_borne=sum(r["fin_source"] == borne for r in differe),
        decret=re.search(r"\d+-\d+", acte)[0], url_acte=unique(r["url_acte"] for r in corr),
        effet=date_fr(unique(r["date_effet_correction"] for r in corr)),
        exemple=modifie[0], theoremes=len(theoremes))
    corpus = lire("data/corpus.json")
    renvois = lire("data/refs.json")
    articles = {(a["code"], a["stem"]) for a in corpus["articles"]}
    regles = lire("results/rules_stats.json")
    lock = lire("data/inputs.lock.json")
    if (lock["france_law_commit"] != corpus["france_law_commit"]
            or not renvois or any((r["src_code"], r["src"]) not in articles for r in renvois)
            or regles["units_typed"] + regles["units_untyped"] != regles["units_in_force"]
            or regles["units_in_force"] > regles["units"]
            or sum(regles["categories"].values()) != regles["units_in_force"]):
        raise ValueError("Compteurs historiques incohérents")
    typage = controles.calculer(ROOT)
    # La série de production s’arrête à v30, même après la lecture expérimentale v31.
    revisions = lire("results/rules_corrections_v30.json")
    provenances = regles["v6"]["main_by_basis"]
    typage["principales"] = revisions["principales"]
    typage["elements"] = revisions["elements"]
    typage["baremes_hors_grille"] = revisions["baremes_hors_grille"]
    typage["regles"] = typage["principales"] + typage["elements"] + typage["baremes_hors_grille"]
    # Les entrées de lecture comprennent aussi les passages sans prescription.
    typage["lectures_directes"] = provenances["lecture_directe"]
    typage["autres_principales"] = sum(provenances[k] for k in ("lecture", "apprentissage", "lecture_sans_regle"))
    if (typage["regles"] != regles["rules"]
            or typage["principales"] != typage["lectures_directes"] + typage["autres_principales"]
            or typage["elements"] != regles["categories"]["enumeration"]
            or typage["baremes_hors_grille"] != regles["categories"]["tableau"]
            or typage["baremes_hors_grille"] != regles["by_kind"]["bareme"]
            or revisions["entrees_directes"] - revisions["par_statut"]["hors prescription"] != typage["lectures_directes"]
            or any(t["eligibles"] + t["exclus"] != typage["lectures_directes"] for t in typage["tirages"])
            or revisions["changements"] != sum(revisions["transitions"].values())):
        raise ValueError("Totaux des règles de production incohérents")
    if revue.NB_CONTROLES != len(lire("tools/note/passages.json")):
        raise ValueError("Échantillon et protocole de relecture divergents")
    publication = dict(version=VERSION, explications=revue.NB_EXPLICATIONS, seuil=revue.SEUIL,
        substitution=114, reserves_297=2, calc=94, lint=106, catalogue_distincts=245,
        conforme_ia=24, ecarts_ia=4, indetermine_ia=2)
    typage["decalage"] = lire("results/rules_control_v15_analyse.json")["controle"].split(",")[0]
    typage["heuristique"] = lire("results/rules_control_v23_analyse.json")["controle"]
    python = f"python{sys.version_info.major}"
    return dict(python=python, publication=publication, externe=revue.charger(ROOT),
                legi=dict(fraicheur=horodatage, date=date_fr(horodatage),
                    instant=date.strftime("%d/%m/%Y %H:%M:%S"), suffixe=suffixe,
                    origine=date_fr(debut["fraicheur"]), initial=debut, final=fin,
                    globale=archives[0]["nom"], increments=len(archives[1:]),
                    licence=re.search(r"Licence Ouverte [\d.]+", lock["source_licence"])[0],
                    preuves=bilan_preuves(lot, confirmations, fin),
                    rejet={k: rejet[k] for k in ("id", "article", "target")}),
                historique=dict(articles=len(corpus["articles"]), codes=len(corpus["codes"]),
                    renvois=len(renvois), unites=regles["units"],
                    date=date_fr(lock["france_law_commit_date"]), revision=corpus["france_law_commit"][:10]),
                catalogue=bilan_catalogue, diff=comptes, controles=typage, lean=releve.calculer(),
                echantillon=echantillon(index, confirmations, arrete, derogation))


def typage_scores(chiffres):
    t = chiffres["controles"]
    yield t["cumul_strict"]
    groupes = [g for tirage in t["tirages"] for g in tirage["groupes"].values()]
    for ligne in t["historique"] + groupes:
        yield ligne["strict"]
        yield ligne["compatible"]


def ecrire():
    chiffres = calculer()
    # La pagination dépend du découpage éditorial, pas du moteur d'impression.
    from tools.note.editions import documents
    chiffres["pages"] = {nom: list(range(1, len(doc["pages"])+1))
                         for nom, doc in documents(chiffres).items()}
    JSON.parent.mkdir(exist_ok=True, parents=True)
    JSON.write_text(json.dumps(chiffres, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


if __name__ == "__main__":
    ecrire()
