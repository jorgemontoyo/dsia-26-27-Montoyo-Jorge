import joblib
import pandas as pd
import pytest

from sleep_web import create_app
from sleep_web import service


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("SLEEP_AI_PROVIDER", "mock")
        yield create_app().test_client()


def test_dashboard_and_health(client):
    page = client.get("/")
    assert page.status_code == 200
    assert b'id="prediction-form"' in page.data
    assert b'id="batch-form"' in page.data
    assert client.get("/static/dashboard.js").status_code == 200
    assert client.get("/health").json == {
        "status": "ok", "model": "Random Forest", "ai_provider": "mock"
    }


def test_dataset_and_model_metadata(client):
    data = client.get("/api/dataset").json
    metrics = client.get("/api/model").json
    assert data["rows"] == sum(data["distribution"].values()) == 8500
    assert data["features"] == 10
    assert metrics["test_rows"] == 1700
    assert metrics["random_forest"]["f1_macro"] > metrics["baseline_majority"]["f1_macro"]


def test_prediction_matches_the_original_pipeline(client):
    example = client.get("/api/example").json
    assert set(example) == set(service.FEATURES)
    model = joblib.load(service.ARTIFACTS_DIR / "modelo.joblib")
    expected = model.predict(pd.DataFrame([example], columns=service.FEATURES))[0]
    response = client.post("/api/predict", json=example)
    assert response.status_code == 200
    assert response.json == {"category": expected}


@pytest.mark.parametrize(("field", "value"), [
    ("screen_brightness_pct", 101),
    ("physical_activity_min", -5),
    ("age", "29"),
    ("age", 1e100),
    ("gender", []),
    ("chronotype", "  "),
    ("blue_light_filter_active", 2),
])
def test_invalid_features_are_reported(client, field, value):
    example = client.get("/api/example").json
    response = client.post("/api/predict", json={**example, field: value})
    assert response.status_code == 422
    assert field in response.json["error"]


def test_invalid_requests_use_json_errors(client):
    assert client.post("/api/predict", json={}).status_code == 422
    assert client.post("/api/predict", json=[]).status_code == 422
    assert client.post("/api/predict", data="test").status_code == 415
    assert client.post("/api/predict", data="{", content_type="application/json").status_code == 400
    oversized = client.post("/api/predict", json={"gender": "a" * 17000})
    assert oversized.status_code == 413
    assert "error" in oversized.json


@pytest.mark.parametrize("limit", [0, 501, 2.5, True, "100"])
def test_invalid_sample_size(client, limit):
    response = client.post("/api/analyze", json={"limit": limit})
    assert response.status_code == 422
    assert "limit" in response.json["error"]


def test_batch_uses_real_model_and_mock_summary(client):
    response = client.post("/api/analyze", json={"limit": 50})
    result = response.json
    assert response.status_code == 200
    assert result["rows_in"] == result["rows_predicted"] == 50
    assert sum(result["predictions_by_category"].values()) == 50
    assert result["ai_summary"]["provider"] == "mock"
    assert result["fallback"] is False
    assert client.post("/api/analyze", json={"limit": 50}).json == result


def test_provider_failure_preserves_batch_predictions(monkeypatch):
    summarize = service.summarize_predictions

    def failed_provider(summary, provider, model=None):
        if provider == "hf":
            raise service.AIClientError("simulated provider failure")
        return summarize(summary, provider, model)

    monkeypatch.setenv("SLEEP_AI_PROVIDER", "hf")
    monkeypatch.setattr(service, "summarize_predictions", failed_provider)
    response = create_app().test_client().post("/api/analyze", json={"limit": 10})
    assert response.status_code == 200
    assert response.json["fallback"] is True
    assert response.json["rows_predicted"] == 10
    assert response.json["ai_summary"]["provider"] == "mock"
