"""Construit le catalogue et ses preuves à partir des sorties versionnées, hors ligne."""
import argparse
from collections import Counter
import csv
from datetime import date
import io
import json
from pathlib import Path
import re

import catalogue_lean
from catalogue_balayage import occurrences
from catalogue_csv import ligne_csv
from catalogue_lean import ANNEE_2010, CIBLE_1594, CIBLE_1609
from catalogue_cibles import ARRETE, CREATION, SORTIE
from corpus import ROOT
from legi_reader import en_vigueur
from refs import norm

LOT = ROOT / "results/fraicheur_20261213"
URL = "https://www.legifrance.gouv.fr"
CODES = {"cgi": "du CGI", "lpf": "du LPF", "an1": "de l’annexe I du CGI",
         "an2": "de l’annexe II du CGI", "an3": "de l’annexe III du CGI",
         "an4": "de l’annexe IV du CGI"}
CLASSES = {
    "REF": ("Renvoi sans cible en vigueur", "Reference with no target in force"),
    "HIE": ("Renvoi d’une annexe au CGI sans cible en vigueur",
            "Reference from an annex to the CGI with no target in force on the observation date"),
    "TMP": ("Échéance passée", "Past deadline"),
    "LOG": ("Plage d’articles inversée", "Reversed article range"),
}
PORTEES = {
    "REF": "La source figure dans son index au constat. La cible est absente de l’index du code visé, même après retrait des tirets.",
    "TMP": "Source présente et échéance antérieure au constat.",
    "LOG": "Source présente, suffixes en ordre décroissant, borne de départ présente et borne d’arrivée absente.",
}
CHAMPS_REVUE = ("id", "statut_aujourdhui", "passage", "permalien", "date_consultation", "remarque")


def lire(nom):
    return json.loads((LOT / nom).read_text(encoding="utf-8"))


def article(version, jour=None):
    if not version:
        return None
    return f"{URL}/codes/article_lc/{version}" + (f"/{jour}" if jour else "")


def date_fr(jour):
    return date.fromisoformat(jour).strftime("%d/%m/%Y")


def periode_vigueur(version):
    debut = date_fr(version["debut"])
    if version["fin"] == "2999-01-01":
        return f"depuis le {debut}, fin non renseignée"
    return f"du {debut} au {date_fr(version['fin'])} exclu"


def cible(ligne, fiche, controles, complement, version):
    ident, classe = ligne["id"], ligne["famille"]
    if classe == "TMP":
        return None, fiche["date"], None
    if classe == "LOG":
        plage = ligne["citation"].removeprefix("articles ")
        debut, fin = plage.split(" à ")
        if fin in complement["bornes"]:
            raise ValueError(f"{ident} : borne finale en vigueur")
        return ligne["code"], plage, complement["bornes"][debut]
    preuve = controles["preuves"][ident]
    if (preuve["legi"] not in ("mort", "absent") or not preuve["quote_in_official_text"]
            or preuve["source_id"] != version):
        raise ValueError(f"{ident} : contrôle XML incompatible")
    return ligne["code_cible"], ligne["cible"], preuve.get("id")


def description(ligne, fiche, numero, jour):
    source = f"l’article {ligne['article']} {CODES[ligne['code']]}"
    if ligne["famille"] == "TMP":
        return f"Au {date_fr(jour)}, {source} mentionne encore l’échéance du {date_fr(numero)}."
    if ligne["famille"] == "LOG":
        a, b = numero.split(" à ")
        return f"La note de {source} cite la plage de {a} à {b} dans l’ordre alphabétique décroissant."
    endroit = "la note de " if fiche.get("in_editor_note") else ""
    return (f"Au {date_fr(jour)}, le renvoi de {endroit}{source} vers l’article {numero} "
            f"{CODES[ligne['code_cible']]} n’a pas de cible en vigueur dans le corpus.")


