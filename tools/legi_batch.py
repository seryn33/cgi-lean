"""Exécute les contrôles LEGI en série avec une seule lecture de legi_articles.json.

Après legi.py, avec les instructions LF 2026 et les défauts déjà préparés,
lancer python3 tools/legi_batch.py à la place des sept commandes ci-dessous.
"""
import runpy
import sys
from corpus import ROOT
from legi_reader import shared_articles

STEPS = ("legi_check", "verdicts", "lint_lf2026", "lf_apply", "lf_trace", "lf_l7_reading", "txt03")


def main():
    # Chaque commande ajoute son propre dossier à sys.path.
    initial_path = sys.path.copy()
    try:
        with shared_articles(ROOT):
            for name in STEPS:
                runpy.run_path(str(ROOT / "tools" / f"{name}.py"), run_name="__main__")
    finally:
        sys.path[:] = initial_path


if __name__ == "__main__":
    main()
