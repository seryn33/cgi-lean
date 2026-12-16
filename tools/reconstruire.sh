#!/bin/sh
set -eu
export PYTHONUTF8=1 PYTHONHASHSEED=0 TZ=UTC
exec python3 -B "$(dirname "$0")/reconstruire.py" "$@"