def prochaine_version(futurs, ligne, cas=None):
    choix = []
    for objet, code, numero in (("source", ligne["code"], ligne["article"]),
                                ("cible", ligne["code_cible"], ligne["cible"])):
        if code:
            versions = futurs.get(code, {}).get(norm(numero), [])
            if objet == "cible" and cas and cas["decision"] == "maintenu":
                # L’ancien complément a pu omettre la cible du texte rectifié.
                jour = ligne["fraicheur"][:10]
                versions = [v for v in cas["observations"][jour]["versions"][code]
                            if jour < v["debut"] < "2999-01-01" and en_vigueur(v, v["debut"])]
            for v in versions:
                choix.append((v["debut"], objet, v["id"]))
    return min(choix, default=(None, None, None))


def revoir(x, fiche, relecture, jour):
    """Séparer les cas réexaminés des sorties historiques, conservées à l’identique."""
    cas = relecture["cas"].get(x["id"])
    if not cas:
        return x, None
    observation = cas["observations"][jour]
    if (cas["code_initial"] != x["code_cible"] or cas["cible"] != x["cible"]
            or observation["sha256_xml"] != fiche["source_sha256"]
            or cas["extrait"] != x["citation"] or observation["source"] != fiche["source_id"]):
        raise ValueError(f"{x['id']} : relecture incompatible avec la fiche")
    if x["id"] == "REF-01-0059":
        # Le registre porte sur le numéro tronqué. Conserver son observation intacte.
        if (cas["decision"] != "sans changement" or x["cible"] != "1594"
                or observation["source"] != "LEGIARTI000053543390"
                or "au I bis de l'article 1594" not in cas["contexte"]
                or observation["versions"]["cgi"] or not en_vigueur(CIBLE_1594, jour)):
            raise ValueError("REF-01-0059 : renvoi à relire")
        return dict(x, cible=CIBLE_1594["article"]), dict(
            cas, decision="écarté", code_retenu="cgi", version_retenue=CIBLE_1594["id"])
    if cas["decision"] == "maintenu":
        code = cas["code_retenu"]
        versions = observation["versions"][code]
        if (code != "cgi" or any(v["en_vigueur"] for v in versions)
                or not any(v["id"] == cas["version_retenue"] and v["etat"] == "ABROGE"
                           and v["fin"] <= jour for v in versions)):
            raise ValueError(f"{x['id']} : absence à vérifier dans le CGI")
        return dict(x, code_cible=code, famille="HIE"), cas
    if cas["decision"] == "écarté":
        if cas["code_retenu"] == ARRETE:
            vivantes = [v["id"] for v in observation["versions"][ARRETE] if v["en_vigueur"]]
            if vivantes != [cas["version_retenue"]]:
                raise ValueError(f"{x['id']} : version de l’arrêté à vérifier")
        elif cas["code_retenu"] is not None or x["citation"] + " %" not in fiche["context"]:
            raise ValueError(f"{x['id']} : taux à vérifier")
    elif cas["decision"] != "sans changement":
        raise ValueError(f"{x['id']} : décision de relecture inattendue")
    return x, cas


