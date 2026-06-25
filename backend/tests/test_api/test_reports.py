"""API integration tests for Reports endpoints.

NOTE: Some tests are skipped because SQLite does not support
PostgreSQL ARRAY type used by the AnalysisReport model.
The compilation hook converts DDL but SQLite can't bind Python lists.
"""

from datetime import datetime
from unittest.mock import patch

import pytest

from app.models import Portfolio, NewsItem


# ─── Helpers ──────────────────────────────────────────────────


def _seed_portfolio(async_session):
    """Seed portfolio with test positions."""
    pos = Portfolio(
        symbol="NVDA",
        name="NVIDIA Corp",
        quantity=100.0,
        avg_cost=120.50,
        currency="USD",
    )
    async_session.add(pos)
    return pos


# ─── GET /api/reports/latest ─────────────────────────────────


@pytest.mark.asyncio
async def test_get_latest_report_not_found(client):
    """GET /api/reports/latest should return 404 when no reports exist."""
    response = await client.get("/api/reports/latest")
    assert response.status_code == 404


# ─── GET /api/reports — list ────────────────────────────────


@pytest.mark.asyncio
async def test_list_reports_empty(client):
    """GET /api/reports should return empty list."""
    response = await client.get("/api/reports")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []


# ─── POST /api/reports/generate ──────────────────────────────


@pytest.mark.asyncio
async def test_generate_report_empty_portfolio(client):
    """POST /api/reports/generate should return 400 for empty portfolio."""
    response = await client.post("/api/reports/generate")
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


@pytest.mark.skip(reason="SQLite cannot bind Python list for PostgreSQL ARRAY type")
@pytest.mark.asyncio
async def test_generate_report_success(client, async_session):
    """POST /api/reports/generate should generate and save a report."""
    _seed_portfolio(async_session)
    await async_session.flush()

    with patch("app.api.reports.generate_daily_report") as mock_gen:
        mock_gen.return_value = "# 报告\n\n市场概况...\n\n> ⚠️ 免责声明"

        with patch("app.api.reports.get_batch_quotes") as mock_quotes:
            mock_quotes.return_value = [
                {"symbol": "NVDA", "price": 130.50, "change_pct": 1.95}
            ]

            response = await client.post("/api/reports/generate")

    assert response.status_code == 201
    data = response.json()
    assert data["report_type"] == "on_demand"
    assert "报告" in data["content"]
    assert "NVDA" in data["symbols"]
    assert "id" in data


@pytest.mark.skip(reason="SQLite cannot bind Python list for PostgreSQL ARRAY type")
@pytest.mark.asyncio
async def test_generate_report_with_type(client, async_session):
    """POST /api/reports/generate should accept report_type."""
    _seed_portfolio(async_session)
    await async_session.flush()

    with patch("app.api.reports.generate_daily_report") as mock_gen:
        mock_gen.return_value = "# 周报\n\n> ⚠️ 免责声明"
        with patch("app.api.reports.get_batch_quotes") as mock_quotes:
            mock_quotes.return_value = [{"symbol": "NVDA", "price": 130.50}]
            response = await client.post("/api/reports/generate", json={"report_type": "weekly"})

    assert response.status_code == 201
    assert response.json()["report_type"] == "weekly"


@pytest.mark.skip(reason="SQLite cannot bind Python list for PostgreSQL ARRAY type")
@pytest.mark.asyncio
async def test_generate_report_detects_sentiment(client, async_session):
    """POST /api/reports/generate should detect sentiment from content."""
    _seed_portfolio(async_session)
    await async_session.flush()

    with patch("app.api.reports.generate_daily_report") as mock_gen:
        mock_gen.return_value = "# 看涨报告\n\n买入建议\n\n> ⚠️ 免责声明"
        with patch("app.api.reports.get_batch_quotes") as mock_quotes:
            mock_quotes.return_value = [{"symbol": "NVDA", "price": 130.50}]
            response = await client.post("/api/reports/generate")

    assert response.status_code == 201
    assert response.json()["sentiment"] == "bullish"


@pytest.mark.skip(reason="SQLite cannot bind Python list for PostgreSQL ARRAY type")
@pytest.mark.asyncio
async def test_list_reports_with_data(client, async_session):
    """GET /api/reports should return generated reports."""
    _seed_portfolio(async_session)
    await async_session.flush()

    with patch("app.api.reports.generate_daily_report") as mock_gen:
        mock_gen.return_value = "# Report\n\n> ⚠️ 免责声明"
        with patch("app.api.reports.get_batch_quotes") as mock_quotes:
            mock_quotes.return_value = [{"symbol": "NVDA", "price": 130.50}]
            await client.post("/api/reports/generate")

    response = await client.get("/api/reports")
    assert response.status_code == 200
    assert response.json()["total"] == 1
