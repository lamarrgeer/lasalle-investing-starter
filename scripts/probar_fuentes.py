"""Prueba real de fuentes alternativas sin registro para AAPL y comparación con el snapshot de Yahoo.

Fuentes:
  - SEC EDGAR (oficial): datos financieros y fechas de publicación. Requiere SEC_USER_AGENT="Nombre email".
  - Nasdaq.com (no oficial): precios diarios históricos. Sin clave.
  - Stooq: precios diarios. Desde 2026 pide clave (STOOQ_API_KEY, opcional, se obtiene por CAPTCHA).
Uso: python3 scripts/probar_fuentes.py
"""
import csv
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias/fuentes"
TICKER = "AAPL"
START, END = "2026-04-01", "2026-10-22"
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
BROWSER = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
MANIFEST = []


def yahoo_closes():
    with (ROOT / "lake/clean/prices.csv").open(encoding="utf-8") as stream:
        return {row["date"]: float(row["close"]) for row in csv.DictReader(stream) if row["ticker"] == TICKER}


def get(name, url, headers, secret=None, ext="json"):
    """Hace la petición, guarda la respuesta literal (raw) y devuelve (estado HTTP, cuerpo)."""
    shown = url.replace(secret, "***") if secret else url
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
            status, body = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, body = error.code, error.read()
    except urllib.error.URLError as error:
        status, body = None, str(error.reason).encode()
    path = OUT / f"{name}_{TICKER}_{STAMP}.{ext}"
    path.write_bytes(body)
    MANIFEST.append({"source": name, "file": path.name, "url": shown, "http_status": status,
                     "downloaded_at": datetime.now(timezone.utc).isoformat(),
                     "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)})
    print(f"\n=== {name}\nURL: {shown}\nHTTP: {status} · {len(body)} bytes · {path.relative_to(ROOT)}")
    return status, body


def parse(body):
    try:
        return json.loads(body)
    except ValueError:
        return None


def compare(series, yahoo):
    if not series:
        print("Sin precios en la respuesta.")
        return
    dates = sorted(series)
    common = sorted(set(series) & set(yahoo))
    print(f"Sesiones recibidas: {len(series)} · desde {dates[0]} hasta {dates[-1]}")
    print(f"Sesiones en común con el snapshot de Yahoo: {len(common)} de {len(yahoo)}")
    if common:
        diffs = {day: abs(series[day] / yahoo[day] - 1) for day in common}
        worst = max(diffs, key=diffs.get)
        print(f"Diferencia de cierre frente a Yahoo · media: {sum(diffs.values()) / len(diffs):.4%} · "
              f"máxima: {diffs[worst]:.4%} ({worst}: {series[worst]} frente a {yahoo[worst]:.4f})")


def sec_edgar():
    agent = os.environ.get("SEC_USER_AGENT", "").strip()
    if "@" not in agent:
        print('\nSEC_USER_AGENT no definida. Ejecuta: export SEC_USER_AGENT="Tu Nombre tu@email.com"')
        return
    headers = {"User-Agent": agent}
    _, body = get("sec_company_tickers", "https://www.sec.gov/files/company_tickers.json", headers)
    data = parse(body) or {}
    cik = next((item["cik_str"] for item in data.values() if item.get("ticker") == TICKER), None)
    if cik is None:
        print("No se ha encontrado el CIK del ticker.")
        return
    cik10 = f"{int(cik):010d}"
    print(f"CIK de {TICKER}: {cik10}")
    _, body = get("sec_net_income",
                  f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik10}/us-gaap/NetIncomeLoss.json", headers)
    data = parse(body) or {}
    facts = data.get("units", {}).get("USD", [])
    print(f"Empresa: {data.get('entityName')} · concepto: {data.get('tag')} · {len(facts)} datos publicados")
    if facts:
        first = min(item["end"] for item in facts)
        print(f"Histórico desde: {first}")
        latest = sorted(facts, key=lambda item: item["filed"])[-4:]
        for item in latest:
            print(f"  periodo {item.get('start', '?')} a {item['end']} · {item['form']} {item.get('fy')}{item.get('fp')}"
                  f" · publicado {item['filed']} · {item['val']:,} USD")


def nasdaq(yahoo):
    params = urllib.parse.urlencode({"assetclass": "stocks", "fromdate": START, "todate": END, "limit": 400})
    headers = {"User-Agent": BROWSER, "Accept": "application/json, text/plain, */*",
               "Accept-Language": "en-US,en;q=0.9", "Origin": "https://www.nasdaq.com",
               "Referer": "https://www.nasdaq.com/"}
    _, body = get("nasdaq", f"https://api.nasdaq.com/api/quote/{TICKER}/historical?{params}", headers)
    data = parse(body) or {}
    rows = (((data.get("data") or {}).get("tradesTable") or {}).get("rows")) or []
    series = {}
    for row in rows:
        day = datetime.strptime(row["date"], "%m/%d/%Y").date().isoformat()
        series[day] = float(row["close"].replace("$", "").replace(",", ""))
    if not series:
        print("Respuesta sin precios:", body[:300])
    compare(series, yahoo)


def stooq(yahoo):
    key = os.environ.get("STOOQ_API_KEY", "").strip()
    params = {"s": f"{TICKER.lower()}.us", "d1": START.replace("-", ""), "d2": END.replace("-", ""), "i": "d"}
    if key:
        params["apikey"] = key
    _, body = get("stooq", "https://stooq.com/q/d/l/?" + urllib.parse.urlencode(params),
                  {"User-Agent": BROWSER}, secret=key or None, ext="csv")
    text = body.decode("utf-8", errors="replace")
    if not text.startswith("Date"):
        print("Stooq no devuelve CSV (sin clave o cuota agotada). Inicio de la respuesta:")
        print(" ", " ".join(text.split())[:300])
        return
    series = {row["Date"]: float(row["Close"]) for row in csv.DictReader(text.splitlines()) if row.get("Close")}
    compare(series, yahoo)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    yahoo = yahoo_closes()
    print(f"Prueba de fuentes · {STAMP} · ticker {TICKER}")
    print(f"Referencia Yahoo (snapshot): {len(yahoo)} sesiones de {min(yahoo)} a {max(yahoo)}")
    sec_edgar()
    nasdaq(yahoo)
    stooq(yahoo)
    (OUT / f"manifest_{STAMP}.json").write_text(json.dumps(MANIFEST, indent=2), encoding="utf-8")
    print(f"\nManifiesto: evidencias/fuentes/manifest_{STAMP}.json")


if __name__ == "__main__":
    sys.exit(main())
