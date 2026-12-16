"""Recalculer les résultats LEGI hors ligne et vérifier leurs empreintes SHA-256."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

RACINE = Path(__file__).resolve().parents[1]
RESULTATS = RACINE / "results"
CONTROLES = RESULTATS / "sha256_controles_aveugles.txt"
ARCHIVES = RACINE / "docs/publication/ARCHIVES.sha256"
CATALOGUE = Path("docs/publication/CATALOGUE.sha256")
RELECTURE = Path("results/relecture_cibles_divergentes.json")
COMPLEMENT = Path("results/catalogue_legi_20261213.json")
REFERENCES = tuple(RESULTATS / f"sha256_fraicheur_20261213_{n}.txt" for n in "ab")
BILAN = RACINE / "docs/publication/BILAN.sha256"
PAGE_BILAN = Path("fraicheur_20261213/index.html")


def sha(fichier):
    with fichier.open("rb") as flux:
        return hashlib.file_digest(flux, "sha256").hexdigest()


def entrees(manifeste):
    empreintes = {}
    for ligne in manifeste.read_text(encoding="utf-8").splitlines():
        valeur, chemin = ligne.split("  ", 1)
        p = Path(chemin)
        if (not re.fullmatch("[0-9a-f]{64}", valeur) or p.is_absolute() or ".." in p.parts
                or not p.name or p in empreintes):
            raise ValueError(f"Entrée invalide ou dupliquée dans {manifeste.name} ({chemin})")
        empreintes[p] = valeur
    if not empreintes:
        raise ValueError(f"Manifeste vide ({manifeste.name})")
    return empreintes


def references_fraicheur():
    """Les deux rejeux précèdent la légende. L’export intègre directement son empreinte."""
    a, b = REFERENCES
    if a.read_bytes() != b.read_bytes():
        raise ValueError("Les deux manifestes SHA-256 de référence divergent")
    attendus = entrees(a)
    if (RACINE / "tools/publication/inventaire.py").is_file():
        legende = entrees(BILAN)
        if legende.keys() != {PAGE_BILAN} or PAGE_BILAN not in attendus:
            raise ValueError("Seule la page du bilan peut recevoir une nouvelle empreinte")
        attendus.update(legende)
    return attendus


def preparer(source, lot, manifeste=ARCHIVES):
    archives = entrees(manifeste)
    if len(archives) != 40:
        raise ValueError("Le lot de référence doit compter 40 archives")
    # Le lecteur consomme une liste locale. Aucun index à créer chez le fournisseur.
    (lot / "increments").mkdir(parents=True)
    noms = []
    for chemin, attendu in archives.items():
        archive = source / chemin
        if not archive.is_file():
            raise ValueError(f"Archive absente ({chemin})")
        if sha(archive) != attendu:
            raise ValueError(f"SHA-256 incorrect pour {chemin}")
        (lot / chemin).symlink_to(archive)
        if chemin.parent == Path("increments"):
            noms.append(chemin.name)
    (lot / "increments/liste.txt").write_text("".join(f"{n}\n" for n in noms), encoding="utf-8")
    print(f"{len(archives)} archives LEGI vérifiées", flush=True)


def verifier(produits, attendus):
    trouves = {p.relative_to(produits): sha(p) for p in produits.rglob("*") if p.is_file()}
    ecarts = sorted(p for p in trouves.keys() | attendus.keys() if trouves.get(p) != attendus.get(p))
    if ecarts:
        raise ValueError("Sorties absentes, inattendues ou de SHA-256 différent\n" +
                         "\n".join(f"{p}  attendu {attendus.get(p)}, obtenu {trouves.get(p)}" for p in ecarts))


def references_catalogue(racine):
    if not (racine / "catalogue").exists() and not (racine / "tools/catalogue.py").exists():
        return {}
    for nom in ("catalogue.py", "catalogue_cibles.py", "catalogue_balayage.py", "catalogue_lean.py", "catalogue_legi.py", "catalogue.html"):
        if not (racine / "tools" / nom).is_file():
            raise ValueError(f"Générateur du catalogue incomplet ({nom})")
    attendus = entrees(racine / CATALOGUE)
    fichiers = {RELECTURE, COMPLEMENT, Path("CgiLean/Catalogue.lean"), Path("catalogue/defauts.csv"),
                Path("catalogue/defauts.json"), Path("catalogue/index.html")}
    if attendus.keys() != fichiers:
        raise ValueError("Le manifeste du catalogue doit recenser ses six sorties")
    return attendus


def regenerer_catalogue(lot, produits):
    import catalogue
    import catalogue_cibles
    import catalogue_legi

    # Les générateurs lisent par défaut le lot suivi dans le dépôt. Leur
    # passer le nouveau lot pour que le rejeu fonctionne aussi sans ces sorties.
    catalogue_legi.LOT = catalogue.LOT = produits / "results/fraicheur_20261213"
    catalogue_legi.construire(lot, produits / COMPLEMENT)
    catalogue_cibles.construire(lot, produits / "results")
    catalogue.generer(produits)


def livrer(produits, sortie, attendus, *, aplatir=False):
    cibles = {p: sortie / (p.relative_to("results") if aplatir and p.parts[0] == "results" else p)
              for p in attendus}
    for chemin, cible in cibles.items():
        if not cible.resolve().is_relative_to(sortie) or cible.is_symlink():
            raise ValueError(f"Chemin de sortie non sûr ({chemin})")
    for chemin, valeur in attendus.items():
        cible = cibles[chemin]
        cible.parent.mkdir(parents=True, exist_ok=True)
        if cible.is_file() and sha(cible) == valeur:
            continue
        with tempfile.TemporaryDirectory(dir=cible.parent) as tmp:
            copie = Path(tmp) / cible.name
            shutil.copyfile(produits / chemin, copie)
            if sha(copie) != valeur:
                raise ValueError(f"Copie de sortie non conforme ({chemin})")
            copie.replace(cible)


def reconstruire(source, sortie=None):
    explicite = sortie is not None
    sortie = sortie or RACINE
    if sortie.is_relative_to(source):
        raise ValueError("La sortie doit rester hors du dossier des archives")
    attendus = references_fraicheur()
    controles = entrees(CONTROLES)
    catalogue = references_catalogue(RACINE)
    if attendus.keys() & controles.keys():
        raise ValueError("Fichier présent dans les deux lots")
    sortie.mkdir(parents=True, exist_ok=True)
    for dossier in (RACINE, sortie):
        if shutil.disk_usage(dossier).free < 26 * 1024**3:
            raise ValueError("Prévoir au moins 26 Gio libres, dont 25 Gio de réserve")
    with tempfile.TemporaryDirectory(dir=RACINE, prefix=".reconstruction-") as tmp:
        lot, produits = Path(tmp) / "legi", Path(tmp) / "sorties"
        resultats = produits / "results"
        preparer(source, lot)
        subprocess.run([sys.executable, "-B", str(RACINE / "tools/fraicheur.py"),
                        "--legi", str(lot), "--sortie", str(resultats)], check=True)
        verifier(resultats, attendus)
        # Les lectures archivées portent sur le corpus historique, hors du lot LEGI.
        subprocess.run([sys.executable, "-B", str(RACINE / "tools/publication/controles.py"),
                        "--sortie", str(resultats)], check=True)
        if catalogue:
            regenerer_catalogue(lot, produits)
        ensemble = {Path("results") / p: v for p, v in (attendus | controles).items()} | catalogue
        verifier(produits, ensemble)
        livrer(produits, sortie, ensemble, aplatir=explicite)
    print(f"{len(attendus)} sorties LEGI vérifiées. SHA-256 de la liste {sha(REFERENCES[0])}")
    if (RACINE / "tools/publication/inventaire.py").is_file():
        print(f"SHA-256 de la page avec légende {attendus[PAGE_BILAN]}")
    print(f"{len(controles)} résultats des contrôles vérifiés. SHA-256 de la liste {sha(CONTROLES)}")
    if catalogue:
        print(f"{len(catalogue)} fichiers du catalogue vérifiés. SHA-256 de la liste {sha(RACINE / CATALOGUE)}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(
        description=__doc__, prog="tools/reconstruire.sh",
        epilog="Depuis la racine, lancer %(prog)s --legi ../legi --sortie ../reconstruction "
               "(voir docs/DEMARRAGE.md et docs/publication/ARCHIVES.sha256).",
    )
    cli.add_argument("--legi", required=True, type=Path,
                     help="dossier de l’archive complète et des mises à jour dans increments/, en lecture seule")
    cli.add_argument("--sortie", type=Path,
                     help="dossier de destination, par défaut les fichiers du dépôt sont actualisés")
    args = cli.parse_args()
    try:
        reconstruire(args.legi.resolve(), args.sortie.resolve() if args.sortie else None)
    except (OSError, ValueError, subprocess.CalledProcessError) as erreur:
        sys.exit(f"Échec de la reconstruction. {erreur}")
