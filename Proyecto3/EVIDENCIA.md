# Evidencia de verificación

## Resultados locales del 6 de diciembre de 2026

Entorno Windows con Python 3.14.7, scikit-learn 1.9.1, Flask 3.1.3, Waitress 3.0.2 y Microsoft Edge sin ventana. El proveedor de resúmenes fue `mock`.

| Comprobación | Resultado |
|---|---|
| Entrenamiento con el CSV original | 6.800 registros de entrenamiento, 1.700 de prueba, F1 macro 0,653 |
| Suite del Proyecto II | 18 pruebas correctas |
| Suite de API del Proyecto III | 18 pruebas correctas |
| Dashboard en navegador contra Waitress | 1 prueba correcta |
| Inferencia por CLI en modo `mock` | 8.500 filas procesadas y tres archivos de resultados |

El navegador abrió el dashboard en un ancho de 390 píxeles. La prueba comprobó la carga de las estadísticas y la evaluación, rellenó el formulario mediante la API y contrastó lo que se mostró en pantalla con la respuesta HTTP de cada acción. El servidor registró:

```text
GET /api/dataset status=200
GET /api/model status=200
GET /api/example status=200
POST /api/predict status=200
POST /api/analyze status=200
```

La predicción del ejemplo fue `Severe Sleep Debt`. La muestra de 50 registros produjo 29 `Moderate Debt`, 13 `Mild Deficit`, 6 `Optimal Recovery` y 2 `Severe Sleep Debt`. La prueba de navegador valida el tamaño de la muestra y que los resultados visibles coincidan con el backend. [Código de la prueba de navegador](e2e/test_dashboard.py).

En el equipo de verificación, los informes JUnit, la captura y el log quedaron en `Proyecto3/artifacts/`. Puedes reproducirlos con `--junitxml` en pytest y `SLEEP_SCREENSHOT` en la prueba de navegador.

## Integración continua en GitHub

El [workflow del repositorio](../.github/workflows/proyecto3.yml) se activa con un push, una pull request o un lanzamiento manual. Comprueba el Proyecto II, entrena el modelo, verifica la API, construye la imagen Docker y ejecuta la prueba de Chromium contra el contenedor. Publica el artefacto `evidencia-proyecto3` con los informes JUnit, la captura y los logs de Waitress.

La ejecución descrita arriba es local. La ejecución alojada de Actions queda pendiente de publicar los cambios. Docker estaba instalado, con el motor detenido durante la verificación, por lo que la prueba de navegador local se hizo con Waitress directamente. El fallo del proveedor de IA se probó de forma simulada. [Acciones del repositorio](https://github.com/jorgemontoyo/dsia-26-27-Montoyo-Jorge/actions).
