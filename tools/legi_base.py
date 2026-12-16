"""Choix du répertoire des XML LEGI pour les contrôles ENF-08 et ENF-13."""
import argparse
import os
from pathlib import Path

RELATIVE_BASE = Path("cgi-lean-data/legi/legi/global")
BOX_BASE = Path.cwd() / RELATIVE_BASE


def parse_legi_base():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--legi-base", default=os.environ.get("CGI_LEAN_LEGI_BASE"),
        help="Répertoire des XML LEGI (par défaut CGI_LEAN_LEGI_BASE, puis le répertoire courant ou le dossier personnel)",
    )
    value = parser.parse_args().legi_base
    if value is None:
        if BOX_BASE.is_dir():
            return BOX_BASE
        local = Path.home() / RELATIVE_BASE
        base = local if local.is_dir() else BOX_BASE
    else:
        if not value:
            parser.error("Chemin LEGI vide (--legi-base ou CGI_LEAN_LEGI_BASE)")
        try:
            base = Path(value).expanduser()
        except RuntimeError:
            parser.error(f"Impossible de résoudre le chemin LEGI {value!r}")
    if not base.is_dir():
        parser.error(f"Répertoire LEGI introuvable ({base}). Utilisez --legi-base ou CGI_LEAN_LEGI_BASE.")
    return base