def construire():
    diff = lire("../diff_fraicheur_20261213.json")
    bilan = lire("bilan.json")
    relecture = lire("../" + SORTIE)
    positions = {x["id"]: str(r["pos"]) for x, r in occurrences(LOT)}
    notes = relecture["balayage"]["relecture_textuelle"]["notes_XML"]
    complement = lire("../catalogue_legi_20261213.json")
    initial, final = lire("controles_initial.json"), lire("controles_final.json")
    confirmes = {r["id"]: r for r in lire("confirmed.json")}
    prouves = {r["id"] for r in lire("proved.json")}
    if any(x["fraicheur"] != diff["fraicheur"] for x in (bilan, complement, initial, final, relecture)):
        raise ValueError("Lots LEGI incompatibles")
    divergents = {m["id"] for etat in (initial, final) for m in etat["controle_xml"]
                  if m.get("cid_cite") != m.get("cid_attendu")}
    if divergents != {i for i, c in relecture["cas"].items() if c["classement"] == "cible différente"}:
        raise ValueError("Divergence de parent sans relecture concordante")
    lignes = []
    for x in sorted(diff["defauts"], key=lambda r: r["id"]):
        ident, classe = x["id"], x["famille"]
        actuel = (x["verdict_apres"] or "").startswith("confirme")
        if not actuel and not (x["verdict_avant"] or "").startswith("confirme"):
            continue
        fiche = confirmes[ident] if actuel else {}
        controle = final if actuel else initial
        jour = controle["etat"][:10]
        version = x["source_apres" if actuel else "source_avant"]
        source = complement["sources"][version]
        fin = None if source["fin"] == "2999-01-01" else source["fin"]
        if not source["debut"] <= jour < source["fin"] or not 1 <= len(x["citation"]) <= 300:
            raise ValueError(f"{ident} : intervalle ou longueur de citation incompatible")
        if actuel:
            if (fiche["source_id"] != version or fiche["source_sha256"] != source["sha256"]
                    or fiche["quote"] != x["citation"] or (ident in prouves) != (classe in ("REF", "HIE"))):
                raise ValueError(f"{ident} : divergence entre le diff et l’export final")
        elif x["statut"] != "corrigé_depuis" or not x["texte_modificateur"] or fin != x["date_effet_changement"]:
            raise ValueError(f"{ident} : disparition sans correction documentée")
        code_cible, numero, id_cible = cible(x, fiche, controle, complement, version)
        x, cas = revoir(x, fiche, relecture, jour)
        classe = x["famille"]
        ecarte = cas and cas["decision"] == "écarté"
        if cas and cas["decision"] in ("maintenu", "écarté"):
            code_cible, numero, id_cible = cas["code_retenu"], x["cible"], cas["version_retenue"]
            if not code_cible:
                numero = None
        if ident == "REF-01-0024":
            # La relecture porte sur l’année de la dérogation. Le numéro extrait est exact.
            preuve = controle["preuves"][ident]
            if (cas or version != "LEGIARTI000034596360" or source["debut"] != "2017-05-05"
                    or source["etat"] != "VIGUEUR" or x["article"] != "1640 B"
                    or "a) Par dérogation" not in fiche["context"]
                    or (code_cible, numero, id_cible) != ("cgi", CIBLE_1609["article"], CIBLE_1609["id"])
                    or any(preuve[k] != CIBLE_1609[k] for k in ("etat", "fin"))
                    or not all(en_vigueur(CIBLE_1609, j) for j in ANNEE_2010)):
                raise ValueError("REF-01-0024 : dérogation ou intervalle cible à relire")
            ecarte = True
        debut, objet, future = (prochaine_version(complement["futurs"], x, cas)
                                 if actuel and not ecarte else (None, None, None))
        if debut and debut <= jour:
            raise ValueError(f"{ident} : début futur incompatible avec le constat")
        statut = "corrige_depuis"
        if actuel:
            statut = "vigueur_differee" if debut or fin else "actif"
        acte = {} if actuel else x["texte_modificateur"]
        fr, en = CLASSES[classe]
        portee = PORTEES.get(classe, PORTEES["REF"])
        lien = article(id_cible)
        motif = motif_en = None
        if ecarte:
            statut = "ecarte"
            fr, en = "Signal écarté après relecture", "Finding excluded after review"
            portee = "Seules la présence de la source dans l’index et sa période sont vérifiées. Aucune absence de cible n’est affirmée."
            if ident == "REF-01-0024":
                portee = ("Lean vérifie la présence et la période de la source au constat, puis que le 01/01/2010 "
                          "et le 31/12/2010 appartiennent à l’intervalle fourni pour la cible. Aucune absence "
                          "de cible n’est affirmée. La provenance de cet intervalle et la lecture temporelle "
                          "du renvoi restent hors de la preuve.")
                phrase = ("Au II, 1, a) de l’article 1640 B du CGI, la dérogation « au titre de l'année 2010 » "
                          "vise l’article 1609 bis dans sa rédaction applicable cette année-là. Sa dernière version "
                          f"({id_cible}, état {CIBLE_1609['etat']}), en vigueur {periode_vigueur(CIBLE_1609)}, "
                          "couvre toute l’année 2010. L’article 108, XIX, C, 1 de la loi n° 2010-1657 "
                          "du 29 décembre 2010 de finances pour 2011 abroge l’article 1609 bis à compter "
                          "des impositions de 2011. La version de l’article 1640 B "
                          f"({version}, état {source['etat']} depuis le {date_fr(source['debut'])}) conserve "
                          "ce dispositif historique. Le contrôle documentaire par un agent IA du projet du 15/12/2026 "
                          "conclut pour le même motif « REF-01-0024, conforme à tort ». "
                          "L’exclusion repose sur cette lecture temporelle du passage, sans lien LEGI explicite.")
            elif ident == "REF-01-0059":
                if not en_vigueur(CIBLE_1594, source["debut"]):
                    raise ValueError("REF-01-0059 : intervalle cible incompatible")
                portee = ("Lean vérifie la présence et la période de la source au constat, puis que le début "
                          "de la version source et le jour du constat appartiennent à l’intervalle fourni "
                          "pour la cible. Aucune absence ni interprétation du renvoi n’est prouvée.")
                phrase = ("Au II de l’article 1840 G ter du CGI, « au I bis de l'article 1594 » se lit comme "
                          f"un renvoi à l’article {numero}, en vigueur {periode_vigueur(CIBLE_1594)}, "
                          f"donc au {date_fr(source['debut'])} et "
                          f"au {date_fr(jour)}. Cet article prévoit l’engagement d’affecter "
                          "l’immeuble à l’exploitation d’un hôtel, d’une résidence de tourisme ou d’un "
                          "village de vacances pendant huit ans. La version antérieure de 1840 G ter "
                          "(LEGIARTI000030021470, du 01/01/2015 au 21/02/2026 exclu) emploie la même formule. "
                          "Le lot LEGI ne contient aucun article 1594 seul. L’article 1594 I "
                          "(LEGIARTI000030783682) ne prévoit pas cet engagement. Les articles 1840 G ter et "
                          "1594 I bis citent tous deux l’article L441-1 du code du tourisme. Aucun lien LEGI explicite "
                          "ne relie 1840 G ter à 1594 I bis. Après l’avis à l’aveugle d’un second lecteur isolé, le pilotage "
                          "a vérifié la numérotation et le contenu qui motivent l’exclusion du signal.")
            elif code_cible == ARRETE:
                lien = f"{URL}/loda/article_lc/{id_cible}"
                phrase = ("La note de l’article 164 FC de l’annexe IV cite l’article 4 de l’arrêté "
                          "du 14 juin 1982, en vigueur au 13/12/2026. Le signal est écarté.")
            else:
                phrase = ("À l’article 199 undecies B du CGI, « 66 % de la réduction d’impôt » est un taux. "
                          "Le renvoi porte sur 217 undecies. Le signal sur un article 66 est écarté.")
        else:
            phrase = description(x, fiche, numero, jour)
            if cas and cas["classement"] == "parent incertain":
                motif = "Le texte visé par « article 2 » reste indéterminé."
                motif_en = "It remains unclear which text “Article 2” refers to."
                versions = cas["observations"][jour]["versions"]
                arrete, = [v for v in versions[ARRETE] if v["en_vigueur"]]
                creation, = [v for v in versions[CREATION] if v["en_vigueur"]]
                annexe, = [v for v in versions["an4"] if v["id"] == id_cible and v["etat"] == "PERIME"]
                fr = "Renvoi dont le texte cible reste à vérifier"
                en = "Reference with an uncertain parent text"
                portee = ("Source présente à la date du constat. Le numéro 2 manque dans l’index de "
                          "l’annexe IV. La preuve ne détermine pas le texte visé.")
                phrase = ("L’article 164 FG de l’annexe IV cite « l’article 2 » sans nommer le texte. "
                          f"L’article 2 de l’arrêté du 14 juin 1982 ({arrete['id']}, en vigueur {periode_vigueur(arrete)}) "
                          "décrit le traitement « Gestion du fichier des comptes bancaires et assimilés » "
                          "sans désigner de « responsable du traitement ». "
                          "L’arrêté du 23 août 2021 a créé l’article 164 FG par son article 1. "
                          f"Son article 2 ({creation['id']}, en vigueur {periode_vigueur(creation)}) "
                          "énumère SIENA et FIU.net. "
                          f"L’article 2 de l’annexe IV ({annexe['id']}) est périmé depuis le {date_fr(annexe['fin'])}. "
                          "Le texte visé reste indéterminé. La fiche reste active et en réserve.")
            if cas and cas["classement"] == "version invérifiable":
                motif = "La version citée par la DILA reste introuvable dans le lot."
                motif_en = "The version cited by DILA could not be found in the dataset."
                phrase += " " + motif
            if ident in notes["mots_du_renvoi"]:
                phrase += " La note XML indique que les mots du renvoi sont sans objet."
            if ident in notes["article_source"]:
                phrase += " La note XML indique que l’article source est sans objet."
        lignes.append(dict(
            id=ident, code=x["code"], article_source=x["article"], version_source=version,
            url_source=article(version, jour), etat_source=source["etat"],
            debut_source=source["debut"], fin_source=fin,
            code_cible=code_cible, cible=numero, version_cible=id_cible,
            url_cible=lien, url_cgi_associe=None,
            classe=classe, classe_fr=fr, classe_en=en,
            description=phrase, extrait=x["citation"], position=positions.get(ident),
            theoreme=catalogue_lean.nom(ident), fichier_lean=catalogue_lean.FICHIER,
            portee_preuve=portee,
            date_constat=jour, statut=statut, fraicheur=diff["fraicheur"],
            reserve=motif is not None, reserve_motif=motif, reserve_motif_en=motif_en,
            objet_futur=objet, debut_futur=debut, version_future=future, url_future=article(future, debut),
            date_effet_correction=fin if acte else None, version_correction=x["version_legi"] if acte else None,
            url_correction=article(x["source_apres"], fin) if acte else None,
            acte_correcteur=acte.get("label"), id_acte=acte.get("cid"), article_acte=acte.get("id"),
            url_acte=f"{URL}/jorf/id/{acte['cid']}" if acte else None))
    ids = {r["id"] for r in lignes}
    if (len(ids) != len(lignes) or len(ids) != sum(diff["confirmes"]["total"].values())
            or {r["id"] for r in lignes if r["statut"] != "corrige_depuis"} != set(confirmes)):
        raise ValueError("Couverture ou unicité des confirmations incorrecte")
    appliquer_annotations(lignes)
    return lignes, bilan


