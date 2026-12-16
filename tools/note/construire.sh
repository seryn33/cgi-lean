#!/bin/bash
# Reconstruction depuis la racine ou depuis un autre répertoire. Aucun téléchargement.
set -euo pipefail
cd "$(dirname "$0")/../.."
if [[ -n "${TMPDIR:-}" && ! -d "$TMPDIR" ]]; then unset TMPDIR; fi
export PYTHONDONTWRITEBYTECODE=1
python3 tools/note/chiffres.py
python3 -m tools.note.produire
python3 -m unittest tools.note.test_note

# Le moteur PDF peut utiliser un interpréteur local distinct de celui du projet.
documents=(docs/note/NOTE-METHODOLOGIQUE.html docs/note/METHODOLOGY-SUMMARY.html
           docs/echantillon/ECHANTILLON-30.html)
for candidat in "${PYTHON_PDF:-}" python3; do
    if [[ -n "$candidat" ]] && "$candidat" -c 'import reportlab, lxml.html, pypdf' 2>/dev/null; then
        "$candidat" tools/note/pdf.py "${documents[@]}"
        "$candidat" tools/note/verifier_pdf.py "${documents[@]}"
        exit 0
    fi
done
echo "HTML produits. Définir PYTHON_PDF avec un interpréteur muni de reportlab, lxml et pypdf pour les PDF." >&2
exit 1
