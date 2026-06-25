"""API integration tests for Alert endpoints."""

import pytest


# ─── POST /api/alerts — create ───────────────────────────────


@pytest.mark.asyncio
async def test_create_alert_success(client, sample_alert_create_payload):
    """POST /api/alerts should create a new alert rule."""
    response = await client.post("/api/alerts", json=sample_alert_create_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["symbol"] == "NVDA"
    assert data["type"] == "price_up"
    assert data["threshold"] == 150.0
    assert data["direction"] == "above"
    assert data["triggered"] is False
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_create_alert_invalid_type(client):
    """POST /api/alerts should reject invalid alert type."""
    payload = {"symbol": "NVDA", "type": "invalid_type"}
    response = await client.post("/api/alerts", json=payload)
    assert response.status_code == 422  # Pydantic validation error


@pytest.mark.asyncio
async def test_create_alert_price_down(client):
    """POST /api/alerts should accept price_down type."""
    payload = {
        "symbol": "MU",
        "type": "price_down",
        "threshold": 80.0,
        "direction": "below",
    }
    response = await client.post("/api/alerts", json=payload)
    assert response.status_code == 201
    assert response.json()["type"] == "price_down"


@pytest.mark.asyncio
async def test_create_alert_volume_spike(client):
    """POST /api/alerts should accept volume_spike type."""
    payload = {
        "symbol": "NVDA",
        "type": "volume_spike",
        "threshold": 50000000,
    }
    response = await client.post("/api/alerts", json=payload)
    assert response.status_code == 201
    assert response.json()["type"] == "volume_spike"


@pytest.mark.asyncio
async def test_create_alert_auto_uppercase(client, sample_alert_create_payload):
    """POST /api/alerts should uppercase the symbol."""
    payload = {**sample_alert_create_payload, "symbol": "nvda"}
    response = await client.post("/api/alerts", json=payload)
    assert response.status_code == 201
    assert response.json()["symbol"] == "NVDA"


# ─── GET /api/alerts — list ──────────────────────────────────


@pytest.mark.asyncio
async def test_list_alerts_empty(client):
    """GET /api/alerts should return empty list."""
    response = await client.get("/api/alerts")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_alerts_with_data(client, sample_alert_create_payload):
    """GET /api/alerts should return all alerts."""
    await client.post("/api/alerts", json=sample_alert_create_payload)

    response = await client.get("/api/alerts")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["symbol"] == "NVDA"


@pytest.mark.asyncio
async def test_list_alerts_filter_by_symbol(client, sample_alert_create_payload):
    """GET /api/alerts?symbol= should filter by symbol."""
    await client.post("/api/alerts", json=sample_alert_create_payload)
    await client.post("/api/alerts", json={
        "symbol": "MU", "type": "price_down", "threshold": 80.0, "direction": "below"
    })

    response = await client.get("/api/alerts?symbol=NVDA")
    data = response.json()
    assert len(data) == 1
    assert data[0]["symbol"] == "NVDA"


@pytest.mark.asyncio
async def test_list_alerts_filter_by_triggered(client, sample_alert_create_payload):
    """GET /api/alerts?triggered= should filter by triggered status."""
    await client.post("/api/alerts", json=sample_alert_create_payload)

    response = await client.get("/api/alerts?triggered=false")
    data = response.json()
    assert len(data) >= 1
    for a in data:
        assert a["triggered"] is False


# ─── DELETE /api/alerts/{id} ─────────────────────────────────


@pytest.mark.asyncio
async def test_delete_alert_success(client, sample_alert_create_payload):
    """DELETE /api/alerts/{id} should delete an alert."""
    create_resp = await client.post("/api/alerts", json=sample_alert_create_payload)
    alert_id = create_resp.json()["id"]

    response = await client.delete(f"/api/alerts/{alert_id}")
    assert response.status_code == 204

    # Verify deleted
    list_resp = await client.get("/api/alerts")
    assert list_resp.json() == []


@pytest.mark.asyncio
async def test_delete_alert_not_found(client):
    """DELETE /api/alerts/{id} should return 404 for nonexistent."""
    response = await client.delete("/api/alerts/9999")
    assert response.status_code == 404
