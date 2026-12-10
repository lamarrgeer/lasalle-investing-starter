# LaSalle Investing · repositorio de partida

Base común de los proyectos del curso: **datos ya descargados, ETL de referencia, selección Top 3 y API funcional**. Se mantiene el mismo código de selección inicial para todos. Cambiar la estrategia es opcional.

La plataforma del campeonato la mantiene el profesor. Quien quiera colaborar puede proponer mejoras mediante issues y pull requests en [el repositorio de la plataforma](https://github.com/ericbellet/proyecto_lasalle_2026_2027). Esa colaboración es voluntaria.

## 1. Crea tu repositorio en GitHub

Un **fork** es tu copia del proyecto del profesor dentro de GitHub. Primero creas esa copia en tu cuenta y después la descargas al ordenador con `git clone`.

### A. Hacer el fork en tu cuenta

1. Abre [GitHub](https://github.com) e inicia sesión con **Sign in**. Si todavía no tienes una cuenta personal, créala antes de continuar.
2. Abre [ericbellet/lasalle-investing-starter](https://github.com/ericbellet/lasalle-investing-starter). Comprueba el propietario y el nombre para asegurarte de que estás en la base del alumnado.
3. Busca **Fork** arriba a la derecha, junto a las notificaciones y las estrellas. Pulsa el botón. Si aparece un menú, elige **Create a new fork**.

![Botón Fork señalado en el repositorio real de partida](docs/github-fork.png)

4. En el formulario, elige estos valores:

| Campo | Qué debes poner |
|---|---|
| **Owner** | Tu usuario personal de GitHub |
| **Repository name** | `lasalle-investing-starter`; conserva el nombre para seguir los comandos del curso |
| **Description** | Opcional; puedes mantener la que aparece |
| **Copy the main branch only** | Mantén la casilla marcada para copiar la rama de trabajo inicial |

5. Pulsa el botón verde **Create fork**, al final del formulario. Espera a que GitHub abra tu nuevo repositorio.
6. Comprueba que el propietario que aparece arriba es **tu usuario**. Debajo del nombre verás **forked from ericbellet/lasalle-investing-starter**: esa referencia confirma el origen de la copia.

**Resultado:** ya tienes tu repositorio en GitHub. Todavía no has descargado sus archivos al ordenador. Si GitHub indica que ya tienes un fork, abre esa copia desde tu cuenta y continúa con el apartado B.

### B. Descargar tu fork al ordenador

1. Entra en tu fork y pulsa **Code → Local → HTTPS**.
2. Copia la URL completa con el botón de copiar. Comprueba que el propietario de la URL es tu usuario.
3. Abre una terminal en la carpeta donde quieras guardar el trabajo. Escribe `git clone`, deja un espacio, pega la URL copiada y pulsa Intro. No escribas literalmente `TU_USUARIO`.
4. Espera a que termine la descarga. Aparecerá la carpeta `lasalle-investing-starter`.
5. Entra en ella y comprueba la conexión con GitHub:

```bash
cd lasalle-investing-starter
git remote -v
```

Las líneas de `origin` deben apuntar a tu fork, con tu usuario como propietario. Al terminar debes tener **el fork en GitHub y la carpeta del proyecto en tu ordenador**.

### C. Instalar las dependencias

Desde esa misma carpeta, ejecuta:

```bash
uv sync --locked --python 3.11
```

Referencia: [documentación oficial de GitHub sobre forks](https://docs.github.com/en/pull-requests/how-tos/work-with-forks/fork-a-repo).

## 2. Arranca la API con los datos incluidos

```bash
uv run uvicorn app:app --reload
```

Abre [las selecciones](http://127.0.0.1:8000/api/predictions), [el estado](http://127.0.0.1:8000/api/health) o [Swagger](http://127.0.0.1:8000/docs). La respuesta inicial ya contiene nueve selecciones: tres de `1W`, tres de `1M` y tres de `3M`. El nombre inicial es un ejemplo.

## 3. Configura tu nombre, acciones y fondos

Edita `config.toml`: escribe el nombre con el que te ha registrado el profesor y tu lista de tickers. **Puedes elegir acciones de cualquier país, fondos de inversión y ETF.** El snapshot inicial no limita tu universo. Comprueba el identificador, moneda e histórico de cada instrumento y que la plataforma pueda recuperar su cotización o valor liquidativo al resolver las selecciones. Necesitas al menos tres instrumentos distintos con datos suficientes.

Con el universo inicial puedes publicar de inmediato:

```bash
uv run python publish.py
```

Recarga `/api/predictions`: debe aparecer tu nombre. Dos consultas conservan la misma fecha y resultado. Para detener el servidor utiliza `Ctrl+C`.

Si añades una acción sin datos, el publicador lo indica y conserva la última salida correcta. Descargar nuevas acciones requiere actualizar la entrada como explica el apartado 7.

## 4. Localiza los datos raw y el Data Lake

**Raw es la respuesta original del proveedor, guardada antes de limpiar o transformar.** En esta base está en `lake/raw/yahoo/<descarga>/`. Cada JSON contiene la respuesta literal de una empresa; `manifest.json` guarda URL, fecha de descarga y huella SHA-256.

```text
lake/
  raw/yahoo/<descarga>/<TICKER>.json
  raw/yahoo/<descarga>/manifest.json
  clean/prices.csv
  curated/features.csv
artifacts/predictions.json
reports/quality.json
reports/selection.json
```

El snapshot incluido contiene **1.420 cierres diarios reales de diez empresas, del 1 de abril al 22 de octubre de 2026**. Su procedencia está en [DATOS.md](DATOS.md). Es una copia fija: no se actualiza por consultar la API. Comprueba su fecha antes de utilizarla en un ciclo nuevo.

No cambies los originales para arreglar datos. Corrige la transformación y escribe en clean o curated. Una nueva descarga crea otra carpeta raw. El cargador comprueba las huellas para detectar cambios accidentales.

## 5. Ejecuta el ETL con PySpark

Necesitas Docker en funcionamiento. Desde la raíz de tu copia:

```bash
docker compose run --rm etl
uv run python publish.py
```

La primera ejecución descarga la imagen de Spark. El contenedor procesa los originales incluidos, guarda Parquet en `lake/clean/prices/` y `lake/curated/features/`, relee los precios y actualiza el informe de calidad. También exporta `lake/curated/features.csv`, que utiliza el publicador.

Inspecciona `reports/quality.json`: el snapshot inicial debe producir 1.420 precios, diez empresas y la misma cantidad al releer Parquet. Los ficheros Parquet generados están excluidos de Git; conserva evidencias y las instrucciones para reproducirlos.

El fichero `prepare.py` es el preparador Python del snapshot de referencia. RA1 trabaja con `etl_spark.py`; no basta con ejecutar únicamente el preparador.

## 6. Mantén la selección común o cámbiala

`strategy.py` contiene la función común `score(row, horizon)`. Puedes dejarla como viene. El resto del trabajo se centra en datos, calidad, organización y reproducción.

Si quieres otro criterio para el Top 3, modifica esa función, documenta el cambio y ejecuta `uv run python publish.py`. El publicador aplica la regla al universo configurado y toma las tres primeras acciones de cada horizonte. No cambies el contrato HTTP.

Los candidatos completos se guardan en `reports/selection.json`. Un score ordena empresas y no debe presentarse como una probabilidad.

## 7. Actualizar o ampliar datos

El arranque no necesita ninguna descarga. Para actualizar la muestra con el adaptador incluido, configura primero los tickers y elige un rango con al menos 61 sesiones válidas por empresa:

```bash
uv run python download.py --start 2026-04-01 --end 2026-10-22
docker compose run --rm etl
uv run python publish.py
```

Adapta las fechas al periodo que necesites. Este adaptador utiliza un acceso web de Yahoo Finance que puede cambiar; no es una API oficial garantizada. Investiga otras fuentes y sustituye el adaptador si ofrecen mejor cobertura, histórico, documentación o condiciones para tu caso. Conserva siempre las respuestas raw y su procedencia.

## 8. Opciones de almacenamiento

**Puedes completar todos los requisitos obligatorios de RA1 con los ficheros en local. Se concederán puntos extra si guardas los datos en AWS S3, Azure Data Lake o un servicio similar** y demuestras escritura, lectura desde el ETL y recuperación. También puedes investigar Cloudflare R2 y Supabase Storage. Distingue cuota gratuita mensual de créditos temporales o de estudiante y revisa las condiciones de tu cuenta.

Un bucket es un contenedor de ficheros. Puedes conservar prefijos `raw/`, `clean/` y `curated/`. Supabase Storage guarda ficheros; las tablas PostgreSQL corresponden al warehouse de RA2. No subas credenciales a GitHub.

## 9. Comprueba y publica

```bash
uv run pytest -q
```

El repositorio incluye comprobaciones de universo configurable, fallos que conservan el artefacto, integridad raw y estabilidad de la API. GitHub Actions ejecuta las pruebas al subir cambios.

Para construir una imagen de la API, después de publicar tu nombre y resultado:

```bash
docker build -t mi-api-inversion .
docker run --rm -p 8000:8000 mi-api-inversion
```

Elige un alojamiento que sirva esa API por HTTPS y conserva el artefacto después de reiniciar. No se incluye un despliegue automático ni se contrata un servicio. La URL pública debe devolver directamente el JSON, sin login ni una página HTML. Entrega al profesor tu nombre y la URL completa de `/api/predictions`.

## Continuidad de los RA

- **RA1:** inspeccionar y adaptar el ETL, justificar el lake, aplicar calidad e investigar fuentes. La selección común ya está resuelta; cambiarla es opcional.
- **RA2:** cargar el warehouse, entrenar y evaluar ML frente a la versión `v1` que hayas conservado.
- **RA3:** añadir herramientas y agentes, evaluar frente a `v2` y conservar el contrato de la API.











###### PASO 5
## ETL con PySpark (`etl_spark.py`)

El ETL se ejecuta dentro de Docker con `docker compose run --rm etl`. Lee la descarga raw más reciente, valida los datos, calcula señales por empresa y escribe las zonas clean y curated en Parquet. La API no ejecuta Spark: solo sirve el artefacto que genera después `publish.py`.

El detalle de cada campo y su conversión está en [docs/diccionario.md](docs/diccionario.md).

### Configuración de Spark

| Opción | Valor | Motivo |
|---|---|---|
| `master` | `local[2]` | Spark en modo local con 2 hilos dentro del contenedor; no se necesita un clúster para 1.420 filas |
| `spark.sql.session.timeZone` | `UTC` | Las fechas se interpretan igual en cualquier máquina, y coinciden con la conversión UTC de `read_raw` |
| `spark.sql.shuffle.partitions` | `2` | El valor por defecto (200) crearía cientos de ficheros vacíos con un volumen tan pequeño. Por eso cada mes tiene 2 ficheros `part-0000X` |

### 1. Extracción (E)

```python
manifests = sorted((ROOT / "lake/raw/yahoo").glob("*/manifest.json"))
rows, nulls = read_raw(manifests[-1])
```

- Busca todos los manifiestos en `lake/raw/yahoo/*/` y elige el último. Las carpetas se nombran con la fecha de descarga (`20261023T182525773928Z`), así que el orden alfabético equivale al cronológico.
- `read_raw` (en `prepare.py`) abre cada JSON indicado en el manifiesto y:
  - recalcula el SHA-256 y se detiene si el original ha cambiado;
  - extrae `timestamp` y `quote[0].close`;
  - descarta los cierres nulos y los cuenta en `nulls`;
  - devuelve una lista de filas `{ticker, date, close}`.
- Si no existe ningún manifiesto, el ETL se detiene con "Faltan los datos raw incluidos".
- El raw solo se lee; el ETL nunca lo modifica.

### 2. Transformación (T)

**a) Creación del DataFrame y tipado**

```python
prices = spark.createDataFrame(rows).withColumn("date", F.to_date("date"))
```

La fecha llega como texto `AAAA-MM-DD` y se convierte al tipo `date` de Spark.

**b) Controles de calidad antes de calcular**

| Control | Código | Acción |
|---|---|---|
| Claves duplicadas (`ticker`, `date`) | `groupBy("ticker","date").count().filter("count > 1")` | Error "Claves duplicadas" |
| Fecha nula, cierre nulo o cierre ≤ 0 | `filter(date.isNull() \| close.isNull() \| close <= 0)` | Error "Fechas o precios inválidos" |

Si algún control falla, el ETL se detiene antes de escribir nada.

**c) Cálculo de señales con funciones de ventana**

Se define una ventana por empresa ordenada por fecha (`Window.partitionBy("ticker").orderBy("date")`). Cada empresa se calcula por separado y siempre en orden cronológico.

| Columna | Cálculo |
|---|---|
| `daily_return` (intermedia) | `close / lag(close, 1) − 1` |
| `volatility_20` | `stddev_pop(daily_return)` sobre las últimas 20 filas (`rowsBetween(-19, 0)`) |
| `return_5`, `return_20`, `return_60` | `close / lag(close, n) − 1`, con n = 5, 20 y 60 sesiones |
| `observations` | `count(close)` del ticker |

**d) Selección de la última sesión**

Con una segunda ventana ordenada por fecha descendente, `row_number() = 1` se queda con la fila más reciente de cada empresa. Su fecha pasa a llamarse `snapshot_date`. Resultado: una fila por empresa.

**e) Controles sobre las señales**

