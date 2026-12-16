#!/usr/bin/env bash
# Contrôles de l'arbre public, utilisables sans le dépôt Git de préparation.
set -euo pipefail
cd "$(dirname "$0")/.."
# Contrôler aussi les licences de la source avant toute préparation de la copie.
python3 -B tools/publication/chiffres.py --check
(cd results && shasum -a 256 -c ../docs/publication/BILAN.sha256)
# Dans le dépôt de préparation, vérifier la politique puis tester sa projection.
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
python3 -B - <<'PY'
import shutil
if shutil.disk_usage(".").free < 26 * 1024**3:
    raise SystemExit("Prévoir 26 Gio libres, dont 25 Gio de réserve.")
PY
(
    tmp=$(mktemp -d "$PWD/.ci.XXXXXXXX")
    export TMPDIR="$tmp"
    v18=work_l4v18/detect_shift_v18_test.json
    mutations=results/mutation_results.json
    restaurer() {
        if [[ -f "$tmp/v18" ]]; then cp -p "$tmp/v18" "$v18"; fi
        if [[ -f "$tmp/mutations" ]]; then cp -p "$tmp/mutations" "$mutations"; fi
        rm -rf -- "$tmp"
    }
    trap restaurer EXIT
    trap 'exit 1' HUP INT TERM
    python3 -B -m unittest discover -s tests
    python3 -B -m unittest discover -s tools
    python3 -B -m unittest tools.note.test_note
    python3 -B tools/note/empreintes.py
    python3 -B -m unittest discover -s work_l4v18 -p 'test_detect_v18.py'
    cp -p "$v18" "$tmp/v18"
    python3 -B work_l4v18/test_detect_v18.py
    python3 -B - "$v18" <<'PY'
from pathlib import Path
import json
import sys
doc = json.loads(Path(sys.argv[1]).read_bytes())
mesure = {k: (d["detectes"], d["lots"]) for k, d in doc["sensibilite"].items()}
if not all(doc[k] for k in ("lot21_avant", "lot21_zone1_seule", "lot21_zone2_seule")) or mesure != {
        "15": (60, 75), "25": (71, 75), "40": (73, 74)}:
    raise SystemExit("Écart du diagnostic v18 sur les lots v30")
PY
    cp -p "$tmp/v18" "$v18"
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
