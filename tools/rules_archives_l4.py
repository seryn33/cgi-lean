"""Rejouer les scripts historiques sans déplacer ni modifier leur contenu."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

RACINE = Path(__file__).resolve().parents[1]
ARCHIVE = Path("archive/work_l4v")
NOM = re.compile(r"work_l4v[0-9]+(?:[a-z]+)?\Z")


def chemin(racine, relatif):
    """Résoudre un identifiant historique sans modifier sa sérialisation."""
    relatif = Path(relatif)
    if relatif.is_absolute() or ".." in relatif.parts:
        raise ValueError(f"Chemin d'archive invalide : {relatif}")
    if (os.environ.get("CGI_LEAN_REJEU_L4") != "1" and relatif.parts
            and NOM.fullmatch(relatif.parts[0]) and (racine / ARCHIVE).is_dir()):
        return racine / ARCHIVE / relatif
    return racine / relatif


def verifier():
    dossier = RACINE / ARCHIVE
    inventaire = {}
    for ligne in (dossier / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        empreinte, nom = ligne.split("  ", 1)
        p = Path(nom)
        if (len(p.parts) < 2 or not NOM.fullmatch(p.parts[0]) or ".." in p.parts
                or p.as_posix() != nom or p in inventaire or not re.fullmatch(r"[a-f0-9]{64}", empreinte)):
            raise ValueError(f"Entrée d'archive invalide : {nom}")
        inventaire[p] = empreinte
    reels = {}
    for projet in dossier.iterdir():
        if projet.name in {"README.md", "SHA256SUMS"} and projet.is_file() and not projet.is_symlink():
            continue
        if not NOM.fullmatch(projet.name) or projet.is_symlink() or not projet.is_dir():
            raise ValueError(f"Entrée inattendue : {projet.name}")
        if (RACINE / projet.name).exists() or (RACINE / projet.name).is_symlink():
            raise ValueError(f"Un ancien chemin reste à la racine : {projet.name}")
        for p in projet.rglob("*"):
            if p.is_symlink() or not (p.is_dir() or p.is_file()):
                raise ValueError(f"Entrée non régulière : {p.relative_to(dossier)}")
            if p.is_file():
                with p.open("rb") as flux:
                    reels[p.relative_to(dossier)] = hashlib.file_digest(flux, "sha256").hexdigest()
    ecarts = sorted(p for p in inventaire.keys() | reels.keys() if inventaire.get(p) != reels.get(p))
    if not inventaire or ecarts:
        raise ValueError(f"Empreintes des archives L4 non conformes : {ecarts}")
    print(f"{len(reels)} fichiers d'archives L4 vérifiés.")

def rejouer(arguments):
    """Copie jetable avec de vrais dossiers, sans liens dans le dépôt."""
    archives = RACINE / ARCHIVE
    if not archives.is_dir():
        raise ValueError("Archives L4 absentes")
    dossiers = sorted(p for p in archives.iterdir() if NOM.fullmatch(p.name))
    if not dossiers or any(not p.is_dir() or p.is_symlink() for p in dossiers):
        raise ValueError("Arborescence L4 invalide")
    if any((RACINE / p.name).exists() for p in dossiers):
        raise ValueError("Ambiguïté entre la racine et les archives L4")

    def ignorer(_dossier, noms):
        return {nom for nom in noms if nom in {".git", ".lake", ".venv", "__pycache__"}
                or nom.startswith((".ci.", ".livraison.", ".reconstruction-"))}

    with tempfile.TemporaryDirectory(prefix="cgi-lean-l4-") as tmp:
        copie = Path(tmp) / "rejeu"
        shutil.copytree(RACINE, copie, ignore=ignorer, symlinks=True)
        for dossier in dossiers:
            shutil.copytree(copie / ARCHIVE / dossier.name, copie / dossier.name,
                            ignore=ignorer, symlinks=True)
        env = dict(os.environ, CGI_LEAN_REJEU_L4="1", PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "-B", *arguments], cwd=copie, env=env).returncode


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        verifier()
        raise SystemExit(0)
    if len(sys.argv) < 2:
        raise SystemExit("Indiquer les arguments Python à rejouer dans la copie temporaire.")
    raise SystemExit(rejouer(sys.argv[1:]))