CHAMPS_ANNOTATIONS = ("acte_abrogation_cible", "substitution_legale", "fiche_liee")


def appliquer_annotations(lignes):
    """Ajouter les annotations éditoriales sans modifier les faits ou signatures LEGI."""
    chemin = Path(__file__).with_name("catalogue_annotations.json")
    annotations = json.loads(chemin.read_text(encoding="utf-8"))
    index = {r["id"]: r for r in lignes}
    modifies = {*CHAMPS_ANNOTATIONS, "description", "classe_fr", "classe_en",
                "reserve", "reserve_motif", "reserve_motif_en", "url_cible"}
    if not annotations.keys() <= index.keys():
        raise ValueError("Annotation sans fiche")
    for ligne in lignes:
        ligne.update(dict.fromkeys(CHAMPS_ANNOTATIONS))
        a = annotations.get(ligne["id"], {})
        if not a.keys() <= modifies or (a.get("fiche_liee") and a["fiche_liee"] not in index):
            raise ValueError(f"{ligne['id']} : annotation invalide")
        url = a.get("url_cible")
        if url and not re.fullmatch(re.escape(article(ligne["version_cible"])) + r"(/\d{4}-\d{2}-\d{2})?", url):
            raise ValueError(f"{ligne['id']} : le lien ne vise pas la version cible déclarée")
        if ligne["id"] == "REF-01-0165":
            a = dict(a, description=a["description"] + " " + ligne["description"])
        ligne.update(a)


