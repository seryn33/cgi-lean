"""Rejouer les mesures v29 à v31 et résumer les contrôles clos depuis v12.

Les réponses déjà recueillies sont des entrées. L'arbitrage des écarts
reste distinct des accords mesurés. Aucun accès aux journaux sources.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.publication.chiffres import verifier_licences
from tools.rules_control_v30 import V30, protocole
from tools.rules_control_v31 import V31
from tools import rules_archives_l4

# Le calcul historique encode ses chemins d'origine dans les JSON contrôlés.
# Conserver ces identifiants et calculer dans une copie jetable à l'ancien layout.
if __name__ == "__main__" and os.environ.get("CGI_LEAN_REJEU_L4") != "1":
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--sortie", type=Path, default=ROOT / "results")
    arguments.add_argument("--check", action="store_true")
    options = arguments.parse_args()
    commande = ["tools/publication/controles.py", "--sortie", str(options.sortie.resolve())]
    if options.check:
        commande.append("--check")
    raise SystemExit(rules_archives_l4.rejouer(commande))

from work_l4v30 import historique

ARCHIVES = {**historique.ARCHIVES, 30: "30", 31: "31bis"}


def rejouer(spec, destination):
    """Retrouver les six pièces de l'énoncé et vérifier les ancres de la réponse."""
    version = spec.version
    dossier = ROOT / f"work_l4v{ARCHIVES[version]}"
    enonce = dossier / "controle_aveugle"
    reponse = enonce / "etiquettes_lecteur.txt"
    extrait = (dossier / "extrait_lecteur.txt").read_text(encoding="utf-8")
    if f"SHA-256 de la réponse {hashlib.sha256(reponse.read_bytes()).hexdigest()}" not in extrait:
        raise ValueError(f"réponse différente de celle du journal v{version}")
    source = dossier / "correspondance_rang_regle.json"
    correspondance = source.read_bytes()
    graine = json.loads(correspondance)["graine"]
    with tempfile.TemporaryDirectory(dir=destination) as tmp:
        pages = Path(tmp) / "enonce"
        resultat = Path(tmp) / "resultat.json"
        commande = [sys.executable, "-B", str(ROOT / f"tools/rules_control_v{version}.py")]
        table = subprocess.check_output([*commande, "draw", "--seed", str(graine),
                                         "--enonce", pages, "--map", "-"])
        if table != correspondance:
            raise ValueError(f"correspondance ou empreintes différentes en v{version}")
        pieces = {p.name for p in pages.iterdir()}
        if {p.name for p in enonce.iterdir()} != pieces | {reponse.name}:
            raise ValueError(f"pièces manquantes ou inattendues en v{version}")
        for piece in pages.iterdir():
            if piece.read_bytes() != (enonce / piece.name).read_bytes():
                raise ValueError(f"énoncé différent en v{version}, {piece.name}")
        subprocess.run([*commande, "measure", "--map", "-", "--reponses", reponse,
                        "--out", resultat], input=correspondance, check=True)
        # Seules les mesures v29 et v30 sont archivées sans saut de ligne final.
        brut = resultat.read_bytes()
        return brut.removesuffix(b"\n") if version <= 30 else brut


def verifier_analyse(resultat, version):
    """Contrôler la couverture et le bilan de l'analyse éditoriale."""
    doc = json.loads((ROOT / f"results/rules_control_v{version}_analyse.json").read_bytes())
    dossier = ROOT / f"work_l4v{ARCHIVES[version]}"
    archive = json.loads((dossier / "correspondance_rang_regle.json").read_bytes())
    if (doc["graine"] != archive["graine"] or doc["accord_strict"] != resultat["accord_global"]
            or doc["compatible"] != resultat["accord_compatible"]):
        raise ValueError(f"arbitrage v{version} rattaché à une autre mesure")
    ecarts = {d["rang"]: d for d in resultat["desaccords"]}
    analyse = doc["desaccords"]
    if [d["rang"] for d in analyse] != sorted(ecarts):
        raise ValueError(f"les écarts de v{version} doivent être classés une fois chacun")
    for d in analyse:
        brut = ecarts[d["rang"]]
        lecteur = historique.COURT[brut["seconde"]]
        if brut["ambigu"]:
            lecteur += "~" + historique.COURT[brut["alternative"]]
        regle = archive["regles"][d["rang"]]
        if (any(d[champ] != valeur for champ, valeur in regle.items())
                or d["premiere"] != historique.COURT[brut["premiere"]]
                or d["lecteur"] != lecteur or d["compatible"] != brut["compatible"]
                or d["verdict"] not in {"premiere", "lecteur", "ambigu", "aucun"}
                or d["cause"] not in {"guide", "lecture", "page", "limite"}
                or not d["motif"] or not d["regle_guide"]):
            raise ValueError(f"analyse incohérente au rang {d['rang']}")
    bilan = doc["bilan"]
    verdicts = Counter(d["verdict"] for d in analyse)
    for cle, verdict in (("premiere_juste", "premiere"), ("lecteur_juste", "lecteur"),
                         ("ambigus", "ambigu"), ("aucun_des_deux", "aucun")):
        if bilan[cle] != verdicts[verdict]:
            raise ValueError(f"bilan v{version} incohérent pour {cle}")
    if Counter(bilan["causes"]) != Counter(d["cause"] for d in analyse):
        raise ValueError(f"bilan des causes v{version} incohérent")


