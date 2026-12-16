"""Reconstitue en mémoire la sélection LEGI de PERF.md sans décompresser sur disque."""
import ctypes as C
from ctypes.util import find_library
from datetime import datetime
import hashlib
import os
from pathlib import Path
import re
from typing import Callable, Iterable, Iterator, Optional

_ApresGlobale = Optional[Callable[[dict[str, bytes]], None]]
_CODES = re.compile(rb"LEGITEXT(?:0000060695[678]|000044595989)")
_FICHIERS = "liste_suppression_legi.dat"
_DOSSIERS = "liste_suppression_legi_dossier.dat"
_GLOBALE = "Freemium_legi_global_20261108-140000.tar.gz"


def _date(archive: Path, globale: bool = False) -> datetime:
    prefixe = "Freemium_legi_global_" if globale else "LEGI_"
    m = re.fullmatch(prefixe + r"([0-9]{8}-[0-9]{6})\.tar\.gz", archive.name)
    if not m:
        raise ValueError(f"Nom d'archive inattendu : {archive.name}")
    return datetime.strptime(m[1], "%Y%m%d-%H%M%S")


def _relatif(chemin: str) -> str:
    racine = "legi/global/"
    chemin = chemin.removeprefix("./")
    if not chemin.startswith(racine):
        raise ValueError(f"Chemin hors de LEGI : {chemin}")
    relatif = chemin[len(racine):]
    if any(p in {"", ".", ".."} for p in relatif.split("/")):
        raise ValueError(f"Chemin LEGI incorrect : {chemin}")
    return relatif


def _flux(archive: Path, selection=_CODES) -> Iterator[tuple[str, bytes]]:
    """Libarchive saute les membres non retenus sans constituer d'index du tar."""
    bibliotheque = find_library("archive")
    if not bibliotheque:
        raise RuntimeError("Installer libarchive pour lire les archives LEGI")
    lib = C.CDLL(bibliotheque)
    ptr = C.c_void_p

    def fonction(nom, resultat, *args):
        f = getattr(lib, "archive_" + nom)
        f.argtypes, f.restype = args, resultat
        return f

    creer = fonction("read_new", ptr)
    gzip = fonction("read_support_filter_gzip", C.c_int, ptr)
    tar = fonction("read_support_format_tar", C.c_int, ptr)
    ouvrir = fonction("read_open_filename", C.c_int, ptr, C.c_char_p, C.c_size_t)
    avancer = fonction("read_next_header", C.c_int, ptr, C.POINTER(ptr))
    chemin = fonction("entry_pathname", C.c_char_p, ptr)
    taille = fonction("entry_size", C.c_int64, ptr)
    lire = fonction("read_data", C.c_ssize_t, ptr, ptr, C.c_size_t)
    erreur = fonction("error_string", C.c_char_p, ptr)
    liberer = fonction("read_free", C.c_int, ptr)

    flux = creer()
    if not flux:
        raise MemoryError(archive)

    def verifier(code):
        if code != 0:
            raise ValueError(f"{archive.name} : {erreur(flux)!r}")

    try:
        verifier(gzip(flux))
        verifier(tar(flux))
        verifier(ouvrir(flux, os.fsencode(archive), 1024 * 1024))
        entree = ptr()
        while True:
            statut = avancer(flux, C.byref(entree))
            if statut == 1:  # ARCHIVE_EOF
                break
            verifier(statut)
            nom = chemin(entree)
            if not nom:
                raise ValueError(f"Entrée sans nom dans {archive.name}")
            if not nom.endswith(b".dat") and not (
                nom.endswith(b".xml") and b"/LEGIARTI" in nom and selection.search(nom)
            ):
                continue
            n = taille(entree)
            tampon = C.create_string_buffer(n)
            if lire(flux, tampon, n) != n:
                raise ValueError(f"Lecture incomplète : {archive.name}, {nom!r}")
            yield os.fsdecode(nom).removeprefix("./"), tampon.raw
    finally:
        liberer(flux)