| Control | Acción |
|---|---|
| `return_60` nulo u `observations < 61` | Error "Faltan al menos 61 sesiones para alguna empresa" (hacen falta 60 sesiones anteriores para calcular `return_60`) |
| Distintas `snapshot_date` entre empresas | Error "Las fechas finales no coinciden" (todas deben compararse en el mismo corte) |

### 3. Carga / escritura (L)

| Salida | Formato | Partición | Contenido |
|---|---|---|---|
| `lake/clean/prices/` | Parquet (Snappy) | `year`, `month` | Precios diarios validados: `ticker`, `date`, `close` |
| `lake/curated/features/` | Parquet (Snappy) | `snapshot_date` | Una fila por empresa con las señales |
| `lake/curated/features.csv` | CSV | — | Copia pequeña de curated para `publish.py` |
| `reports/quality.json` | JSON | — | Recuentos de la ejecución |

Ambas escrituras usan `mode("overwrite")`: al repetir el ETL con el mismo snapshot, la salida se reemplaza en lugar de acumularse, así que **no aparecen duplicados**.

**Comprobación de relectura:** tras escribir, Spark vuelve a leer `lake/clean/prices` y compara el número de filas con las leídas del raw. Si no coinciden, se detiene y **no** actualiza `features.csv` ni `quality.json`, de modo que `publish.py` sigue usando la última salida correcta.