def synthese(mesures):
    par_version = {}
    for version, archive in ARCHIVES.items():
        dossier = f"work_l4v{archive}"
        nom = f"rules_control_v{version}.json"
        if nom in mesures:
            resultat = json.loads(mesures[nom])
            lecteur = "modèle de langage isolé"
            if version in (30, 31):
                verifier_analyse(resultat, version)
        else:
            # Ces mesures précèdent les révisions successives de la production.
            # Restituer les accords à partir des réponses et des écarts d'époque.
            lignes = historique.controle(version)
            resultat = json.loads((ROOT / "results" / nom).read_bytes())
            lecteur = "lecteur séparé"
            sans_alternative = [r for r in lignes if not r["alternative"]]
            k = sum(r["initial"] == r["lecteur"] for r in sans_alternative)
            if resultat["non_ambigus"] != dict(k=k, n=len(sans_alternative)):
                raise ValueError(f"accord hors alternatives incohérent en v{version}")
        n = resultat["n"]
        strict = resultat["accord_global"]["k"]
        compatible = resultat["non_ambigus"]["k"] + resultat["ambigus"]["compatible"]
        s = protocole.score(strict, n)
        c = protocole.score(compatible, n)
        if s != resultat["accord_global"] or c != resultat.get("accord_compatible", c):
            raise ValueError(f"mesure incohérente en v{version}")
        guide, = (ROOT / dossier / "controle_aveugle").glob("GUIDE_*.txt")
        par_version[f"v{version}"] = dict(
            guide=guide.stem.split("_")[-1], lecteur=lecteur, archive=dossier,
            n=n, strict=strict, compatible=compatible, ic95=s["ic95"], ic95_compatible=c["ic95"])
    return dict(
        methode_ic95="Wilson, z = 1,96. Bornes en proportions arrondies au millième.",
        lecture="Strict si le code principal retrouve le code initial, compatible si le choix "
                "principal ou l’alternative le retrouve. Les effectifs incluent les accords stricts "
                "dans les compatibles. Avant v25, le total compatible est reconstitué à partir "
                "des résultats par présence ou absence d’alternative.",
        perimetre="Chaque ligne reprend la mesure brute, avant arbitrage. Le numéro de contrôle "
                  "peut différer de celui du dossier. La version du guide désigne le dernier "
                  "complément joint. Les plans de tirage et les guides varient selon le contrôle.",
        sans_mesure=["v20", "v21"],
        par_version=par_version,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sortie", type=Path, default=ROOT / "results",
                        help="dossier recevant directement les quatre JSON")
    parser.add_argument("--check", action="store_true", help="comparer aux JSON sans les remplacer")
    args = parser.parse_args()
    if args.check:
        verifier_licences()
    else:
        args.sortie.mkdir(parents=True, exist_ok=True)
    fichiers = {f"rules_control_v{spec.version}.json": rejouer(spec, None if args.check else args.sortie)
                for spec in (protocole.V29, V30, V31)}
    table = synthese(fichiers)
    fichiers["controles_aveugles.json"] = (json.dumps(table, ensure_ascii=False, indent=2) + "\n").encode()
    for nom, contenu in fichiers.items():
        cible = args.sortie / nom
        if args.check:
            if cible.read_bytes() != contenu:
                raise SystemExit(f"Écart dans {nom}")
        else:
            cible.write_bytes(contenu)
    print(f"{len(table['par_version'])} contrôles, mesures v29 à v31 reproduites.")


if __name__ == "__main__":
    main()
