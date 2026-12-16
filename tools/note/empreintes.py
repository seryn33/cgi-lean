"""Vérifier les éditions livrées sans installer le moteur PDF."""
import argparse
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LISTE = ROOT / "docs/publication/NOTE.sha256"
TITRES = ("note/NOTE-METHODOLOGIQUE", "note/METHODOLOGY-SUMMARY", "echantillon/ECHANTILLON-30")
FICHIERS = sorted([
    "tools/note/mesures.json", "tools/note/verification.json", "docs/note/chiffres.json",
    *(f"docs/{titre}.{ext}" for titre in TITRES for ext in ("html", "pdf")),
])


def manifeste():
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
