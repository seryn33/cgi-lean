"""Relecture documentaire des cibles. Rejouer sur la globale et les incréments LEGI."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from catalogue_balayage import balayage, occurrences
from catalogue_lean import nom
from corpus import ROOT
from legi import corps_xml
from legi_increments import charger
from legi_reader import en_vigueur
from second_check import CID, nn

SORTIE = "relecture_cibles_divergentes.json"
ARRETE = "JORFTEXT000000864438"
CREATION = "JORFTEXT000043965194"
TEXTES = {**CID, ARRETE: ARRETE, CREATION: CREATION}
# Le texte du motif est une lecture éditoriale. Les ancrages, liens, périodes,
# états, versions et positions sont contrôlés de nouveau à chaque génération.
LECTURES = {
    "REF-01-0128": ("cgi", "les obligations mentionnées à l'article 614",
                    "Le IX rattache les formalités d’enlèvement au CGI. Le lien de novembre et l’article 286 J, XI, confirment cette lecture. Le lien n’est plus renseigné en décembre."),
    "REF-01-0139": ("cgi", "8° A ne pas sous-traiter les missions prévues à l'article 1649 quater H",
                    "Le 8° traite des missions des associations agréées. Le lien et le contenu du H du CGI corroborent la cible implicite."),
    "REF-01-0141": ("cgi", "centre de gestion mentionné à l'article 1649 quater C",
                    "Le paragraphe rattache K ter et F au même code, le CGI nommé en ouverture. Le C traite des centres de gestion."),
    "REF-01-0142": ("cgi", "article 1649 quater L précité n'atteint pas mille",
                    "Le seuil de renouvellement renvoie au L du CGI nommé avec M en ouverture."),
    "REF-01-0143": ("cgi", "article 1649 quater L précité, le professionnel justifie",
                    "La mission de l’établissement secondaire reprend le L du CGI nommé avec M en ouverture."),
    "REF-01-0144": ("cgi", "contrôles prévus à l'article 1649 quater L précité",
                    "Les contrôles confiés à cet établissement reprennent le même L du CGI."),
    "REF-01-0145": ("cgi", "conditions de l'article 1649 quater L précité",
                    "Le paragraphe précédent rattache L au même code que l’article 158, le CGI."),
    "REF-01-0164": (ARRETE, "(1) Arrêté du 14 juin 1982, art. 4",
                    "La note nomme l’arrêté. Son article 4 énumère les destinataires habilités à consulter le fichier des comptes bancaires."),
    "REF-01-0176": ("cgi", "lettre A pour accises au titre de l'article 302 D précité",
                    "Le II, 1° nomme expressément le CGI avant le a) qui reprend le même article."),
    "HIE-01-0099": ("an3", "article 9 de ladite annexe",
                    "L’article 4 de l’annexe III est nommé plus haut. L’article 9 de cette annexe traite du calcul des provisions."),
    "REF-01-0064": (None, "article 217 undecies et 66 % de la réduction d'impôt",
                    "Le taux rétrocédé au locataire est de 66 %. La citation extraite s’arrête avant le signe %. Aucun renvoi à un article 66."),
}
ANTECEDENTS = {
    "371 Z quater": "article 1649 quater K ter du code général des impôts",
    "371 bis C bis": "articles 1649 quater L et 1649 quater M du code général des impôts",
    "371 bis D": "article 1649 quater L du même code",
    "50-00 G": "Conformément au III de l'article 302 D du code général des impôts",
    "1": "article 4 de l'annexe III au code général des impôts",
}
COMPLEMENTS = {
    "REF-01-0059": ("version invérifiable", "Le parent concorde. Version liée introuvable pour 1594.", []),
    "REF-01-0060": ("version invérifiable", "Le parent concorde. Version liée introuvable pour 1666.", []),
    "REF-01-0125": ("cible concordante", "L’article 264 de l’annexe II traitait du remboursement forfaitaire. Le NOTA de la source déclare ces mots sans objet.", ["cgi"]),
    "REF-01-0127": ("cible concordante", "Le libellé CGIAN2 281 et le précompte sur remise concordent avec l’annexe II.", ["cgi"]),
    "REF-01-0165": ("parent incertain", "Parent incertain. L’article 2 de l’annexe IV visait des provisions. Celui de l’arrêté de création traite de communications sécurisées. Celui de 1982 décrit le traitement, sans lien CITATION décisif.", [ARRETE, CREATION]),
}


def lire(path):
    return json.loads(path.read_bytes())


def version(xml, jour):
    meta = xml.find(".//META_ARTICLE")
    v = dict(id=xml.findtext(".//META_COMMUN/ID"), debut=meta.findtext("DATE_DEBUT"),
             fin=meta.findtext("DATE_FIN"), etat=meta.findtext("ETAT"))
    return dict(v, en_vigueur=en_vigueur(v, jour))


def observer(fichiers, controle, cas, pos, notes):
    jour = controle["etat"][:10]
    mesures = {x["id"]: x for x in controle["controle_xml"]}
    sources = {mesures[i]["source_id"] for i in cas.keys() | notes}
    ids = {Path(p).stem for p in fichiers}
    demandes = {(TEXTES[c], nn(x["cible"])) for x in cas.values() for c in x["candidats"]}
    index, textes = defaultdict(list), {}
    for chemin, brut in fichiers.items():
        ident = Path(chemin).stem
        xml = ET.fromstring(brut)
        if ident in sources:
            textes[ident] = (xml, sha256(brut).hexdigest())
        cle = xml.find(".//CONTEXTE/TEXTE").get("cid"), nn(xml.findtext(".//META_ARTICLE/NUM"))
        if cle in demandes:
            index[cle].append(version(xml, jour))
    for ident in notes:
        xml, _ = textes[mesures[ident]["source_id"]]
        if "sans objet" not in corps_xml(xml.find(".//NOTA/CONTENU")):
            raise ValueError(f"{ident} : note à relire")
    for ident, x in cas.items():
        m = mesures[ident]
        xml, empreinte = textes[m["source_id"]]
        corps = corps_xml(xml.find(".//BLOC_TEXTUEL/CONTENU"))
        if (not version(xml, jour)["en_vigueur"] or xml.findtext(".//META_ARTICLE/NUM") != x["article"]
                or xml.find(".//CONTEXTE/TEXTE").get("cid") != CID[x["code"]]):
            raise ValueError(f"{ident} : source inattendue")
        if ident in LECTURES:
            ancre = LECTURES[ident][1]
            if corps.count(ancre) != 1:
                raise ValueError(f"{ident} : passage à relire")
            debut = corps.index(ancre) + ancre.index(x["extrait"])
            x["passage_verifie"] = ancre
            antecedent = ANTECEDENTS.get(x["article"])
            if antecedent:
                if antecedent not in corps[:debut]:
                    raise ValueError(f"{ident} : antécédent absent")
                x["antecedent"] = antecedent
        else:
            debut = corps.index(x["extrait"])
        if jour == "2026-12-13" and debut != pos[ident]:
            raise ValueError(f"{ident} : mauvaise occurrence")
        liens = [dict(cid=l.get("cidtexte"), id=l.get("id"), libelle=l.text)
                 for l in xml.findall(".//LIENS/LIEN")
                 if l.get("sens") == "source" and l.get("typelien") == "CITATION"
                 and (nn(l.get("num")) == nn(x["cible"]) or
                      (not l.get("num") and l.text == "CGIAN2 " + x["cible"]))]
        lien = next((l for l in liens if l["id"]), {})
        if lien.get("id") != m["dila_citation_link"] or lien.get("cid") != m.get("cid_cite"):
            raise ValueError(f"{ident} : CITATION incompatible")
        series = {c: sorted(index[TEXTES[c], nn(x["cible"])], key=lambda v: (v["debut"], v["id"]))
                  for c in x["candidats"]}
        if len(series[x["code_initial"]]) != m["target_versions"]:
            raise ValueError(f"{ident} : inventaire différent du contrôle")
        retrouvee = any(v["id"] == lien.get("id") for vs in series.values() for v in vs)
        if retrouvee != (lien.get("id") in ids):
            raise ValueError(f"{ident} : version liée sous un autre numéro ou texte")
        observation = dict(source=m["source_id"], sha256_xml=empreinte, position=debut,
                           citations=liens, version_citee_retrouvee=retrouvee if lien else None,
                           agree_historique=m["agree"], versions=series)
        if ident == "REF-01-0125":
            observation["nota"] = corps_xml(xml.find(".//NOTA/CONTENU"))
        x["observations"][jour] = observation


def conclure(ident, x):
    if ident not in LECTURES:
        return
    code = x["code_retenu"]
    if code is None:
        x.update(classement="erreur de découpage", decision="écarté", version_retenue=None)
        return
    parents = {l["cid"] for o in x["observations"].values() for l in o["citations"]}
    if parents != {TEXTES[code]}:
        raise ValueError(f"{ident} : parent à relire")
    x["classement"] = "cible différente"
    for jour, observation in x["observations"].items():
        vs = observation["versions"][code]
        vivantes = [v for v in vs if v["en_vigueur"]]
        if code == "cgi":
            cible = max((v for v in vs if v["fin"] <= jour), key=lambda v: v["fin"])
            if vivantes or cible["etat"] != "ABROGE":
                raise ValueError(f"{ident} : abrogation à revoir")
            decision = "maintenu"
        else:
            cible, = vivantes
            decision = "rejet maintenu" if ident == "HIE-01-0099" else "écarté"
        if x.get("version_retenue", cible["id"]) != cible["id"]:
            raise ValueError(f"{ident} : la version retenue varie entre les deux dates")
        x.update(decision=decision, version_retenue=cible["id"])


def construire(dossier, resultats):
    lot = resultats / "fraicheur_20261213"
    initial, final = (lire(lot / f"controles_{t}.json") for t in ("initial", "final"))
    diff = lire(resultats / "diff_fraicheur_20261213.json")
    fiches = {r["id"]: r for r in lire(lot / "faults.json")}
    divergences = {m["id"] for etat in (initial, final) for m in etat["controle_xml"]
                   if m.get("cid_cite") != m.get("cid_attendu")}
    if divergences != {i for i, (c, _, _) in LECTURES.items() if c}:
        raise ValueError("Liste de divergences à revoir")
    cas = {}
    for r in diff["defauts"]:
        i = r["id"]
        if i not in LECTURES and i not in COMPLEMENTS:
            continue
        candidats = [r["code_cible"]]
        if i in LECTURES:
            code, _, motif = LECTURES[i]
            if code:
                candidats.append(code)
        else:
            classement, motif, autres = COMPLEMENTS[i]
            candidats.extend(autres)
            code = None
        preuve = None if i == "HIE-01-0099" else nom(i)
        x = dict(code=r["code"], article=r["article"], extrait=r["citation"],
                 contexte=fiches[i]["context"], code_initial=r["code_cible"], cible=r["cible"],
                 cid_attendu=CID[r["code_cible"]], candidats=candidats,
                 verdict_registre=r["verdict_apres"], motif=motif, theoreme=preuve, observations={})
        if i in LECTURES:
            x.update(code_retenu=code, cid_retenu=TEXTES.get(code))
        else:
            x.update(decision="sans changement", classement=classement)
        cas[i] = x
    pos = {x["id"]: r["pos"] for x, r in occurrences(lot)}
    examen = balayage(resultats.parent)
    notas = examen["relecture_textuelle"]["notes_XML"]
    notes = set(notas["mots_du_renvoi"] + notas["article_source"])
    # Étendre la sélection aux arrêtés, aux sources des notes et à chaque ID cité.
    # Cela permet de repérer une version même si son chemin ne relève pas du code attendu.
    selection = {TEXTES[c] for x in cas.values() for c in x["candidats"]}
    selection.update(CID[fiches[i]["code"]] for i in cas.keys() | notes)
    selection.update(m["dila_citation_link"] for etat in (initial, final) for m in etat["controle_xml"]
                     if m["id"] in cas and m.get("dila_citation_link"))
    fichiers, manifeste = charger(dossier, selection=re.compile("|".join(sorted(selection)).encode()),
                                  apres_globale=lambda xml: observer(xml, initial, cas, pos, notes))

    def empreintes(m):
        return [(a["nom"], a["sha256"]) for a in m["archives"]]
    if empreintes(manifeste) != empreintes(lire(lot / "archives.json")):
        raise ValueError("Archives LEGI différentes du lot daté")
    observer(fichiers, final, cas, pos, notes)
    for i, x in cas.items():
        conclure(i, x)
        x["portee_lean"] = ("aucune confirmation" if not x["theoreme"] else "source seule"
                            if x["decision"] == "écarté" else "source et absence dans l’index cible")
    resultat = dict(fraicheur=diff["fraicheur"], manifeste="fraicheur_20261213/archives.json",
                    methode="Positions en caractères, origine zéro, dans le corps normalisé par legi.corps_xml. "
                            "Début inclus, fin exclue. Les liens CITATION portent sur l’article entier. "
                            "Une version liée introuvable ne suffit pas à établir l’absence du numéro.",
                    cas=cas, balayage=examen)
    (resultats / SORTIE).write_text(json.dumps(resultat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--legi", type=Path, required=True)
    construire(cli.parse_args().legi, ROOT / "results")