def csv_texte(champs, lignes):
    flux = io.StringIO(newline="")
    sortie = csv.DictWriter(flux, fieldnames=champs, lineterminator="\n")
    sortie.writeheader()
    sortie.writerows(lignes)
    return flux.getvalue()


def echantillon(source, lignes, destination):
    with source.open(encoding="utf-8-sig", newline="") as f:
        ids = [r["id"] for r in csv.DictReader(f) if r["echantillon_selection"] == "oui"]
    absents = set(ids) - {r["id"] for r in lignes}
    if len(ids) != 30 or len(set(ids)) != 30 or absents:
        raise ValueError(f"Échantillon de {len(ids)} lignes, identifiants absents {sorted(absents)}")
    texte = csv_texte(CHAMPS_REVUE, ({"id": ident} for ident in ids))
    if destination.exists() and destination.read_bytes() != texte.encode("utf-8"):
        raise ValueError("Le fichier de vérification existe déjà avec un contenu différent")
    destination.write_text(texte, encoding="utf-8", newline="")


def generer(racine, selection=None):
    lignes, bilan = construire()
    dossier = racine / "catalogue"
    dossier.mkdir(parents=True, exist_ok=True)
    modele = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    donnees = json.dumps(lignes, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    statuts = Counter(r["statut"] for r in lignes)
    retenus = statuts["actif"] + statuts["vigueur_differee"]
    debut, fin = (date_fr(bilan[k]["fraicheur"][:10]) for k in ("initial", "final"))
    resume = (f"Au {fin}, le catalogue retient {retenus} constats sur {len(lignes)} fiches "
              f"({statuts['actif']} actifs et {statuts['vigueur_differee']} à vigueur différée). "
              f"Il conserve aussi les {statuts['corrige_depuis']} cas corrigés depuis le {debut} "
              f"et les {statuts['ecarte']} faux positifs écartés à la relecture.")
    modele = modele.replace("__BILAN_CATALOGUE__", resume)
    fichiers = {
        "catalogue/defauts.json": json.dumps(lignes, ensure_ascii=False, indent=2) + "\n",
        "catalogue/defauts.csv": csv_texte(lignes[0], (
            ligne_csv(r) for r in lignes
        )),
        "catalogue/index.html": modele.replace("__DEFAUTS_JSON__", donnees),
        catalogue_lean.FICHIER: catalogue_lean.generer(LOT, bilan, lignes),
    }
    for chemin, texte in fichiers.items():
        if re.search(r"\b(?:premier[s]?|first)\b|\u2014", texte, re.I):
            raise ValueError(f"Formulation à vérifier dans {chemin}")
        fichier = racine / chemin
        fichier.parent.mkdir(parents=True, exist_ok=True)
        fichier.write_text(texte, encoding="utf-8", newline="")
    if selection:
        echantillon(selection, lignes, dossier / "echantillon.csv")
    print(len(lignes), "fiches", dict(statuts))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sortie", type=Path, default=ROOT, help="Racine de sortie (catalogue/ et CgiLean/)")
    cli.add_argument("--selection", type=Path, help="CSV de sélection, pour initialiser la feuille de vérification")
    args = cli.parse_args()
    generer(args.sortie, args.selection)
