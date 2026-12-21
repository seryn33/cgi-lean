"""Lancer les contrôles historiques dans la copie isolée des archives L4."""
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    if os.environ.get("CGI_LEAN_REJEU_L4") != "1":
        raise SystemExit("Utiliser tools/rules_archives_l4.py pour lancer cette suite.")
    commandes = (
        ("-m", "unittest", "discover", "-s", "tests"),
        ("-m", "unittest", "discover", "-s", "tools"),
        ("-m", "unittest", "tools.note.test_note"),
        ("-m", "unittest", "discover", "-s", "work_l4v18", "-p", "test_detect_v18.py"),
        ("work_l4v18/test_detect_v18.py",),
    )
    for args in commandes:
        subprocess.run([sys.executable, "-B", *args], check=True)
    doc = json.loads(Path("work_l4v18/detect_shift_v18_test.json").read_bytes())
    mesure = {k: (d["detectes"], d["lots"]) for k, d in doc["sensibilite"].items()}
    if not all(doc[k] for k in ("lot21_avant", "lot21_zone1_seule", "lot21_zone2_seule")) or mesure != {
        "15": (60, 75), "25": (71, 75), "40": (73, 74),
    }:
        raise SystemExit("Écart du diagnostic v18 sur les lots v30")


if __name__ == "__main__":
    main()