### Por qué se particiona así

**Clean → `year` / `month`**
- Los precios son una serie temporal: las consultas habituales filtran por periodo ("precios de septiembre"). Con esta partición Spark lee solo las carpetas necesarias (*partition pruning*).
- La partición por día crearía ~140 carpetas con ficheros diminutos, lo que es ineficiente. La partición por año y mes da 7 carpetas en el snapshot.
- Una nueva descarga con meses posteriores añade carpetas nuevas sin reorganizar las anteriores.
- No se particiona por `ticker` porque con 10 empresas daría carpetas demasiado pequeñas y las consultas temporales tendrían que abrirlas todas.

**Curated → `snapshot_date`**
- Cada ejecución produce una "foto" de las señales en una fecha de corte. Particionar por esa fecha permite identificar de qué corte sale cada selección y comparar cortes en RA2.
- La API y el publicador siempre necesitan un único corte, que se encuentra leyendo una sola carpeta.

### Resultado esperado con el snapshot incluido

```text
{"engine": "pyspark", "prices": 1420, "companies": 10, "parquet_reread": 1420}
```

| Recuento (`reports/quality.json`) | Valor |
|---|---|
| `clean` | 1420 |
| `companies` | 10 |
| `snapshot_date` | 2026-10-22 |
| `parquet_reread` | 1420 |

