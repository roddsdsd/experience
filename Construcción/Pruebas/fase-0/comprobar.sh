#!/usr/bin/env bash
# Uso: ./comprobar.sh [URL_BASE]   (por defecto, wrangler dev en local)
# Falla si GET /fila no devuelve la fila sembrada en la rama desarrollo.
set -euo pipefail
base="${1:-http://localhost:8787}"
esperado='{"id":1,"texto":"hola desde Neon"}'
obtenido="$(curl -sS "$base/fila")"
if [[ "$obtenido" == "$esperado" ]]; then
  echo "OK: $obtenido"
else
  echo "FALLO: esperado $esperado, obtenido $obtenido" >&2
  exit 1
fi
