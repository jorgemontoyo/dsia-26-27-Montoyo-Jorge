"""Genera los artefactos web con el entrenamiento original del Proyecto II."""

from sleep_app.train import train_model

from .service import ARTIFACTS_DIR, DATA_PATH


if __name__ == "__main__":
    report = train_model(DATA_PATH, ARTIFACTS_DIR)
    print(f"Modelo guardado en {ARTIFACTS_DIR}")
    print(f"Filas de prueba: {report['test_rows']}")
    print(f"F1 macro: {report['random_forest']['f1_macro']:.3f}")
