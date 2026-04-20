from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_stats_use_metric_contract(monkeypatch):
    monkeypatch.setenv("GARMIN_USE_MOCK", "true")
    response = client.get("/users/maya/garmin/stats")

    assert response.status_code == 200
    payload = response.json()
    assert payload["userId"] == "maya"
    assert "heartRateBpm" in payload
    assert "heartRateZone" in payload
    assert "steps" in payload


def test_training_history_returns_km_and_kmh(monkeypatch):
    monkeypatch.setenv("GARMIN_USE_MOCK", "true")
    response = client.get("/users/maya/garmin/training-history")

    assert response.status_code == 200
    payload = response.json()
    assert "totalDistanceKm" in payload
    assert "averageVelocityKmh" in payload["activities"][0]


def test_recommendation_includes_target_velocity(monkeypatch):
    monkeypatch.setenv("GARMIN_USE_MOCK", "true")
    response = client.get("/users/maya/recommendation")

    assert response.status_code == 200
    payload = response.json()
    assert payload["metricUnits"] is True
    assert payload["targetVelocityKmh"] is not None


def test_unknown_user_is_isolated():
    response = client.get("/users/unknown/garmin/stats")

    assert response.status_code == 404
