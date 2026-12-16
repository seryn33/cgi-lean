"""Rattacher la relecture aux pièces de v31 et comparer les mesures brutes."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

from tools.rules_control_v31 import V30, V31, population, protocole
from work_l4v30.historique import COURT, RESULTS, ROOT

DOSSIER = Path(__file__).resolve().parent
SORTIE = RESULTS / "rules_control_v31_analyse.json"


def bilan(lignes):
    verdicts = Counter(d["verdict"] for d in lignes)
    causes = Counter(d["cause"] for d in lignes)
    return dict(premiere_juste=verdicts["premiere"], lecteur_juste=verdicts["lecteur"],
                ambigus=verdicts["ambigu"], aucun_des_deux=verdicts["aucun"],
                causes={c: causes[c] for c in ("guide", "limite", "lecture", "page")},
                confiance=Counter(d["confiance"] for d in lignes))


def comparaison(avant, apres):
    """Les paires sont orientées, les alternatives ne créent pas d'écart."""
    paires = defaultdict(lambda: {"v30": [], "v31": []})
    for doc in (avant, apres):
        for d in doc["desaccords"]:
            paire = d["premiere"] + "/" + d["lecteur"].split("~")[0]
            paires[paire][doc["controle"]].append(d["rang"])
    a, b = avant["accord_strict"], apres["accord_strict"]
    return dict(
        guides={f"v{s.version}": f"v{s.guide}" for s in (V30, V31)},
        accord_strict_combine=protocole.score(a["k"] + b["k"], a["n"] + b["n"]),
        methode_ic95="Wilson, z = 1,96. Cumul descriptif de deux tirages sous des guides différents.",
        ecart_points_v31_moins_v30=round(100 * (b["k"]/b["n"] - a["k"]/a["n"]), 1),
        causes={doc["controle"]: doc["bilan"]["causes"] for doc in (avant, apres)},
        paires_initial_lecteur_par_rang=dict(sorted(paires.items())),
        paires_communes=sorted(p for p, groupes in paires.items() if all(groupes.values())),
        paires_nouvelles_depuis_v30=sorted(p for p, groupes in paires.items() if not groupes["v30"]),
        # Constats historiques du recoupement externe, documentés dans README.md.
        revisions_v8=89,
        rangs_revises_en_v31=[],
        interpretation="CD/OB réapparaît pour une interdiction après admission, cette fois au passif. "
        "Le guide explicite la distinction mais le désaccord persiste. EF/OB se répète sur deux "
        "formulations proches d’une restriction de cession. Elles documentent une même difficulté. "
        "Les règles diffèrent entre contrôles. Les quotas, les citations d’un même article et les "
        "formules apparentées limitent l’interprétation binomiale. Aucun gain du guide v8 n’est établi.")


def calculer():
    archive = json.loads((DOSSIER / "correspondance_rang_regle.json").read_bytes())
    mesure = json.loads((RESULTS / "rules_control_v31.json").read_bytes())
    avant = json.loads((RESULTS / "rules_control_v30_analyse.json").read_bytes())
    actifs, _, _, _ = population()
    enonce = DOSSIER / "controle_aveugle"
    with (DOSSIER / "arbitrages.tsv").open(encoding="utf-8", newline="") as f:
        avis = list(csv.DictReader(f, delimiter="\t"))
    lignes = []
    for d, jugement in zip(mesure["desaccords"], avis, strict=True):
        rang = d["rang"]
        regle = archive["regles"][rang]
        lot, source = actifs[protocole.key(regle)]
        page = enonce / f"pages_p{rang//20:02d}.txt"
        extrait = page.read_text(encoding="utf-8").splitlines()[rang % 20]
        if (rang != int(jugement["rang"]) or rang != regle["rang"] or lot != regle["lot"]
                or source["read_kind"] != d["premiere"] or source["article"] != d["article"]
                or not extrait.startswith(f'{rang}|{d["article"]}|')
                or extrait.split(protocole.MARK)[-1].strip() != " ".join(source["quote"].split())):
            raise ValueError(f"Arbitrage mal aligné au rang {rang}")
        initial, choix = COURT[d["premiere"]], COURT[d["seconde"]]
        lecteur = choix + ("~" + COURT[d["alternative"]] if d["ambigu"] else "")
        verdict = {initial: "premiere", choix: "lecteur", initial + "~" + choix: "ambigu"}
        retenu = jugement["type"]
        lignes.append(dict(**regle, n_lot=source["n"], page=page.name, ligne=rang % 20 + 1,
                           premiere=initial, lecteur=lecteur, compatible=d["compatible"],
                           verdict=verdict[retenu], type_selon_guide=retenu,
                           famille=jugement["famille"], cause=jugement["cause"],
                           regle_guide=jugement["regle_guide"], motif=jugement["motif"],
                           artefact_page=False, defaut_page=None, confiance=jugement["confiance"]))
    doc = dict(
        controle="v31", graine=archive["graine"], guide=(enonce / V31.copie).relative_to(ROOT).as_posix(),
        date_analyse="2026-12-14", accord_strict=mesure["accord_global"],
        compatible=mesure["accord_compatible"],
        methode="Relecture éditoriale des seuls désaccords stricts sur les pages du contrôle, "
        "vérifiée dans data/corpus.json avec les alinéas, articles voisins et renvois utiles. "
        "Les lignes des pages et du guide sont numérotées à partir de un, les rangs à partir de zéro. "
        "Le signe ~ introduit une alternative du lecteur ou sépare les codes encore défendables "
        "après arbitrage, code initial à gauche.",
        bilan=bilan(lignes), classes=avant["classes"], desaccords=lignes,
        decision="Conserver la mesure et les types de production. Exclure toutes les clés du tirage clos.",
        limite="Les accords stricts ne sont pas arbitrés. Les verdicts concernent la fonction des "
        "citations dans le guide et ne constituent pas une validation juridique.")
    doc["comparaison"] = comparaison(avant, doc)
    return doc


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="régénérer le JSON de l’analyse")
    args = cli.parse_args()
    doc = calculer()
    texte = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    if args.write:
        SORTIE.write_text(texte, encoding="utf-8")
    elif SORTIE.read_text(encoding="utf-8") != texte:
        raise SystemExit("Analyse v31 à régénérer")
    print(doc["bilan"], doc["comparaison"]["accord_strict_combine"])
