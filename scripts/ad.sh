#!/usr/bin/env bash
# Voz + montagem de um criativo. Uso: scripts/ad.sh <nome>   (usa examples/ads/<nome>.json e <nome>_fala.json)
set -euo pipefail
cd "$(dirname "$0")/.."
N="$1"; RUN="data/runs/ad_$N"
python3 scripts/ad_voz.py "examples/ads/${N}_fala.json" "$RUN/voz"
python3 scripts/ad_montar.py "examples/ads/${N}.json" "$RUN"
