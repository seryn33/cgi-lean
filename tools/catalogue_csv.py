"""Sérialisation des deux cellules structurées du catalogue."""
import json

CHAMPS_CSV_JSON = frozenset(("acte_abrogation_cible", "substitution_legale"))

def ligne_csv(r):
    return {k: (json.dumps(v, ensure_ascii=False, separators=(",", ":"))
                if v is not None and (k in CHAMPS_CSV_JSON or k == "reserve") else v)
            for k, v in r.items()}


def lire_cells_csv(ligne):
    return {k: (json.loads(v) if v else None) if k in CHAMPS_CSV_JSON else v
            for k, v in ligne.items()}