### Limitaciones detectadas

- `mode("overwrite")` sobre la carpeta completa borra los cortes anteriores de curated. Si se quiere conservar el historial de `snapshot_date`, habría que usar sobrescritura dinámica de particiones (`spark.sql.sources.partitionOverwriteMode=dynamic`) o Delta Lake.
- El Parquet de clean se escribe antes de la comprobación de relectura. Si esa comprobación falla, clean puede quedar reescrito, aunque `features.csv`, `quality.json` y la API no cambian.
- Solo se procesa la última descarga raw; las anteriores se conservan pero no se combinan.
- Se usa el cierre sin ajustar (`close`), así que dividendos y *splits* pueden distorsionar los retornos.










###### PASO 6
## Calidad de datos

### Informe de calidad (`reports/quality.json`)

Cada ejecución del ETL genera un informe con los recuentos del proceso. Con el snapshot incluido obtengo:

| Campo | Valor | Significado |
|---|---|---|
| `read` | 1420 | Filas leídas del raw (válidas + descartadas) |
| `rejected_null_close` | 0 | Filas descartadas por cierre nulo |
| `clean` | 1420 | Filas válidas escritas en `lake/clean/prices` |
| `parquet_reread` | 1420 | Filas recuperadas al releer el Parquet; debe coincidir con `clean` |
| `companies` | 10 | Empresas con señales en curated |
| `snapshot_date` | 2026-10-22 | Fecha de corte común a todas las empresas |
| `requested_range` | 2026-04-01 a 2026-10-22 | Rango pedido al proveedor según el manifiesto |
| `suspicious_daily_moves` | 0 | Movimientos diarios superiores al ±50 % (anomalías identificadas) |
| `source_manifest` | `lake/raw/yahoo/20261023T182525773928Z/manifest.json` | Descarga raw procesada |

