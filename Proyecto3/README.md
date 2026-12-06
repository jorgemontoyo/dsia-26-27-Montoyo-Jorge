# Proyecto III · Deuda de sueño

Aplicación web para explorar el dataset de hábitos nocturnos, estimar una categoría de deuda de sueño y analizar predicciones en una muestra histórica. Continúa el [Proyecto II](../Proyecto2/README.md) en el mismo repositorio y reutiliza su CSV, su clasificador Random Forest y el cliente de resúmenes. [Enunciado de la asignatura](https://github.com/dmartincc/dsia-26-27/blob/main/proyectos/proyecto_iii/README.md).

## Arranque local

Desde `Proyecto3`, con Python 3.14 y PowerShell:

```powershell
python -m venv --without-pip .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
$env:PYTHONPATH = (Resolve-Path ../Proyecto2).Path
.\.venv\Scripts\python.exe -m sleep_web.train
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 --call sleep_web:create_app
```

Si prefieres usar pip, crea el entorno con `python -m venv .venv` y sustituye la instalación con uv por `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

API y dashboard se sirven en el mismo puerto. Abre el [dashboard local](http://127.0.0.1:8000/) o consulta el [estado del servicio](http://127.0.0.1:8000/health). El arranque requiere el CSV y los dos artefactos generados por el entrenamiento. Reinicia el servidor después de volver a entrenar.

## Datos y modelo

El entrenamiento mantiene la separación estratificada 80/20 y la semilla 42 del Proyecto II. Se usan diez variables disponibles antes de dormir y se excluyen el identificador, la etiqueta y las mediciones de esa noche o el día siguiente. El comando de entrenamiento escribe `artifacts/modelo.joblib` y `artifacts/metricas.json` dentro del Proyecto III.

| Método | Accuracy | F1 macro |
|---|---:|---:|
| Clase mayoritaria | 0,525 | 0,172 |
| Random Forest | 0,719 | 0,653 |

El conjunto de prueba contiene 1.700 registros. El recall de `Severe Sleep Debt` es 0,450. El modelo tiene un propósito educativo y estas categorías proceden del dataset. [Sleep Debt & Screen Time: Late Night Phone Habits, Samar Talwar](https://www.kaggle.com/datasets/samartalwar/sleep-debt-and-screen-time-late-night-phone-habits).

Para repetir la inferencia por CSV, reutiliza la CLI del Proyecto II desde `Proyecto3`, con el mismo `PYTHONPATH`:

```powershell
.\.venv\Scripts\python.exe -m sleep_app.cli --input ../Proyecto2/Datos.csv --model artifacts/modelo.joblib --output-dir salida --provider mock
```

## Consumo de la API

| Método y ruta | Respuesta |
|---|---|
| `GET /` | Dashboard web |
| `GET /health` | Disponibilidad del backend y proveedor de resumen configurado |
| `GET /api/dataset` | Recuentos de etiquetas observadas y estadísticas del CSV |
| `GET /api/model` | Evaluación del modelo y de la referencia |
| `GET /api/example` | Diez características de un registro del dataset |
| `POST /api/predict` | Categoría estimada para un objeto JSON con las diez características |
| `POST /api/analyze` | Predicciones agregadas de una muestra reproducible y resumen de IA. Recibe `{"limit": 100}`, con un máximo de 500 |

```powershell
$base = 'http://127.0.0.1:8000'
$example = Invoke-RestMethod "$base/api/example"
Invoke-RestMethod "$base/api/predict" -Method Post -ContentType 'application/json' -Body ($example | ConvertTo-Json -Compress)
Invoke-RestMethod "$base/api/analyze" -Method Post -ContentType 'application/json' -Body '{"limit":50}'
```

El JavaScript del dashboard consulta estas rutas con `fetch`. **Cargar ejemplo** rellena el formulario desde la API y **Predecir categoría** envía los diez valores al servidor. **Analizar muestra** predice sobre registros del CSV y presenta los recuentos devueltos en la respuesta. Los recuentos del histórico y de la muestra se muestran en gráficos separados.

Las entradas semánticamente inválidas devuelven 422 con un campo `error`. El servidor escribe en consola el estado HTTP y la duración de cada operación de API sin registrar los datos del formulario. Cuando falla el proveedor de resumen, el análisis conserva las predicciones y devuelve un resumen local con `fallback: true`.

## Resumen con IA

Por defecto, `mock` genera un resumen determinista que permite repetir pruebas y demo sin conexión. Para activar Hugging Face Inference Providers, copia `.env.example` a `.env`, configura `SLEEP_AI_PROVIDER=hf` y añade `HF_TOKEN`. Puedes seleccionar un modelo disponible con `SLEEP_AI_MODEL`. Reinicia el servicio para aplicar la configuración. La llamada usa únicamente recuentos agregados. [Registro del uso de IA](AI_USAGE.md).

## Empaquetado y despliegue

El dashboard y la API están desplegados en el plan gratuito de Render con el resumen en modo `mock`. Tras un periodo de inactividad, la primera visita puede tardar alrededor de un minuto. [Dashboard público](https://dsia-proyecto3-jorge-montoyo.onrender.com/) · [Estado del servicio](https://dsia-proyecto3-jorge-montoyo.onrender.com/health).

### Ejecutar el contenedor en local

Ejecuta estos comandos desde la **raíz del repositorio del alumno**, donde están `Proyecto2` y `Proyecto3`:

```sh
docker build -f Proyecto3/Dockerfile -t dsia-proyecto3 .
docker run --rm --name dsia-proyecto3 -p 127.0.0.1:8000:8000 dsia-proyecto3
```

La imagen entrena el modelo al construirse y ejecuta Waitress como usuario sin privilegios. Comprueba [`/health`](http://127.0.0.1:8000/health), abre el [dashboard](http://127.0.0.1:8000/) y ejecuta la prueba de navegador para verificar el paquete. Para usar Hugging Face en el contenedor, añade `--env-file Proyecto3/.env` a `docker run`. El paquete está preparado para ejecución local y su URL es `http://127.0.0.1:8000/`.

## Pruebas y evidencia

Tras entrenar, vuelve a situarte en `Proyecto3` y ejecuta las pruebas de la API con el `PYTHONPATH` indicado arriba. Para la prueba de navegador, deja Waitress sirviendo en el puerto 8000 en otra terminal:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
uv pip install --python .venv/Scripts/python.exe -r requirements-e2e.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m pytest -q e2e
```

Puedes usar Edge instalado con `$env:PLAYWRIGHT_CHANNEL = 'msedge'` o cambiar la URL de prueba mediante `SLEEP_BASE_URL`. La prueba de navegador comprueba que las acciones del usuario hacen solicitudes HTTP y que el valor visible coincide con el JSON devuelto. Consulta la [verificación local y la configuración de CI](EVIDENCIA.md).

## Organización y exposición

- `sleep_web/service.py` carga los recursos y adapta la inferencia y los resúmenes del Proyecto II.
- `sleep_web/__init__.py` sirve el dashboard, expone la API y gestiona errores y logs.
- `sleep_web/templates/` y `sleep_web/static/` contienen la interfaz.
- `tests/` verifica la API con el modelo entrenado y `e2e/` verifica el recorrido en navegador.
- [Guion de exposición de seis minutos](DEMO.md).
