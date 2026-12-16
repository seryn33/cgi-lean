#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 1 || $1 != B ]]; then
    echo "Seule l’option B est retenue. Utiliser tools/publication/choisir_licence.sh B" >&2
    exit 2
fi
cd "$(dirname "$0")/../.."
exec python3 -B tools/publication/chiffres.py --licence "$1"