Cuadre: `read = clean + rejected_null_close` y `clean = parquet_reread`.

### Política de errores

Cada control tiene una acción concreta. Hay tres tipos de acción: **rechazar** una fila, **identificar** una anomalía (se cuenta en el informe) o **detener** el proceso para que no se publique una salida inválida.

| Control | Dónde | Acción |
|---|---|---|
| Huella SHA-256 del raw distinta de la del manifiesto | `prepare.read_raw` | Detener: el raw ha sido modificado |
| Número de timestamps distinto del de cierres | `prepare.read_raw` | Detener: arrays desalineados |
| Cierre nulo | `prepare.read_raw` | Rechazar la fila y contarla en `rejected_null_close` |
| Cierre no finito (NaN o infinito) | `common.finite` | Detener |
| Cierre ≤ 0 | `prepare.read_raw` y `etl_spark.py` | Detener |
| Clave (`ticker`, `date`) duplicada | `etl_spark.py` | Detener |
| Fecha nula | `etl_spark.py` | Detener |
| **Sesión en sábado o domingo** (añadido) | `etl_spark.py` | Detener: indica un error de fechas o de zona horaria |
| **Fecha fuera del rango del manifiesto** (añadido) | `etl_spark.py` | Detener: la descarga no corresponde a lo pedido |
| **Movimiento diario > ±50 %** (añadido) | `etl_spark.py` | Identificar: se cuenta en `suspicious_daily_moves` para revisar *splits* o errores |
| Menos de 61 sesiones o `return_60` nulo | `etl_spark.py` | Detener: cobertura insuficiente |
| `snapshot_date` distinta entre empresas | `etl_spark.py` | Detener: las empresas no comparten el corte |
| Recuento del Parquet releído ≠ filas leídas | `etl_spark.py` | Detener antes de actualizar `features.csv` y `quality.json` |
| Ticker configurado sin datos en curated | `publish.py` | Detener: se conserva la última publicación correcta |
| Score no finito o contrato inválido | `publish.py` / `common.validate_payload` | Detener: se conserva la última publicación correcta |

Como `features.csv` y `quality.json` solo se escriben al final, y `publish.py` valida todo antes de sustituir el artefacto (escritura atómica con fichero temporal), un fallo nunca deja una publicación a medias.

### Fallos controlados

He probado los controles **sobre una copia del proyecto en `/tmp`**, nunca sobre los originales:

- `scripts/fallo_controlado.py` introduce un error concreto en el raw de AAPL de la copia. Salvo en la prueba de integridad, recalcula la huella del manifiesto para que el error llegue a los controles del ETL.
- `scripts/prueba_calidad.sh <modo>` crea la copia, guarda las huellas de las salidas y del raw original, introduce el error, ejecuta el ETL de Docker sobre la copia y vuelve a guardar las huellas.

