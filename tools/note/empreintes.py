"""Vérifier les éditions livrées sans installer le moteur PDF."""
import argparse
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LISTE = ROOT / "docs/publication/NOTE.sha256"
ARCHIVES_RELECTURE = {
    "docs/echantillon/ECHANTILLON-30.html": "08d044fc3d783322d10c7f0a3015ebb00a26d25df620fb5c5221c3dfc78acf7f",
    "docs/echantillon/ECHANTILLON-30.pdf": "8ba1646425d1a482bc94e0f20110fbe60c47ebd63afdc021569951941837c453",
    "docs/echantillon/RELECTURE-JURISTE-30.pdf": "e5873cc2cf05b15402cab36103b0e665f79b3a971a64bd39aec8cd2dcbb3e77c",
}


def verifier_archives():
    for nom, attendu in ARCHIVES_RELECTURE.items():
        if sha256((ROOT / nom).read_bytes()).hexdigest() != attendu:
            raise ValueError(f"Document archivé modifié : {nom}")
TITRES = ("note/NOTE-METHODOLOGIQUE", "note/METHODOLOGY-SUMMARY", "echantillon/ECHANTILLON-30")
FICHIERS = sorted([
    "tools/note/mesures.json", "tools/note/verification.json", "docs/note/chiffres.json",
    "docs/echantillon/RELECTURE-JURISTE-30.pdf",
    *(f"docs/{titre}.{ext}" for titre in TITRES for ext in ("html", "pdf")),
])


def manifeste():
    verifier_archives()
    return "".join(f"{sha256((ROOT / nom).read_bytes()).hexdigest()}  {nom}\n"
                   for nom in FICHIERS).encode("ascii")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ecrire", action="store_true", help="actualiser après contrôle des éditions")
    args = cli.parse_args()
    if args.ecrire:
        LISTE.write_bytes(manifeste())
    elif LISTE.read_bytes() != manifeste():
        raise SystemExit("Empreintes des éditions non conformes à docs/publication/NOTE.sha256")
    print(f"{len(FICHIERS)} fichiers de la note et de l’échantillon vérifiés.")
