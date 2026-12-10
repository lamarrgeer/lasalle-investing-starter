# Diccionario de datos

Recorrido de los datos: **raw (JSON de Yahoo) → clean (precios diarios) → curated (señales por empresa) → selección → API**.

- Código de lectura del raw: `prepare.py` (función `read_raw`).
- Código de transformación: `etl_spark.py` (PySpark).
- Snapshot de referencia: `lake/raw/yahoo/20261023T182525773928Z/`.

---

## 1. Manifiesto de descarga (`lake/raw/yahoo/<descarga>/manifest.json`)

Describe la descarga. No se transforma; sirve para la trazabilidad y para comprobar la integridad.

| Campo | Tipo | Significado | Uso |
|---|---|---|---|
| `source` | texto | Proveedor de la descarga (`Yahoo Finance chart`) | Procedencia |
| `files[].ticker` | texto | Símbolo descargado (p. ej. `AAPL`) | Es el valor que se copia a la columna `ticker` |
| `files[].file` | texto | Nombre del JSON raw (`AAPL.json`) | Localiza el original |
| `files[].url` | texto | Petición exacta al endpoint `v8/finance/chart` | Permite repetir la descarga |
| `files[].provider` | texto | Proveedor del fichero | Procedencia |
| `files[].downloaded_at` | fecha-hora ISO 8601 con zona UTC | Momento de la descarga | Corte temporal del snapshot |
| `files[].sha256` | texto (64 hex) | Huella del fichero original | `read_raw` la recalcula y se detiene si el raw ha cambiado |
| `files[].requested_start` | fecha `AAAA-MM-DD` | Inicio del rango pedido (2026-04-01) | Documenta el periodo |
| `files[].requested_end` | fecha `AAAA-MM-DD` | Fin del rango pedido (2026-10-22) | Documenta el periodo |

En la URL, `period1=1775001600` y `period2=1792713600` son timestamps Unix en segundos: el 2026-04-01 00:00 UTC y el 2026-10-23 00:00 UTC. `interval=1d` indica velas diarias.

El ETL usa siempre el último manifiesto disponible (`sorted(...)[-1]`), es decir, la descarga más reciente.

---

## 2. Raw → clean (`<TICKER>.json` → `lake/clean/prices`)

Cada JSON raw es la respuesta literal del endpoint `chart` de Yahoo. Solo se aprovechan tres datos: el símbolo, la fecha y el cierre.

| Campo de origen | Tipo origen | Columna clean | Tipo clean | Conversión |
|---|---|---|---|---|
| `files[].ticker` del manifiesto (no se lee `meta.symbol`) | texto | `ticker` | string | Se copia sin cambios |
| `chart.result[0].timestamp[i]` | entero (segundos Unix) | `date` | date | En `read_raw`: `datetime.fromtimestamp(ts, timezone.utc).date().isoformat()` → texto `AAAA-MM-DD`. Después Spark lo convierte a `DateType` con `F.to_date("date")` |
| `chart.result[0].indicators.quote[0].close[i]` | número decimal o `null` | `close` | double | Si es `null`, se descarta y se cuenta en `rejected_null_close`. Si no, se valida con `finite()` (rechaza NaN/infinito) y se conserva sin redondear, en la moneda del proveedor (USD) |
| `chart.result[0].indicators.quote[0].open / high / low / volume` | números | — | — | No se usan; se conservan solo en raw |
| `chart.result[0].indicators.adjclose[0].adjclose` | números | — | — | No se usa: la selección trabaja con el cierre no ajustado |
| `chart.result[0].meta.*` (currency, exchangeName, timezone…) | varios | — | — | No se copia; sirve para comprobar la moneda y el mercado |

La posición `i` relaciona los arrays: el timestamp `i` corresponde al cierre `i`. `read_raw` comprueba que ambos arrays tienen la misma longitud.

### Columnas de partición (solo en Parquet)

| Columna | Tipo | Conversión | Motivo |
|---|---|---|---|
| `year` | int | `F.year(date)` | Partición `year=2026/` |
| `month` | int | `F.month(date)` | Partición `month=4/` … `month=10/` |

Ruta resultante: `lake/clean/prices/year=AAAA/month=M/part-*.snappy.parquet`. El fichero `lake/clean/prices.csv` contiene las mismas filas con las columnas `ticker,date,close`, sin las particiones.

