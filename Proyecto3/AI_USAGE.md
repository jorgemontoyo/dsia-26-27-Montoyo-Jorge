# Uso de IA

## Asistencia en el desarrollo

Se utilizó **OpenAI Codex** para interpretar el enunciado, implementar la API Flask y el dashboard, preparar el empaquetado y GitHub Actions, diseñar las pruebas y redactar la documentación. La solicitud consistía en completar el Proyecto III en su propia carpeta, continuando con el trabajo entregado en el Proyecto II.

La implementación reutiliza las decisiones de entrenamiento e inferencia documentadas en el Proyecto II. La asistencia se verificó con las pruebas de ambos proyectos y la demo automatizada que se describe en [EVIDENCIA.md](EVIDENCIA.md). La revisión personal y la defensa oral corresponden al estudiante. [OpenAI Codex](https://openai.com/codex/) · [Política de IA de la asignatura](https://github.com/dmartincc/dsia-26-27/blob/main/4_entornos_ia_generativa/01_ia_asistida.md).

## IA en la aplicación

El backend reutiliza `sleep_app.ai_client` y selecciona `mock` por defecto. El mock produce texto determinista a partir de los recuentos, con lo que la demo y la CI pueden ejecutarse sin credenciales. El proveedor opcional usa la tarea `chat_completion` de Hugging Face Inference Providers, con `mistralai/Mistral-7B-Instruct-v0.3` como modelo predeterminado configurable. La petición contiene el tamaño de la muestra y el recuento por categoría. [Registro de IA del Proyecto II](../Proyecto2/AI_USAGE.md).
