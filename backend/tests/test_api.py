from fastapi.testclient import TestClient

from app.main import app
from app.repository import reset_repository


client = TestClient(app)


def setup_function():
    reset_repository()


def test_health_and_simulation(monkeypatch):
    async def fail_weather(*args, **kwargs):
        import httpx
        raise httpx.ConnectError("offline")

    monkeypatch.setattr("app.weather_provider.fetch_weather_forecast", fail_weather)
    assert client.get("/health").json() == {"status": "ok"}
    response = client.post("/api/simulate", json={"scenario": "drought"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "optimal"
    assert payload["weather"]["using_fallback"] is True
    assert sum(item["allocation_liters"] for item in payload["destinations"]) <= payload["forecast"]["allocatable_water_liters"] + 0.01


def test_normal_and_drought_paths_are_materially_different(monkeypatch):
    async def fail_weather(*args, **kwargs):
        import httpx
        raise httpx.ConnectError("offline")

    monkeypatch.setattr("app.weather_provider.fetch_weather_forecast", fail_weather)
    normal = client.post("/api/simulate", json={"scenario": "normal"}).json()
    drought = client.post("/api/simulate", json={"scenario": "drought"}).json()
    assert normal["forecast"]["available_water_liters"] > drought["forecast"]["available_water_liters"]
    assert normal["forecast"]["total_demand_liters"] < drought["forecast"]["total_demand_liters"]
    assert max(item["wpi"] for item in drought["destinations"]) > max(item["wpi"] for item in normal["destinations"])


def test_contribution_api_rejects_duplicate_reward():
    pending = client.post(
        "/api/contributions",
        json={
            "source_id": "house-001",
            "requested_liters": 1000,
            "water_quality": "non_potable",
            "scenario": "drought",
        },
    )
    assert pending.status_code == 201
    contribution_id = pending.json()["contribution_id"]
    body = {"sensor_reading_liters": 1000, "verified_water_quality": "non_potable"}
    assert client.post(f"/api/contributions/{contribution_id}/verify", json=body).status_code == 200
    assert client.post(f"/api/contributions/{contribution_id}/verify", json=body).status_code == 409


def test_verified_contribution_increases_next_supply(monkeypatch):
    async def fail_weather(*args, **kwargs):
        import httpx
        raise httpx.ConnectError("offline")

    monkeypatch.setattr("app.weather_provider.fetch_weather_forecast", fail_weather)
    before = client.post("/api/simulate", json={"scenario": "drought"}).json()
    pending = client.post(
        "/api/contributions",
        json={
            "source_id": "house-001",
            "requested_liters": 1000,
            "water_quality": "non_potable",
            "scenario": "drought",
        },
    ).json()
    rewarded = client.post(
        f"/api/contributions/{pending['contribution_id']}/verify",
        json={"sensor_reading_liters": 1000, "verified_water_quality": "non_potable"},
    ).json()
    after = client.post("/api/simulate", json={"scenario": "drought"}).json()
    assert rewarded["points_issued"] == 500
    assert after["forecast"]["available_water_liters"] == before["forecast"]["available_water_liters"] + 1000


def test_agent_orchestrates_drought_tool(monkeypatch):
    async def fail_weather(*args, **kwargs):
        import httpx
        raise httpx.ConnectError("offline")

    monkeypatch.setattr("app.weather_provider.fetch_weather_forecast", fail_weather)
    response = client.post(
        "/api/agent/query",
        json={"message": "Why does the hospital receive more water during drought?"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["intent"] == "explain_allocation"
    assert "run_simulation:drought" in payload["tool_calls"]
    assert payload["result"]["scenario"] == "drought"
