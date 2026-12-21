"""Synthèse historique L4. Vérifier avec python3 tools/rules_errors_v12_v28.py.

La classification est une lecture des motifs et des pages, indexée par version et
rang. Aucune étiquette courante ne sert à reconstruire un résultat historique.
Pour régénérer le fichier de synthèse, ajouter --write.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

if __package__:
    from .rules_archives_l4 import chemin as resoudre_archive
else:
    from rules_archives_l4 import chemin as resoudre_archive

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/rules_errors_v12_v28.json"
# Le numéro du chantier diffère parfois de celui de la mesure.
DOSSIERS = {14: 15, 15: 16, 16: 17, 17: 18, 18: 19, 19: 20, 23: "23b"}
CODES = {
    "taux": "TX", "assiette": "AS", "exoneration": "EX", "redevable": "RD",
    "fait_generateur": "FG", "obligation": "OB", "delai": "DL", "procedure": "PR",
    "sanction": "SA", "definition": "DF", "renvoi": "RV", "renvoi_texte": "RT",
    "condition": "CD", "effet": "EF", None: "NR",
}
CLASSES = {
    "liste": "Fonction du chapeau, sous-liste, fragment ou nomenclature",
    "definition": "Notion définie, rattachement, présomption ou fiction",
    "condition": "Critère d’accès, seuil, convention ou champ d’application",
    "exoneration": "Dispense d’impôt ou de formalité, exclusion ou extension d’un régime",
    "calcul": "Assiette, taux, évaluation, répartition ou portée d’un calcul",
    "obligation": "Devoir, contenu d’une pièce, modalité ou intervention administrative",
    "faculte": "Choix ouvert, option ou demande adressée à l’administration",
    "delai": "Durée, échéance, devoir assorti d’un délai ou date de référence",
    "renvoi": "Texte d’application, régime emprunté ou simple citation",
    "sanction": "Manquement, retrait, reprise ou conséquence sans sanction",
    "imposition": "Personne tenue, exigibilité, charge ou champ de l’imposition",
    "decalage": "Rang voisin dans le lot 21, sans interprétation sémantique",
}

# Une famille dominante par désaccord. La présence d'un numéro de liste ne
# suffit pas pour classer en « liste » si le différend porte sur un autre point.
FAMILLES = {
    12: dict(obligation=[0, 3, 5, 22, 52], delai=[1], faculte=[6], condition=[10, 21],
             liste=[11, 15, 40, 50, 58], calcul=[12, 14, 25], sanction=[48, 49, 51]),
    13: dict(liste=[4, 59], calcul=[17, 31, 34, 41, 48], obligation=[21, 46],
             exoneration=[33], condition=[42]),
    14: dict(imposition=[3], obligation=[9, 23], condition=[16], calcul=[17, 28, 29, 32],
             definition=[20], delai=[27], liste=[31], sanction=[49]),
    15: dict(decalage=[0, 3, 4, 9, 18, 34, 42, 50, 57], obligation=[20, 22, 43],
             exoneration=[21], liste=[30, 38], delai=[46], faculte=[49, 58], condition=[51]),
    16: dict(obligation=[8, 37, 40, 53, 59], renvoi=[17], liste=[20, 46, 48], faculte=[21]),
    17: dict(faculte=[6, 12, 27, 38], renvoi=[10, 43], calcul=[23, 30, 54],
             imposition=[29, 37], definition=[34, 45, 52], condition=[42], liste=[50]),
    18: dict(exoneration=[8, 10], condition=[25], sanction=[36]),
    19: dict(liste=[2, 9, 26, 27], sanction=[11], imposition=[16], calcul=[20],
             obligation=[45], exoneration=[48, 52], condition=[57]),
    22: dict(exoneration=[1], calcul=[8, 18, 29, 30, 38], liste=[25, 35, 51],
             imposition=[27], delai=[28], sanction=[41], renvoi=[57]),
    23: dict(sanction=[0, 39], imposition=[2, 3, 46, 51, 59],
             liste=[5, 8, 9, 17, 21, 33, 36, 40, 45], exoneration=[6, 32, 53], renvoi=[7],
             definition=[11, 15, 20, 22, 54], obligation=[23, 25, 26, 29, 30, 38, 44, 48],
             faculte=[24, 34, 52], calcul=[31]),
    24: dict(exoneration=[4, 10, 40, 41], delai=[7], renvoi=[8, 47], faculte=[11, 14, 58],
             imposition=[12], liste=[13, 17, 32, 33, 37, 49, 50, 59],
             obligation=[24, 46], calcul=[26, 30]),
    25: dict(sanction=[3, 12, 50], liste=[5, 10, 15, 18, 23, 24, 29, 37],
             obligation=[14, 54], exoneration=[27], definition=[46], renvoi=[48, 49],
             faculte=[56]),
    26: dict(definition=[0, 51], delai=[2, 15], calcul=[3], exoneration=[6, 13, 24, 29],
             obligation=[11, 34], renvoi=[17], liste=[50, 52, 56], sanction=[59]),
    27: dict(liste=[3, 7, 51, 53, 54], exoneration=[6, 32], delai=[8, 11, 33],
             condition=[14, 22], calcul=[23], renvoi=[27, 40], imposition=[52]),
    28: dict(renvoi=[0, 1, 41, 45], exoneration=[4, 17], delai=[5],
             calcul=[10, 26, 34, 38], condition=[27, 58], definition=[37],
             liste=[43], obligation=[56]),
}

# Les analyses antérieures à v16 utilisent des groupes ou des décisions en prose.
# v13 n'a pas d'analyse autonome. Le guide daté n'explicite que huit des onze rangs.
CAUSES_ANCIENNES = {
    12: dict(page=[11, 15, 40, 50], guide=[0, 1, 3, 5, 6, 10, 12, 14, 21, 22, 25, 48, 49, 51, 52, 58]),
    13: dict(guide=[17, 31, 34, 41, 48], lecture=[21, 46, 59], non_documentee=[4, 33, 42]),
    14: dict(guide=[3, 29, 32], lecture=[20, 31], limite=[9, 16, 17, 23, 27, 28, 49]),
    15: dict(decalage=FAMILLES[15]["decalage"], page=[21], limite=[30, 38],
             lecture=[20, 22, 43, 46, 49, 51, 58]),
}
# Des défauts visibles dans les pages peuvent rester sans influence sur le verdict.
PAGES = {12: [11, 15, 40, 50], 13: [4, 59], 15: [21],
         23: [8, 9, 17, 36, 45], 24: [13, 37]}


def lire(nom):
    return json.loads(resoudre_archive(ROOT, nom).read_text(encoding="utf-8"))


def par_rang(groupes, rangs):
    index = {}
    for nom, numeros in groupes.items():
        for rang in numeros:
            if rang in index:
                raise ValueError(f"rang classé deux fois {rang}")
            index[rang] = nom
    if index.keys() != set(rangs):
        raise ValueError(f"écart de couverture {index.keys() ^ set(rangs)}")
    return index


def cause(v, rang, initiale, avis):
    if v in CAUSES_ANCIENNES:
        return par_rang(CAUSES_ANCIENNES[v], (r for rr in FAMILLES[v].values() for r in rr))[rang]
    if v == 28:
        return avis["cause"]
    if v == 23 and initiale == "AS":
        return "heuristique"
    if ((v == 24 and rang == 37) or (v == 25 and avis.get("artefact_page"))
            or (v == 26 and rang in {50, 52, 56}) or (v == 27 and rang == 3)):
        return "page"
    if ((v == 24 and rang == 14) or (v == 25 and rang == 3)
            or (v == 27 and rang in {7, 8, 11, 22, 54})):
        return "guide"
    if avis.get("verdict", avis.get("qui_a_raison")) in {"ambigu", "compatible"}:
        return "limite"
    return "lecture"


def synthese(lignes):
    def effectifs(champ):
        return dict(sorted(Counter(l[champ] for l in lignes).items(), key=lambda p: (-p[1], p[0])))

    return dict(desaccords=len(lignes), classes=effectifs("classe"), causes=effectifs("cause"),
                paires=effectifs("paire"), pages_signalees=sum(l["page"] for l in lignes))


def construire():
    lignes, versions, deja_vues = [], {}, set()
    for v, classes in FAMILLES.items():
        ref = f"results/rules_control_v{v}"
        mesure = lire(ref + ".json")
        rangs = [x["rang"] for x in mesure["desaccords"]]
        n, k = mesure["n"], mesure["accord_global"]["k"]
        if len(set(rangs)) != len(rangs) or n - k != len(rangs):
            raise ValueError(f"effectifs v{v}")
        familles = par_rang(classes, rangs)
        if not set(familles.values()) <= CLASSES.keys():
            raise ValueError(f"classe inconnue v{v}")
        fichier = f"work_l4v{DOSSIERS.get(v, v)}/correspondance_rang_regle.json"
        regles = lire(fichier)["regles"]
        index = {x["rang"]: x for x in regles}
        if len(regles) != n or index.keys() != set(range(n)):
            raise ValueError(f"correspondance v{v}")
        for regle in regles:
            cle = tuple(regle[c] for c in ("code", "stem", "unit", "start"))
            if cle in deja_vues:
                raise ValueError(f"répétition v{v} {cle}")
            deja_vues.add(cle)

        source = ref + "_analyse.json" if v != 13 else "data/rules_reading_guide_v5.txt"
        analyse = lire(source) if v != 13 else {}
        if v == 13 and "Précision v5.1" not in (ROOT / source).read_text(encoding="utf-8"):
            raise ValueError("précision v5.1 introuvable")
        avis = {}
        if v == 12:
            par_rang({cat: a["desaccords"] for cat, a in analyse["categories"].items()}, rangs)
        elif v == 15:
            residus = lire(ref + "_apres_realignement.json")
            decalage = analyse["familles"]["decalage_de_rang"]["rangs"]
            autres = [d for d in mesure["desaccords"] if d["rang"] not in decalage]
            nouveaux = {d["rang"]: d["premiere"] for d in residus["desaccords"]}
            modifies = {d["rang"]: CODES[nouveaux[d["rang"]]] for d in autres
                        if d["premiere"] != nouveaux[d["rang"]]}
            if (decalage != classes["decalage"] or modifies != {21: "OB", 22: "OB"}
                    or [dict(d, premiere=nouveaux[d["rang"]]) for d in autres] != residus["desaccords"]):
                raise ValueError("réalignement v15")
        elif v != 13:
            avis = {a["rang"]: a for a in analyse["desaccords"]}
            if set(avis) != set(rangs) or len(avis) != len(analyse["desaccords"]):
                raise ValueError(f"analyse v{v}")

        cas = []
        for d in mesure["desaccords"]:
            rang = d["rang"]
            a = avis.get(rang, {})
            initiale = CODES[d["premiere"]]
            lecteur = CODES[d["seconde"]]
            if index[rang]["article"] != d["article"]:
                raise ValueError(f"article v{v} rang {rang}")
            if a:
                # v18 donne le nom long puis une parenthèse. Ailleurs le séparateur est ~.
                principal = a["lecteur"].split("~")[0].split()[0]
                if (CODES.get(a["premiere"], a["premiere"]) != initiale
                        or CODES.get(principal, principal) != lecteur):
                    raise ValueError(f"lectures v{v} rang {rang}")
            cas.append(dict(
                version=v, rang=rang, article=d["article"], initiale=initiale, lecteur=lecteur,
                alternative=CODES[d["alternative"]] if d["ambigu"] else None,
                paire="/".join(sorted([initiale, lecteur])), classe=familles[rang],
                cause=cause(v, rang, initiale, a),
                page=bool(a.get("artefact_page") or rang in PAGES.get(v, [])),
                verdict_source=a.get("verdict", a.get("qui_a_raison")),
            ))
        compatible = k + sum(l["initiale"] == l["alternative"] for l in cas)
        if compatible - k != mesure["ambigus"]["compatible"] - mesure["ambigus"]["strict"]:
            raise ValueError(f"compatibilité v{v}")
        versions[f"v{v}"] = dict(mesure=ref + ".json", analyse=source, correspondance=fichier,
                                  n=n, strict=k, compatible=compatible, **synthese(cas))
        lignes.extend(cas)

    return dict(
        methode=[
            "Une ligne par désaccord strict de la mesure originale. La version renvoie aux trois sources de par_version. Le rang indexe la mesure, la correspondance et les avis individuels ou groupés.",
            "Les numéros v20 et v21 désignent des étapes de travail, sans mesure autonome. Le dossier v20 porte le contrôle v19. Les quinze mesures portent sur des populations et des guides différents.",
            "Une classe dominante et une cause dominante par ligne, codées après lecture des motifs ou des pages. Les paires sont non orientées, sans alternative. Un verdict absent signifie que la source ne fournit pas de champ individuel normalisé.",
            "Guide indique une précision nécessaire ou un conflit. Lecture indique une règle écrite mal appliquée par une des lectures. Limite couvre les cas isolés, ambigus ou compatibles sans cause plus précise.",
            "Page comme cause indique un contexte déterminant manquant ou une citation tronquée. Le drapeau page relève aussi des défauts secondaires, même sans incidence établie. Ces deux effectifs ne se somment pas.",
            "v13 est documenté par la précision v5.1. Trois rangs sans explication individuelle restent sans cause attribuée. v15 conserve les neuf décalages du lot 21. Les dix désaccords résiduels de results/rules_control_v15_apres_realignement.json ne sont comptés qu’une fois. Aux rangs 21 et 22, la lecture initiale passe de EF à OB après réalignement, mais demeure discordante.",
            "Heuristique désigne les 33 désaccords de v23 initialement AS dans les lots affectés par le défaut de production. Il s’agit d’un indice collectif, sans preuve causale individuelle. Le détail des verdicts v23 donne 36 lecteur et un ambigu malgré le bilan de 35 et deux.",
            "Les verdicts sont historiques. Ainsi la relecture v19 a annulé la correction issue du rang 10 de v18. Le guide plus récent prime pour typer de nouveau.",
        ],
        classes=CLASSES,
        ensemble=dict(n=len(deja_vues), strict=len(deja_vues) - len(lignes),
                      compatible=sum(m["compatible"] for m in versions.values()), **synthese(lignes)),
        par_version=versions,
        desaccords=lignes,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="régénérer le JSON")
    args = parser.parse_args()
    contenu = json.dumps(construire(), ensure_ascii=False, indent=1) + "\n"
    if args.write:
        OUT.write_text(contenu, encoding="utf-8")
    elif not OUT.is_file() or OUT.read_text(encoding="utf-8") != contenu:
        raise SystemExit("Synthèse absente ou différente")
    print("Synthèse v12 à v28 conforme")