| Prueba | Error introducido | Resultado | ¿Se publicó? | Evidencia |
|---|---|---|---|---|
| `sha` | Precio de AAPL alterado sin actualizar el manifiesto | `El raw ha cambiado` | No, salidas sin cambios | `evidencias/calidad_sha.txt` |
| `duplicado` | Última sesión de AAPL repetida | `Claves duplicadas.` | No | `evidencias/calidad_duplicado.txt` |
| `fin_de_semana` | Una sesión movida a sábado | `Hay sesiones en sábado o domingo.` | No | `evidencias/calidad_fin_de_semana.txt` |
| `pocas_sesiones` | AAPL reducida a 50 sesiones | `Faltan al menos 61 sesiones…` | No | `evidencias/calidad_pocas_sesiones.txt` |
| `nulo` | Un cierre de AAPL a `null` | ETL correcto: `read 1420`, `rejected_null_close 1`, `clean 1419` | Sí, con la fila descartada y contada | `evidencias/calidad_nulo.txt` |
| Publicador | Configuración con ORCL, sin datos | `Faltan datos de ORCL` | No, el artefacto conserva la misma huella | `evidencias/calidad_publicador.txt` |

En todas las pruebas la huella conjunta del raw original es la misma antes y después.

Para repetir una prueba:

```bash
scripts/prueba_calidad.sh duplicado   # o sha, nulo, pocas_sesiones, fin_de_semana
```

### Reproceso

He ejecutado dos veces seguidas el ETL con el mismo snapshot (`evidencias/reproceso.txt`) y he comprobado que:

- el raw permanece intacto (huellas SHA-256 idénticas antes y después);
- los recuentos de `quality.json` son idénticos (sin contar `generated_at`);
- `features.csv` es idéntico, así que el mismo dato y el mismo código dan el mismo resultado;
- el Parquet de clean tiene 1420 filas y 1420 claves únicas, es decir, 0 duplicados, gracias a la escritura con `mode("overwrite")`.

La comprobación de duplicados se ejecuta con Spark en Docker:

```bash
docker compose run --rm etl --master "local[1]" /workspace/scripts/comprobar_duplicados.py
```

### Limitaciones

- Las fechas se calculan en UTC. En bolsas de Asia-Pacífico, una sesión del lunes puede caer en domingo UTC; el control de fin de semana lo detectaría y habría que usar la zona horaria del mercado (`meta.exchangeTimezoneName`).
- El umbral del 50 % es fijo. Una acción muy volátil o un *split* real lo pueden superar; por eso solo se identifica y no detiene el proceso.




###### PASO 7
## Investigación de fuentes de datos

El snapshot del proyecto procede de Yahoo Finance, que no es una API oficial. He investigado fuentes alternativas que **no requieren crear una cuenta** y he hecho peticiones reales para AAPL con `scripts/probar_fuentes.py`. El script guarda la respuesta literal de cada fuente (raw) y un manifiesto con URL, hora, código HTTP y SHA-256 en `evidencias/fuentes/`, y compara los cierres con los de mi snapshot de Yahoo.

```bash
export SEC_USER_AGENT="Nombre email"   # exigido por la SEC; no se guarda en ningún fichero
uv run python scripts/probar_fuentes.py | tee evidencias/fuentes/resumen.txt
```

### Comparación

| Criterio | Yahoo Finance (actual) | SEC EDGAR | Nasdaq.com | Stooq |
|---|---|---|---|---|
| Enlace | query1.finance.yahoo.com | https://www.sec.gov/search-filings/edgar-application-programming-interfaces | https://www.nasdaq.com (endpoint `api.nasdaq.com/api/quote/<TICKER>/historical`) | https://stooq.com |
| Tipo de dato | Precios diarios OHLCV | Datos financieros oficiales (XBRL de 10-K y 10-Q) e historial de publicaciones | Precios diarios OHLCV | Precios diarios OHLCV |
| Oficial | No | Sí, organismo regulador de EE. UU. | No, endpoint interno de la web | No |
| Autenticación | Ninguna | Sin clave; cabecera `User-Agent` con nombre y email | Ninguna; cabeceras de navegador | Clave obtenida por CAPTCHA desde 2026 |
| Cuotas | No documentadas | 10 peticiones por segundo | No documentadas | Cuota diaria no publicada |
| Cobertura | Global (acciones, fondos, ETF) | Solo empresas que presentan informes a la SEC | Valores cotizados en EE. UU. | Global |
| Histórico comprobado | 142 sesiones (snapshot) | Beneficio neto de AAPL desde 2007 (341 datos) | 142 sesiones del 2026-04-01 al 2026-10-22 | No comprobado |
| Fecha de publicación | No aplica | Sí, campo `filed` en cada dato | No aplica | No aplica |
| Resultado de mi prueba | Fuente del snapshot | HTTP 200, CIK 0000320193 | HTTP 200, 142/142 sesiones iguales a Yahoo | Error de certificado SSL desde mi red |
| Evidencia | `lake/raw/yahoo/` | `evidencias/fuentes/sec_*.json` | `evidencias/fuentes/nasdaq_*.json` | `evidencias/fuentes/stooq_*.csv` |

