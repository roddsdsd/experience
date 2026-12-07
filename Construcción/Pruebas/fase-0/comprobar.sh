#!/usr/bin/env bash
# Uso: ./comprobar.sh [URL_BASE] [neon|d1]   (por defecto: wrangler dev en local, neon)
# Falla si la ruta no devuelve la fila sembrada en esa base de datos.
set -euo pipefail
base="${1:-http://localhost:8787}"
case "${2:-neon}" in
  neon) ruta=/fila;    esperado='{"id":1,"texto":"hola desde Neon"}' ;;
  d1)   ruta=/fila-d1; esperado='{"id":1,"texto":"hola desde D1"}' ;;
  *) echo "Base desconocida: $2 (usa neon o d1)" >&2; exit 2 ;;
esac
obtenido="$(curl -sS "$base$ruta")"
if [[ "$obtenido" == "$esperado" ]]; then
  echo "OK: $obtenido"
else
  echo "FALLO: esperado $esperado, obtenido $obtenido" >&2
  exit 1
fi
