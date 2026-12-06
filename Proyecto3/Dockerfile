FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/Proyecto2 SLEEP_AI_PROVIDER=mock
WORKDIR /app/Proyecto3

COPY Proyecto2/requirements.txt /app/Proyecto2/
COPY Proyecto3/requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY Proyecto2/Datos.csv /app/Proyecto2/
COPY Proyecto2/sleep_app /app/Proyecto2/sleep_app
COPY Proyecto3/sleep_web ./sleep_web
RUN python -m sleep_web.train

USER 10001
EXPOSE 8000
HEALTHCHECK --start-period=20s --interval=30s --timeout=5s \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/health', timeout=3).close()"]
CMD ["waitress-serve", "--listen=0.0.0.0:8000", "--call", "sleep_web:create_app"]
