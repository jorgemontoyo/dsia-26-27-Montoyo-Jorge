# Exposición · 6 minutos

Antes de empezar, deja Waitress arrancado en modo `mock` y abre el dashboard. Ten preparada una pestaña con `/health` y otra con las pruebas o el informe de CI.

| Tiempo | Qué mostrar y contar |
|---|---|
| 0:00–0:45 | Presenta el objetivo. La aplicación estima la categoría de un dataset de hábitos nocturnos a partir de información disponible antes de dormir. |
| 0:45–1:30 | Enseña los datos del dashboard. El CSV aporta 8.500 registros. Señala la categoría mayoritaria y explica la exclusión de variables observadas después de dormir. |
| 1:30–2:30 | Pulsa **Cargar ejemplo** y **Predecir categoría**. Explica cómo el navegador llama a Flask y cómo el backend valida y envía la fila al pipeline sklearn. Si puedes, muestra el JSON de `POST /api/predict` en la pestaña Red del navegador. |
| 2:30–3:30 | Selecciona 50 registros y pulsa **Analizar muestra**. Distingue las etiquetas de todo el histórico de las categorías estimadas por el modelo para la muestra. Lee el resumen y explica el modo `mock` y la opción Hugging Face. |
| 3:30–4:35 | Compara el F1 macro de la referencia (0,172) y del Random Forest (0,653). Señala que el recall de la categoría grave ronda el 45 % en el conjunto de prueba. |
| 4:35–6:00 | Abre `/health`, muestra las pruebas y el comando de Docker. Explica que la API y el dashboard corren en el mismo servicio y cómo reproducir la demo. |

## Preguntas previsibles

- **¿Por qué F1 macro?** Da a todas las categorías el mismo peso al promediar sus F1. La distribución está desequilibrada y la clase grave tiene pocos ejemplos.
- **¿Cómo se evita la fuga de información?** Se excluyen variables medidas durante o después de dormir. El codificador se ajusta dentro del pipeline usando el conjunto de entrenamiento.
- **¿Qué aporta el resumen?** Traduce a texto los recuentos que ya predijo el Random Forest. Una caída de Hugging Face activa el resumen local y preserva los resultados.
- **¿La muestra sirve para medir el rendimiento?** La muestra ilustra cómo funciona el servicio y presenta recuentos de categorías. El rendimiento se calcula en la partición de prueba etiquetada y se muestra en **Evaluación del modelo**.
