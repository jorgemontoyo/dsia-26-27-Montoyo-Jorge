"""Adaptación del pipeline del Proyecto II para la API web."""

import json
from logging import Logger
from pathlib import Path

import pandas as pd
from werkzeug.exceptions import UnprocessableEntity

from sleep_app.ai_client import AIClientError, summarize_predictions
from sleep_app.config import CATEGORICAL_FEATURES, FEATURES, NUMERIC_FEATURES, TARGET
from sleep_app.loader import load_data, load_model
from sleep_app.pipeline import run_pipeline
from sleep_app.validator import InputValidationError

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_DIR.parent / "Proyecto2" / "Datos.csv"
ARTIFACTS_DIR = PROJECT_DIR / "artifacts"
FIELDS = {
    "age": ("Edad", "años"),
    "gender": ("Género", ""),
    "occupation_type": ("Ocupación", ""),
    "chronotype": ("Cronotipo", ""),
    "bedtime_phone_minutes": ("Uso del móvil antes de dormir", "min"),
    "primary_bedtime_app": ("App principal antes de dormir", ""),
    "screen_brightness_pct": ("Brillo de pantalla", "%"),
    "blue_light_filter_active": ("Filtro de luz azul", ""),
    "caffeine_post_5pm_mg": ("Cafeína después de las 17:00", "mg"),
    "physical_activity_min": ("Actividad física", "min"),
}
PREDICTION = "predicted_sleep_debt_category"


class SleepService:
    def __init__(self, provider: str, ai_model: str | None):
        self.provider = provider
        self.ai_model = ai_model
        self.model = load_model(ARTIFACTS_DIR / "modelo.joblib")
        self.metrics = json.loads((ARTIFACTS_DIR / "metricas.json").read_text(encoding="utf-8"))
        data = load_data(DATA_PATH)
        self.features = data[FEATURES].copy()
        self.example = self.features.iloc[0].to_dict()
        self.dataset_summary = {
            "rows": len(data),
            "columns": len(data.columns),
            "features": len(FEATURES),
            "distribution": data[TARGET].value_counts().to_dict(),
            "median_phone_minutes": float(data["bedtime_phone_minutes"].median()),
        }
        options = {
            name: [(value, value) for value in sorted(data[name].dropna().unique())]
            for name in CATEGORICAL_FEATURES
        }
        options["blue_light_filter_active"] = [(0, "Desactivado"), (1, "Activado")]
        self.form_fields = [
            {
                "name": name, "label": label, "unit": unit,
                "options": options.get(name),
                "maximum": 100 if name == "screen_brightness_pct" else None,
            }
            for name, (label, unit) in FIELDS.items()
        ]

    def predict(self, record: object) -> dict:
        if not isinstance(record, dict):
            raise UnprocessableEntity("Envía un objeto JSON con las variables del formulario.")
        missing = [field for field in FEATURES if field not in record]
        if missing:
            raise UnprocessableEntity("Faltan variables: " + ", ".join(missing))
        for field in CATEGORICAL_FEATURES:
            if not isinstance(record[field], str) or not record[field].strip():
                raise UnprocessableEntity(f"{field} debe contener texto.")
        for field in NUMERIC_FEATURES:
            value = record[field]
            # El estimador convierte sus entradas a float32.
            if type(value) not in (int, float) or not -3.4e38 <= value <= 3.4e38:
                raise UnprocessableEntity(f"{field} debe ser un número finito dentro del rango del modelo.")
        try:
            result, _ = run_pipeline(pd.DataFrame([record], columns=FEATURES), self.model)
        except InputValidationError as exc:
            raise UnprocessableEntity(str(exc)) from exc
        return {"category": str(result[PREDICTION].iat[0])}

    def analyze(self, limit: int, logger: Logger) -> dict:
        sample = self.features.sample(n=min(limit, len(self.features)), random_state=42)
        _, summary = run_pipeline(sample, self.model)
        try:
            ai = summarize_predictions(summary, provider=self.provider, model=self.ai_model)
        except AIClientError:
            logger.warning("Proveedor de IA no disponible. Se usa el resumen local.")
            ai = summarize_predictions(summary, provider="mock")
            return {**summary, "ai_summary": ai.to_dict(), "fallback": True}
        return {**summary, "ai_summary": ai.to_dict(), "fallback": False}
