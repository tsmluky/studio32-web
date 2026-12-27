#!/usr/bin/env bash
# Todos los controles del sitio a la vez. Uso: bash _plantillas/comprobar.sh [python]
cd "$(dirname "$0")/.." || exit 1
PY=${1:-python}; T=$(mktemp -d); export PYTHONUTF8=1
for t in validar-discovery revisar-enlaces test-grafo revisar-grafo; do ("$PY" _plantillas/$t.py >"$T/$t" 2>&1; echo $? >"$T/$t.sal") & done
for t in test-calculator test-measurement test-demo-lifecycle; do (node _plantillas/$t.cjs >"$T/$t" 2>&1; echo $? >"$T/$t.sal") & done
wait; mal=0
for f in "$T"/*.sal; do n=$(basename "$f" .sal); s=$(cat "$f"); echo "$n: $s"; [ "$s" = 0 ] || { mal=1; tail -n 12 "$T/$n"; }; done
exit $mal