### Resultados

**Nasdaq.com.** Devuelve las mismas 142 sesiones que mi snapshot, con una diferencia de cierre del 0,0000 % (media y máxima). Las dos fuentes publican el cierre sin ajustar. Sirve como **fuente de contraste o de respaldo** para los precios, pero tiene el mismo problema que Yahoo: es un acceso no oficial que puede cambiar o bloquearse sin aviso.

**SEC EDGAR.** He obtenido el CIK de Apple a partir del ticker (`company_tickers.json`) y su beneficio neto (`companyconcept/.../NetIncomeLoss.json`). Cada dato incluye el periodo, el tipo de informe y la **fecha de publicación**. Por ejemplo, el 10-K del ejercicio que termina el 2026-09-26 (beneficio de 132.175 millones de USD) se publicó el **2026-11-03**, después del corte de mi snapshot (2026-10-22). Este dato no podría usarse para una selección hecha el 22 de octubre: para evitar usar información del futuro, cualquier variable de la SEC debe unirse a los precios por la fecha `filed` y no por la fecha de fin del periodo. El campo `fy` indica el ejercicio del informe que contiene el dato, no el del periodo, porque un 10-K repite cifras de años anteriores.

**Stooq.** La conexión falló con un error de certificado SSL ("certificate is not valid for 'stooq.com'"), así que no he podido verificar sus datos. No he desactivado la verificación SSL para forzar la descarga. Según su documentación pública, desde 2026 exige además una clave por CAPTCHA, cuando hasta entonces era de libre descarga. Es un ejemplo de por qué hay que comprobar las condiciones actuales y no fiarse de tutoriales antiguos.

### Conclusión

- **Precios:** mantengo Yahoo como fuente principal porque ya está integrada y cubre acciones de cualquier país, fondos y ETF. Usaría **Nasdaq.com como contraste automático**: si los cierres de ambas fuentes difieren más de un umbral, el dato se marca para revisión. Si Yahoo dejara de funcionar, podría sustituirlo para valores de EE. UU.
- **Datos fundamentales:** para ampliar el proyecto, especialmente en RA2 con modelos de ML, usaría **SEC EDGAR**. Es oficial, gratuita, no requiere clave, tiene un límite documentado y da la fecha de publicación de cada dato, imprescindible para entrenar sin sesgo de anticipación. Su límite es que solo cubre empresas que reportan a la SEC; para acciones europeas o fondos haría falta otra fuente.
- **Integración:** si incorporase cualquiera de estas fuentes, guardaría su respuesta en `lake/raw/<fuente>/<descarga>/` con su manifiesto, como se hace con Yahoo, y la transformación se haría en el ETL hacia clean y curated.








###### PASO 8
## Universo y selección (v1)

### Universo configurado

Mantengo el universo de la base: 10 acciones estadounidenses con datos suficientes en el snapshot (142 sesiones cada una, mínimo exigido 61). Configuración en `config.toml` con el nombre `Carla Sabata`.

| Ticker | Empresa | Mercado | Moneda |
|---|---|---|---|
| AAPL | Apple | NASDAQ | USD |
| MSFT | Microsoft | NASDAQ | USD |
| NVDA | NVIDIA | NASDAQ | USD |
| META | Meta Platforms | NASDAQ | USD |
| GOOGL | Alphabet (clase A) | NASDAQ | USD |
| AMZN | Amazon | NASDAQ | USD |
| TSLA | Tesla | NASDAQ | USD |
| NFLX | Netflix | NASDAQ | USD |
| JPM | JPMorgan Chase | NYSE | USD |
| V | Visa | NYSE | USD |

Los precios se conservan en la moneda del proveedor (USD), sin conversión.

