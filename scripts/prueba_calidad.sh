#!/usr/bin/env bash
# Ejecuta una prueba de calidad sobre una copia del proyecto y guarda la evidencia.
# Uso: scripts/prueba_calidad.sh <sha|duplicado|nulo|pocas_sesiones|fin_de_semana>
set -u
MODO="${1:?Indica un modo}"
ORIG="$(cd "$(dirname "$0")/.." && pwd)"
COPIA="/tmp/lasalle_prueba_$MODO"
LOG="$ORIG/evidencias/calidad_$MODO.txt"
mkdir -p "$ORIG/evidencias"

# Copia limpia (Docker escribe como root, por eso el sudo de respaldo).
rm -rf "$COPIA" 2>/dev/null || sudo rm -rf "$COPIA"
mkdir -p "$COPIA"
cp -a "$ORIG/." "$COPIA/"
rm -rf "$COPIA/.venv" "$COPIA/.git" "$COPIA/evidencias"

huellas() {
  (cd "$COPIA" && sha256sum lake/curated/features.csv reports/quality.json artifacts/predictions.json)
}
raw_original() {
  sha256sum "$ORIG"/lake/raw/yahoo/*/*.json | sha256sum | cut -d' ' -f1
}

{
  echo "=== Prueba de calidad: $MODO · $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "Copia de trabajo: $COPIA"
  echo
  echo "--- Huella conjunta del raw ORIGINAL (antes)"
  raw_original
  echo "--- Huellas de las salidas de la copia (antes)"
  huellas
  echo
  python3 "$ORIG/scripts/fallo_controlado.py" "$COPIA" "$MODO"
  echo
  echo "--- ETL sobre la copia (últimas líneas)"
  (cd "$COPIA" && docker compose run --rm etl) > "/tmp/etl_$MODO.log" 2>&1
  CODIGO=$?
  grep -E "ValueError|\"engine\"" "/tmp/etl_$MODO.log" | tail -n 2
  echo "Código de salida del ETL: $CODIGO (0 = correcto, distinto de 0 = detenido)"
  echo
  echo "--- Huellas de las salidas de la copia (después)"
  huellas
  echo "--- reports/quality.json de la copia"
  cat "$COPIA/reports/quality.json"
  echo
  echo "--- Huella conjunta del raw ORIGINAL (después)"
  raw_original
} | tee "$LOG"