**Clave primaria de clean:** (`ticker`, `date`). Snapshot: 1.420 filas = 10 empresas × 142 sesiones.

---

## 3. Clean → curated (`lake/clean/prices` → `lake/curated/features`)

Una fila por empresa, calculada en la **última sesión disponible**. Las ventanas se cuentan en **sesiones bursátiles** (filas ordenadas por `date` dentro de cada `ticker`), no en días naturales.

| Columna curated | Tipo | Origen | Cálculo |
|---|---|---|---|
| `ticker` | string | `clean.ticker` | Se copia |
| `snapshot_date` | date | `clean.date` | Fecha de la última fila de cada ticker (`row_number` ordenado por fecha descendente = 1). Debe ser la misma para todas las empresas |
| `observations` | int | `clean.close` | Número de cierres válidos del ticker (`count(close)`). Mínimo exigido: 61 |
| `return_5` | double | `clean.close` | `close_t / close_(t-5) − 1`: retorno de las últimas 5 sesiones |
| `return_20` | double | `clean.close` | `close_t / close_(t-20) − 1`: retorno de las últimas 20 sesiones |
| `return_60` | double | `clean.close` | `close_t / close_(t-60) − 1`: retorno de las últimas 60 sesiones. No puede ser nulo |
| `volatility_20` | double | `daily_return` (intermedia) | Desviación típica poblacional (`stddev_pop`) de los retornos diarios de las últimas 20 filas (ventana `-19..0`) |

**Columna intermedia (no se guarda):** `daily_return = close_t / close_(t-1) − 1`.

**Unidades:** los retornos y la volatilidad son fracciones (`0.0181` = +1,81 %). La volatilidad es diaria, sin anualizar.

Ruta resultante: `lake/curated/features/snapshot_date=AAAA-MM-DD/part-*.snappy.parquet`. Spark también exporta `lake/curated/features.csv`, que lee `publish.py`, para que la API no necesite cargar Spark.

**Clave primaria de curated:** (`ticker`, `snapshot_date`).

---

## 4. Reglas de calidad aplicadas en la transformación

| Control | Dónde | Acción si falla |
|---|---|---|
| SHA-256 del raw ≠ manifiesto | `read_raw` (`prepare.py`) | Error: raw modificado, se detiene |
| Nº de timestamps ≠ nº de cierres | `read_raw` | Error: arrays desalineados, se detiene |
| Cierre `null` | `read_raw` | Se descarta la fila y se cuenta en `rejected_null_close` |
| Cierre no finito (NaN, infinito) | `read_raw` (`finite`) | Error, se detiene |
| Cierre `<= 0` | `read_raw` y `etl_spark.py` | Error, se detiene |
| Ningún precio válido | `read_raw` | Error, se detiene |
| Clave (`ticker`, `date`) duplicada | `etl_spark.py` | Error: se detiene sin escribir |
| `date` o `close` nulos | `etl_spark.py` | Error, se detiene |
| Menos de 61 sesiones o `return_60` nulo | `etl_spark.py` | Error, se detiene |
| `snapshot_date` distinta entre empresas | `etl_spark.py` | Error, se detiene |
| Recuento del Parquet releído ≠ filas leídas | `etl_spark.py` | Error: no se actualizan `features.csv` ni `quality.json` |

Los recuentos de cada ejecución se guardan en `reports/quality.json` (`read`, `rejected_null_close`, `clean`, `companies`, `snapshot_date`, `parquet_reread`).

---

## 5. Ejemplo trazado (AAPL)

| Etapa | Valor |
|---|---|
| Manifiesto | `ticker=AAPL`, `file=AAPL.json`, `sha256=f182b942…`, `downloaded_at=2026-10-23T18:25:25Z` |
| Raw | `timestamp` de la sesión del 2026-04-01 con `quote[0].close = 255.6300048828125` |
| Clean | `AAPL, 2026-04-01, 255.6300048828125` (partición `year=2026/month=4`) |
| Curated | `AAPL, 2026-10-22, 142, return_5=0.0182, return_20=0.0366, return_60=0.0297, volatility_20=0.0105` |
| Selección | `reports/selection.json` → `artifacts/predictions.json` → `GET /api/predictions` |
