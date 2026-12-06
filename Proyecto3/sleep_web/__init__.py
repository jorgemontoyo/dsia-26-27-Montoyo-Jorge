"""Aplicación web y API del clasificador de deuda de sueño."""

import os
from time import perf_counter

from dotenv import load_dotenv
from flask import Flask, g, jsonify, render_template, request
from werkzeug.exceptions import HTTPException, UnprocessableEntity

from .service import PROJECT_DIR, SleepService


def create_app() -> Flask:
    load_dotenv(PROJECT_DIR / ".env")
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    app.logger.setLevel("INFO")

    provider = os.getenv("SLEEP_AI_PROVIDER", "mock").strip().lower()
    if provider not in {"mock", "hf"}:
        raise ValueError("SLEEP_AI_PROVIDER debe ser mock o hf")
    service = SleepService(
        provider=provider,
        ai_model=os.getenv("SLEEP_AI_MODEL") or None,
    )
    app.logger.info("Modelo y dataset cargados. Proveedor de resumen: %s", provider)

    @app.before_request
    def start_timer():
        g.started = perf_counter()

    @app.after_request
    def log_api_call(response):
        if request.path.startswith("/api/") and request.url_rule is not None:
            elapsed_ms = (perf_counter() - g.started) * 1000
            app.logger.info(
                "%s %s status=%s duration_ms=%.1f",
                request.method, request.url_rule.rule, response.status_code, elapsed_ms,
            )
        return response

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        if request.path.startswith("/api/"):
            response = error.get_response()
            message = error.description if error.code < 500 else "Error interno del servicio."
            response.data = app.json.dumps({"error": message})
            response.content_type = "application/json"
            return response
        return error

    @app.get("/")
    def dashboard():
        return render_template("dashboard.html", fields=service.form_fields)

    @app.get("/health")
    def health():
        return jsonify(status="ok", model="Random Forest", ai_provider=provider)

    @app.get("/api/dataset")
    def dataset():
        return jsonify(service.dataset_summary)

    @app.get("/api/model")
    def model():
        return jsonify(service.metrics)

    @app.get("/api/example")
    def example():
        return jsonify(service.example)

    @app.post("/api/predict")
    def predict():
        return jsonify(service.predict(request.get_json()))

    @app.post("/api/analyze")
    def analyze():
        body = request.get_json()
        limit = body.get("limit") if isinstance(body, dict) else None
        if type(limit) is not int or not 1 <= limit <= 500:
            raise UnprocessableEntity("limit debe ser un entero entre 1 y 500.")
        return jsonify(service.analyze(limit, app.logger))

    return app
