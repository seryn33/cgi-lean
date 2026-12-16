"""Recalculer les compteurs du catalogue et les effectifs par classe."""
from collections import Counter
import json
from pathlib import Path

catalogue = Path(__file__).resolve().parents[1] / "catalogue/defauts.json"
fiches = json.loads(catalogue.read_text(encoding="utf-8"))
statuts = Counter(f["statut"] for f in fiches)
classes = Counter(f["classe"] for f in fiches)

print("Total", len(fiches))
print("Actifs", statuts["actif"])
print("Corrigés depuis", statuts["corrige_depuis"])
print("Maintenus avec date future", statuts["vigueur_differee"])
print("Écartés après relecture", statuts["ecarte"])
print("Constats retenus après relecture", statuts["actif"] + statuts["vigueur_differee"])
print("Répartition des", len(fiches), "fiches par classe, cas écartés compris")
for classe, nombre in sorted(classes.items()):
    print(classe, nombre)
