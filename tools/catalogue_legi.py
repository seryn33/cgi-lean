"""Reconstitue le complément versionné d'E3 à partir des 40 archives locales d'E2."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import tempfile

import legi
from corpus import ROOT
from fraicheur import espace, lire, ecrire
from legi_increments import charger
from legi_reader import en_vigueur
from refs import norm

LOT = ROOT / "results/fraicheur_20261213"
SORTIE = ROOT / "results/catalogue_legi_20261213.json"


def extraire(versions, diff, confirmes):
    """Contrôler aussi les débuts futurs déjà connus dans la globale de novembre."""
    jour = diff["fraicheur"][:10]
    sources, futurs, bornes = {}, defaultdict(dict), {}
    for ligne in diff["defauts"]:
        ident = ligne["id"]
        courant = confirmes.get(ident)
        if not courant and not (ligne["verdict_avant"] or "").startswith("confirme"):
            continue
        code, article = ligne["code"], norm(ligne["article"])
        source = ligne["source_apres" if courant else "source_avant"]
        version = next(v for v in versions[code][article] if v["id"] == source)
        if version["etat"] != ligne["etat_source_au_terme"] or ligne["citation"] not in version["texte"]:
            raise ValueError(f"{ident} : état ou citation non retrouvé dans le XML")
        if courant and (courant["source_sha256"] != version["sha256"] or not en_vigueur(version, jour)):
            raise ValueError(f"{ident} : version source incohérente")
        sources[source] = {k: version[k] for k in ("debut", "fin", "etat", "sha256")}
        if not courant:
            continue
        numeros = [(code, article)]
        if ligne["code_cible"]:
            numeros.append((ligne["code_cible"], norm(ligne["cible"])))
        if ligne["famille"] == "LOG":
            # La plage n'a pas d'URL propre. Conserver une version pour chaque borne active.
            for numero in ligne["citation"].removeprefix("articles ").split(" à "):
                for v in versions[code].get(norm(numero), []):
                    if en_vigueur(v, jour):
                        bornes[numero] = v["id"]
        for c, n in numeros:
            suite = [v for v in versions[c].get(n, [])
                     if jour < v["debut"] < "2999-01-01" and en_vigueur(v, v["debut"])]
            if suite:
                futurs[c][n] = [{k: v[k] for k in ("id", "debut", "fin", "etat", "sha256")}
                                for v in sorted(suite, key=lambda x: (x["debut"], x["id"]))]
    return dict(fraicheur=diff["fraicheur"], sources=sources, futurs=futurs, bornes=bornes)


def verifier_initial(fichiers, diff, bilan):
    """Revoir les citations retirées dans leur XML du 8 novembre, avant toute mise à jour."""
    avant = {v["avant"]["id"]: v["avant"] for v in bilan["changements"] if v["avant"]}
    for x in diff["defauts"]:
        if x["statut"] != "corrigé_depuis" or not (x["verdict_avant"] or "").startswith("confirme"):
            continue
        meta = avant[x["source_avant"]]
        chemin = meta["path"]
        code, _, _, contenu = legi.parse_article((chemin, fichiers[chemin]), Path("."))
        v = json.loads(contenu)
        if (code != x["code"] or v["sha256"] != meta["sha256"] or v["id"] != x["source_avant"]
                or not en_vigueur(v, diff["fraicheur_initiale"][:10]) or x["citation"] not in v["texte"]):
            raise ValueError(f"{x['id']} : source initiale incohérente")


def construire(dossier, sortie):
    espace(ROOT)
    diff = lire(LOT.parent / "diff_fraicheur_20261213.json")
    bilan = lire(LOT / "bilan.json")
    fichiers, manifeste = charger(dossier, apres_globale=lambda xml: verifier_initial(xml, diff, bilan))
    if manifeste != lire(LOT / "archives.json"):
        raise ValueError("Le lot LEGI diffère du manifeste E2")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".legi-e3-") as tmp:
        chemin = Path(tmp) / "versions.json"
        legi.extract(Path("."), sorted(fichiers.items()), chemin, 6)
        versions = lire(chemin)
    confirmes = {r["id"]: r for r in lire(LOT / "confirmed.json")}
    resultat = extraire(versions, diff, confirmes)
    ecrire(sortie, resultat, 2)
    print(len(resultat["sources"]), "versions sources contrôlées dans le lot E2")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--legi", type=Path, required=True, help="Dossier de la globale et des incréments")
    cli.add_argument("--sortie", type=Path, default=SORTIE)
    args = cli.parse_args()
    construire(args.legi, args.sortie)