def _actualiser(articles: dict[str, bytes], archive: Path, prefixe: str, suivi=None, selection=_CODES) -> dict:
    with archive.open("rb") as source:
        empreinte = hashlib.sha256()
        for bloc in iter(lambda: source.read(1024 * 1024), b""):
            empreinte.update(bloc)
    fichiers, dossiers = set(), set()
    ajouts = remplacements = 0
    for nom, contenu in _flux(archive, selection):
        nom = nom.removeprefix(prefixe)
        if nom in (_FICHIERS, _DOSSIERS):
            for ligne in contenu.decode("utf-8").splitlines():
                if not ligne.strip():
                    continue
                if nom == _DOSSIERS:
                    dossier, marque = ligne.rsplit(maxsplit=1)
                    if marque != "D":
                        raise ValueError(f"Suppression de dossier inconnue : {ligne}")
                    dossiers.add(_relatif(dossier.rstrip("/")) + "/")
                else:
                    fichiers.add(_relatif(ligne.strip()).removesuffix(".xml") + ".xml")
        elif nom.endswith(".dat"):
            raise ValueError(f"Liste inconnue dans {archive.name} : {nom}")
        elif nom.rsplit("/", 1)[-1].startswith("LEGIARTI"):
            relatif = _relatif(nom)
            if relatif in articles:
                remplacements += 1
            else:
                ajouts += 1
            if suivi is not None and articles.get(relatif) != contenu:
                suivi.setdefault(relatif, []).append(archive.name)
            articles[relatif] = contenu

    # Les listes précèdent parfois les XML dans le tar. Les appliquer en dernier.
    avant = len(articles)
    if dossiers:
        prefixes = tuple(dossiers)
        fichiers.update(chemin for chemin in articles if chemin.startswith(prefixes))
    for fichier in fichiers:
        if articles.pop(fichier, None) is not None and suivi is not None:
            suivi.setdefault(fichier, []).append(archive.name)
    return dict(nom=archive.name, sha256=empreinte.hexdigest(), ajouts=ajouts,
                remplacements=remplacements, suppressions=avant - len(articles),
                articles=len(articles))


def appliquer(globale: Path, increments: Iterable[Path], *,
              apres_globale: _ApresGlobale = None, suivi=None, selection=_CODES) -> tuple[dict[str, bytes], dict]:
    """Renvoie les XML par chemin sous legi/global/ et les compteurs par archive.

    Pour garder également la base, passer apres_globale=initial.update.
    Le dictionnaire transmis sera ensuite modifié en place.
    Le dictionnaire suivi, facultatif, reçoit les incréments qui ont changé
    les octets ou retiré le chemin. Les renvois à l'identique sont ignorés.
    Le motif binaire selection porte sur les chemins des articles XML.
    Une sélection étendue aux arrêtés change les compteurs du manifeste,
    sans modifier les empreintes des archives.
    """
    date = _date(globale, globale=True)
    suite = sorted(increments, key=_date)
    for archive in suite:
        suivante = _date(archive)
        if suivante <= date:
            raise ValueError(f"Incrément antérieur ou en double : {archive.name}")
        date = suivante
    articles = {}
    archives = [_actualiser(articles, globale, "", selection=selection)]
    if apres_globale is not None:
        apres_globale(articles)
    for archive in suite:
        prefixe = _date(archive).strftime("%Y%m%d-%H%M%S/")
        archives.append(_actualiser(articles, archive, prefixe, suivi, selection))
    return articles, dict(fraicheur=date.isoformat(), archives=archives, articles=len(articles))


def charger(dossier: Path, *,
            apres_globale: _ApresGlobale = None, suivi=None, selection=_CODES) -> tuple[dict[str, bytes], dict]:
    """Valide le lot du 13 décembre 2026 avant de lire les archives."""
    base = dossier / "increments"
    noms = (base / "liste.txt").read_text(encoding="utf-8").splitlines()
    if len(noms) != 39 or noms != sorted(p.name for p in base.glob("LEGI_*.tar.gz")):
        raise ValueError("liste.txt doit énumérer les 39 incréments présents dans l'ordre")
    suite = [base / nom for nom in noms]
    if _date(suite[-1]).isoformat() != "2026-12-13T21:27:49":
        raise ValueError("Date du dernier incrément inattendue")
    return appliquer(dossier / _GLOBALE, suite, apres_globale=apres_globale, suivi=suivi, selection=selection)
