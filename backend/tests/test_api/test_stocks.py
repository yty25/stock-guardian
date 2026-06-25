"""API integration tests for Stocks endpoints."""

from unittest.mock import patch

import pytest


# ─── GET /api/stocks/{symbol} — single quote ──────────────────


@pytest.mark.asyncio
async def test_get_stock_quote_success(client, mock_yfinance_ticker):
    """GET /api/stocks/{symbol} should return a quote."""
    response = await client.get("/api/stocks/NVDA")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "NVDA"
    assert data["price"] == 130.50
    assert data["volume"] == 45000000


@pytest.mark.asyncio
async def test_get_stock_quote_not_found(client, mock_yfinance_ticker_empty):
    """GET /api/stocks/{symbol} should return 503 when no quote."""
    response = await client.get("/api/stocks/INVALID")
    assert response.status_code == 503


# ─── GET /api/stocks/{symbol}/history ─────────────────────────


@pytest.mark.asyncio
async def test_get_stock_history_success(client, mock_yfinance_ticker):
    """GET /api/stocks/{symbol}/history should return K-line data."""
    response = await client.get("/api/stocks/NVDA/history")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "NVDA"
    assert "interval" in data
    assert len(data["data"]) > 0
    assert "open" in data["data"][0]
    assert "close" in data["data"][0]
    assert data["indicators"] is not None


@pytest.mark.asyncio
async def test_get_stock_history_custom_params(client, mock_yfinance_ticker):
    """GET /api/stocks/{symbol}/history should accept period and interval params."""
    response = await client.get("/api/stocks/NVDA/history?period=6mo&interval=1wk")
    assert response.status_code == 200
    data = response.json()
    assert data["interval"] == "1wk"


# ─── GET /api/stocks/{symbol}/indicators ──────────────────────


@pytest.mark.asyncio
async def test_get_stock_indicators_success(client, mock_yfinance_ticker):
    """GET /api/stocks/{symbol}/indicators should return technical indicators."""
    response = await client.get("/api/stocks/NVDA/indicators")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "NVDA"
    assert "ma5" in data
    assert "rsi_14" in data


# ─── GET /api/stocks/batch — batch quotes ─────────────────────


@pytest.mark.asyncio
async def test_get_batch_stock_quotes_success(client, mock_yfinance_ticker):
    """GET /api/stocks/batch should return multiple quotes."""
    response = await client.get("/api/stocks/batch?symbols=NVDA,MU,SPCX")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    data = response.json()
    assert "quotes" in data, f"Response keys: {data.keys()}"
    assert len(data["quotes"]) == 3
    symbols = [q["symbol"] for q in data["quotes"]]
    assert symbols == ["NVDA", "MU", "SPCX"]
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_get_batch_stock_quotes_empty(client, mock_yfinance_ticker):
    """GET /api/stocks/batch?symbols= should return 400."""
    response = await client.get("/api/stocks/batch?symbols=")
    assert response.status_code == 400
    assert "At least one symbol required" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_batch_stock_quotes_whitespace(client, mock_yfinance_ticker):
    """GET /api/stocks/batch should handle whitespace in symbols."""
    response = await client.get("/api/stocks/batch?symbols= NVDA , MU ")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    data = response.json()
    assert "quotes" in data
    assert len(data["quotes"]) == 2
