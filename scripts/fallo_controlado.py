"""Introduce un error en una COPIA del proyecto para probar los controles de calidad.

Uso: python3 scripts/fallo_controlado.py <carpeta_copia> <modo>
Modos:
  sha             cambia un precio de AAPL sin actualizar el manifiesto
  duplicado       repite la última sesión de AAPL
  nulo            pone a null un cierre de AAPL (descarte esperado, no error)
  pocas_sesiones  deja AAPL con solo 50 sesiones
  fin_de_semana   mueve una sesión de AAPL a un sábado

Salvo en el modo "sha", se recalcula la huella del manifiesto para que el error
llegue a los controles del ETL y no lo detenga antes la comprobación de integridad.
"""
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

MODES = ("sha", "duplicado", "nulo", "pocas_sesiones", "fin_de_semana")

if len(sys.argv) != 3 or sys.argv[2] not in MODES:
    sys.exit(f"Uso: python3 {sys.argv[0]} <carpeta_copia> <{'|'.join(MODES)}>")

copy = Path(sys.argv[1]).resolve()
mode = sys.argv[2]
original = Path(__file__).resolve().parents[1]
if copy == original:
    sys.exit("Esa carpeta es el proyecto original. Usa una copia.")

manifest_path = sorted((copy / "lake/raw/yahoo").glob("*/manifest.json"))[-1]
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
entry = next(item for item in manifest["files"] if item["ticker"] == "AAPL")
raw_path = manifest_path.parent / entry["file"]

doc = json.loads(raw_path.read_text(encoding="utf-8"))
result = doc["chart"]["result"][0]
timestamps = result["timestamp"]
closes = result["indicators"]["quote"][0]["close"]

if mode == "sha":
    closes[0] = round(closes[0] * 1.01, 4)
elif mode == "duplicado":
    timestamps.append(timestamps[-1])
    closes.append(closes[-1])
elif mode == "nulo":
    closes[10] = None
elif mode == "pocas_sesiones":
    del timestamps[:-50]
    del closes[:-50]
elif mode == "fin_de_semana":
    moment = datetime.fromtimestamp(timestamps[10], timezone.utc)
    while moment.weekday() != 5:  # 5 = sábado
        moment += timedelta(days=1)
    timestamps[10] = int(moment.timestamp())

raw_path.write_text(json.dumps(doc), encoding="utf-8")

if mode != "sha":
    entry["sha256"] = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

print(f"Copia modificada en modo '{mode}': {raw_path}")
