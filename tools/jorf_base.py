"""Choix du répertoire des XML JORF pour les contrôles lf_instr et lint_verdicts."""
import argparse
import os
from pathlib import Path

RELATIVE_BASE = Path("cgi-lean-data/jorf")
BOX_BASE = Path.cwd() / RELATIVE_BASE


def parse_jorf_base():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--jorf-base", default=os.environ.get("CGI_LEAN_JORF_BASE"),
        help="Répertoire des XML JORF (par défaut CGI_LEAN_JORF_BASE, puis le répertoire courant ou le dossier personnel)",
    )
    value = parser.parse_args().jorf_base
    if value is None:
        if BOX_BASE.is_dir():
            return BOX_BASE
        local = Path.home() / RELATIVE_BASE
        base = local if local.is_dir() else BOX_BASE
    else:
        if not value:
            parser.error("Chemin JORF vide (--jorf-base ou CGI_LEAN_JORF_BASE)")
        try:
            base = Path(value).expanduser()
        except RuntimeError:
            parser.error(f"Impossible de résoudre le chemin JORF {value!r}")
    if not base.is_dir():
        parser.error(f"Répertoire JORF introuvable ({base}). Utilisez --jorf-base ou CGI_LEAN_JORF_BASE.")
    return base
