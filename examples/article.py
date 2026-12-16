"""Extraire les constats de statut actif pour un article source."""
import argparse
from collections import Counter
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("code", help="code source, par exemple an2")
parser.add_argument("article", help="désignation exacte, par exemple « 286 I »")
args = parser.parse_args()

catalogue = Path(__file__).resolve().parents[1] / "catalogue/defauts.json"
fiches = [
    fiche for fiche in json.loads(catalogue.read_text(encoding="utf-8"))
    if fiche["code"] == args.code and fiche["article_source"] == args.article
]
actives = [fiche for fiche in fiches if fiche["statut"] == "actif"]
if not fiches:
    print("Désignation introuvable dans le catalogue. Vérifiez le code et la désignation exacte.")
elif not actives:
    libelles = {
        "vigueur_differee": "avec date future",
        "ecarte": "écartée{s} après relecture",
        "corrige_depuis": "corrigée{s} depuis",
    }
    effectifs = Counter(fiche["statut"] for fiche in fiches)
    details = []
    for statut, nombre in effectifs.items():
        pluriel = "s" if nombre > 1 else ""
        details.append(f"{nombre} fiche{pluriel} " + libelles[statut].format(s=pluriel))
    print("Aucune fiche active pour cet article. Le catalogue contient", " et ".join(details) + ".")
else:
    for fiche in actives:
        print(fiche["id"], fiche["description"])
