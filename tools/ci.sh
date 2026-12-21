#!/usr/bin/env bash
# Contrôles de l'arbre public, utilisables sans le dépôt Git de préparation.
set -euo pipefail
cd "$(dirname "$0")/.."
# Contrôler aussi les licences de la source avant toute préparation de la copie.
python3 -B tools/publication/chiffres.py --check
(cd results && shasum -a 256 -c ../docs/publication/BILAN.sha256)
# Dans la copie de travail avant diffusion, vérifier la politique puis tester sa projection.
if [[ -f tools/publication/inventaire.py ]]; then
    python3 -B -m unittest discover -s tests -p test_inventaire.py
    python3 -B -m unittest discover -s tests -p test_archive_rc.py
    python3 -B -m unittest discover -s tests -p test_inserer_explications.py
    python3 -B -m unittest discover -s tests -p test_coherence_publication.py
    python3 -B tools/publication/inventaire.py --check
    livraison=$(mktemp -d "$PWD/.livraison.XXXXXXXX")
    trap 'rm -rf -- "$livraison"' EXIT
    tools/publication/exporter.sh "$livraison"
    "$livraison/tools/ci.sh"
    exit 0
fi
export PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 TZ=UTC
(
    tmp=$(mktemp -d "$PWD/.ci.XXXXXXXX")
    export TMPDIR="$tmp"
    mutations=results/mutation_results.json
    restaurer() {
        if [[ -f "$tmp/mutations" ]]; then cp -p "$tmp/mutations" "$mutations"; fi
        rm -rf -- "$tmp"
    }
    trap restaurer EXIT
    trap 'exit 1' HUP INT TERM
    python3 -B tools/rules_archives_l4.py --check
    python3 -B tools/rules_archives_l4.py tools/rejeu_tests_l4.py
    python3 -B tools/note/empreintes.py
    lake build
    tools/audit.sh
    cp -p "$mutations" "$tmp/mutations"
    tools/mutation.sh
    python3 -B - "$mutations" <<'PY'
from pathlib import Path
import json
import sys
lignes = json.loads(Path(sys.argv[1]).read_bytes())
if len(lignes) != 10 or not all(d["as_expected"] and d["expected"] == d["got"] for d in lignes):
    raise SystemExit("Échec des mutations Lean")
PY
    cmp "$tmp/mutations" "$mutations"
    python3 -B tools/publication/controles.py --check
)
python3 -B tools/publication/scan.py --arbre .
echo "CI OK"