### Regla de selección

**Mantengo la selección común** de `strategy.py`, sin cambios. El enunciado no exige modificarla, y he preferido centrar el trabajo en los datos, el ETL, la calidad y la reproducción.

```python
def score(row, horizon):
    signal = {"1W": "return_5", "1M": "return_20", "3M": "return_60"}[horizon]
    return float(row[signal]) - 0.25 * float(row["volatility_20"])
```

Para cada horizonte, el score es el **retorno reciente** de una ventana acorde con el plazo, **penalizado por la volatilidad**:

| Horizonte | Plazo | Señal usada | Score |
|---|---|---|---|
| 1W | 1 semana | `return_5` (5 sesiones) | `return_5 − 0,25 × volatility_20` |
| 1M | 1 mes | `return_20` (20 sesiones) | `return_20 − 0,25 × volatility_20` |
| 3M | 3 meses | `return_60` (60 sesiones) | `return_60 − 0,25 × volatility_20` |

Es una regla de *momentum*: favorece las acciones que más han subido recientemente, pero resta una parte de su volatilidad diaria para no premiar solo las más arriesgadas.

`publish.py` calcula el score de todas las acciones del universo y las ordena de mayor a menor score. Si hay empate, ordena alfabéticamente por ticker, de modo que el resultado es reproducible. Publica las tres primeras de cada horizonte y, antes de sustituir el artefacto, valida el contrato: 9 selecciones, puestos 1-3, sin tickers repetidos en un mismo horizonte.

**El score solo sirve para ordenar empresas; no es una probabilidad de acierto ni un retorno esperado.**

### Resultado v1

Corte de datos: **2026-10-22**. Candidatos completos en `reports/selection.json`:

| Puesto | 1W | 1M | 3M |
|---|---|---|---|
| 1 | V (0,03370) | V (0,12319) | MSFT (0,33066) |
| 2 | TSLA (0,02784) | MSFT (0,04290) | TSLA (0,24997) |
| 3 | AAPL (0,01556) | AAPL (0,03399) | V (0,12090) |
| 4 | JPM (0,00077) | AMZN (−0,00100) | NVDA (0,11233) |
| 5 | AMZN (−0,02220) | JPM (−0,00821) | META (0,10144) |
| 6 | NVDA (−0,02762) | TSLA (−0,01455) | AMZN (0,09969) |
| 7 | MSFT (−0,03763) | GOOGL (−0,05618) | AAPL (0,02703) |
| 8 | GOOGL (−0,07478) | NVDA (−0,05959) | JPM (−0,02594) |
| 9 | NFLX (−0,08191) | NFLX (−0,07046) | GOOGL (−0,04029) |
| 10 | META (−0,12582) | META (−0,17211) | NFLX (−0,09471) |

Las tres primeras filas son las 9 selecciones publicadas en `GET /api/predictions`.

### Trazabilidad de la versión v1

`reports/selection.json` guarda, junto a los candidatos, las huellas de lo que produjo el resultado:

| Elemento | Valor |
|---|---|
| `snapshot_date` | 2026-10-22 |
| `strategy_sha256` (`strategy.py`) | `f0adab01466351fcb624f1f726c5d0fac8e1e395fdd851da65d6c8beefd16098` |
| `features_sha256` (`lake/curated/features.csv`) | `80afb7ae3242a187530db32f036c343cb3a43c68fbac62cc7821afbe3202f666` |

Con el mismo raw, el mismo código y la misma configuración, el ETL y el publicador reproducen estos candidatos. El artefacto `artifacts/predictions.json` se genera siempre con `uv run python publish.py`; nunca se edita a mano.

He comprobado (`evidencias/seleccion.txt`) que:

- la API devuelve exactamente el contenido de `artifacts/predictions.json`;
- dos consultas seguidas devuelven la misma respuesta y el mismo `generated_at`, porque la API sirve el artefacto ya calculado y no recalcula nada al consultarla.

### Limitaciones

- El snapshot termina el 2026-10-22. Para un ciclo nuevo del campeonato hay que descargar datos actualizados (`download.py`), ejecutar el ETL y volver a publicar; consultar la API no actualiza los precios.
- La regla usa el cierre sin ajustar, así que un *split* o un dividendo grande puede alterar los retornos.