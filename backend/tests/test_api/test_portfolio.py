"""API integration tests for Portfolio endpoints."""

from unittest.mock import patch

import pytest


# ─── POST /api/portfolio — create ─────────────────────────────


@pytest.mark.asyncio
async def test_create_portfolio_success(client, sample_portfolio_create_payload):
    """POST /api/portfolio should create a new position."""
    with patch("app.api.portfolio.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{
            "symbol": "NVDA", "price": 130.50, "change_pct": 1.95
        }]
        response = await client.post("/api/portfolio", json=sample_portfolio_create_payload)

    assert response.status_code == 201
    data = response.json()
    assert data["symbol"] == "NVDA"
    assert data["name"] == "NVIDIA Corp"
    assert data["quantity"] == 100.0
    assert data["avg_cost"] == 120.50
    assert data["current_price"] == 130.50
    assert data["total_cost"] == 12050.00
    assert data["market_value"] == 13050.00
    assert data["pnl"] == 1000.00
    assert data["pnl_pct"] == pytest.approx(8.30, abs=0.1)
    assert "id" in data


@pytest.mark.asyncio
async def test_create_portfolio_duplicate(client, sample_portfolio_create_payload):
    """POST /api/portfolio should return 409 for duplicate symbol."""
    with patch("app.api.portfolio.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{
            "symbol": "NVDA", "price": 130.50, "change_pct": 1.95
        }]
        # First create
        await client.post("/api/portfolio", json=sample_portfolio_create_payload)
        # Duplicate
        response = await client.post("/api/portfolio", json=sample_portfolio_create_payload)

    assert response.status_code == 409
    assert "NVDA" in response.json()["detail"]


@pytest.mark.asyncio
async def test_create_portfolio_auto_uppercase(client, sample_portfolio_create_payload):
    """POST /api/portfolio should uppercase the symbol."""
    payload = {**sample_portfolio_create_payload, "symbol": "nvda"}
    with patch("app.api.portfolio.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{
            "symbol": "NVDA", "price": 130.50, "change_pct": 1.95
        }]
        response = await client.post("/api/portfolio", json=payload)

    assert response.status_code == 201
    assert response.json()["symbol"] == "NVDA"


# ─── GET /api/portfolio — list ────────────────────────────────


@pytest.mark.asyncio
async def test_list_portfolio_empty(client):
    """GET /api/portfolio should return empty list."""
    response = await client.get("/api/portfolio")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_portfolio_with_positions(client, sample_portfolio_create_payload):
    """GET /api/portfolio should return all positions."""
    with patch("app.api.portfolio.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{
            "symbol": "NVDA", "price": 130.50, "change_pct": 1.95
        }]
        await client.post("/api/portfolio", json=sample_portfolio_create_payload)

        response = await client.get("/api/portfolio")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["symbol"] == "NVDA"


# ─── PUT /api/portfolio/{id} — update ─────────────────────────


@pytest.mark.asyncio
async def test_update_portfolio_success(client, sample_portfolio_create_payload,
                                       sample_portfolio_update_payload):
    """PUT /api/portfolio/{id} should update a position."""
    with patch("app.api.portfolio.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{
            "symbol": "NVDA", "price": 130.50, "change_pct": 1.95
        }]
        create_resp = await client.post("/api/portfolio", json=sample_portfolio_create_payload)
        pos_id = create_resp.json()["id"]

        update_resp = await client.put(
            f"/api/portfolio/{pos_id}", json=sample_portfolio_update_payload
        )

    assert update_resp.status_code == 200
    data = update_resp.json()
    assert data["quantity"] == 200.0
    assert data["avg_cost"] == 125.00


@pytest.mark.asyncio
async def test_update_portfolio_not_found(client, sample_portfolio_update_payload):
    """PUT /api/portfolio/{id} should return 404 for nonexistent position."""
    response = await client.put("/api/portfolio/9999", json=sample_portfolio_update_payload)
    assert response.status_code == 404


# ─── DELETE /api/portfolio/{id} ───────────────────────────────


@pytest.mark.asyncio
async def test_delete_portfolio_success(client, sample_portfolio_create_payload):
    """DELETE /api/portfolio/{id} should delete a position."""
    with patch("app.api.portfolio.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{
            "symbol": "NVDA", "price": 130.50, "change_pct": 1.95
        }]
        create_resp = await client.post("/api/portfolio", json=sample_portfolio_create_payload)
        pos_id = create_resp.json()["id"]

        delete_resp = await client.delete(f"/api/portfolio/{pos_id}")

    assert delete_resp.status_code == 204

    # Verify deleted
    list_resp = await client.get("/api/portfolio")
    assert list_resp.status_code == 200
    assert list_resp.json() == []


@pytest.mark.asyncio
async def test_delete_portfolio_not_found(client):
    """DELETE /api/portfolio/{id} should return 404 for nonexistent position."""
    response = await client.delete("/api/portfolio/9999")
    assert response.status_code == 404


# ─── GET /api/portfolio/summary ───────────────────────────────


@pytest.mark.asyncio
async def test_portfolio_summary_empty(client):
    """GET /api/portfolio/summary should return zeroes for empty portfolio."""
    response = await client.get("/api/portfolio/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_cost"] == 0.0
    assert data["total_market_value"] == 0.0
    assert data["total_pnl"] == 0.0
    assert data["position_count"] == 0


@pytest.mark.asyncio
async def test_portfolio_summary_with_positions(client, sample_portfolio_create_payload):
    """GET /api/portfolio/summary should aggregate positions."""
    with patch("app.api.portfolio.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{
            "symbol": "NVDA", "price": 130.50, "change_pct": 1.95
        }]
        await client.post("/api/portfolio", json=sample_portfolio_create_payload)

        response = await client.get("/api/portfolio/summary")

    assert response.status_code == 200
    data = response.json()
    assert data["total_cost"] == 12050.00
    assert data["total_market_value"] == 13050.00
    assert data["total_pnl"] == 1000.00
    assert data["position_count"] == 1
    assert len(data["positions"]) == 1
