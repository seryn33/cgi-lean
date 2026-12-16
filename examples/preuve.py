"""Retrouver un constat et vérifier son théorème avec Lean."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("identifiant", help="par exemple HIE-01-0002")
args = parser.parse_args()

racine = Path(__file__).resolve().parents[1]
fiches = json.loads((racine / "catalogue/defauts.json").read_text(encoding="utf-8"))
fiche = next((f for f in fiches if f["id"] == args.identifiant), None)
if fiche is None:
    parser.error("Identifiant absent du catalogue")

nom = fiche["theoreme"]
attendu = "CgiLean.Catalogue." + fiche["id"].lower().replace("-", "_")
if nom != attendu or not re.fullmatch(r"CgiLean\.Catalogue\.[a-z]+_\d+_[0-9a-f]+", nom):
    parser.error("Nom de théorème inattendu")

# Lake recompile les sources modifiées et les dépendances manquantes.
subprocess.run(["lake", "--quiet", "build", "CgiLean.Catalogue:olean"], cwd=racine,
               stdout=sys.stderr, check=True)
controle = f"import CgiLean.Catalogue\n#check {nom}\n#print axioms {nom}\n"
resultat = subprocess.run(["lake", "env", "lean", "--stdin"], cwd=racine,
                          input=controle, text=True, stdout=subprocess.PIPE)
if resultat.returncode or "sorryAx" in resultat.stdout:
    sys.exit(resultat.stdout or "Échec du contrôle Lean")

print(fiche["id"], fiche["fichier_lean"])
print(resultat.stdout, end="")
