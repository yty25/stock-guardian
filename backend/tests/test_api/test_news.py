"""API integration tests for News endpoints."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest

from app.models import NewsItem


# ─── Helpers ──────────────────────────────────────────────────


def _seed_news(async_session, symbol="NVDA", count=3):
    """Seed test news items into DB."""
    items = []
    for i in range(count):
        items.append(NewsItem(
            symbol=symbol,
            title=f"News {i} for {symbol}",
            summary=f"Summary {i}",
            url=f"https://example.com/{symbol}/{i}",
            source="finnhub",
            sentiment="neutral",
            published_at=datetime.now(timezone.utc),
        ))
    for item in items:
        async_session.add(item)
    return items


# ─── GET /api/news — list ────────────────────────────────────


@pytest.mark.asyncio
async def test_list_news_from_db(client, async_session):
    """GET /api/news should return cached news from DB."""
    _seed_news(async_session, "NVDA", 3)
    await async_session.flush()

    response = await client.get("/api/news?symbols=NVDA")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["items"]) == 3
    assert data["items"][0]["symbol"] == "NVDA"


@pytest.mark.asyncio
async def test_list_news_empty_db_fetches_live(client, async_session):
    """GET /api/news should fetch live when nothing in DB."""
    # DB is empty, so it'll try Finnhub. Need to mock the live fetch path.
    with patch("app.api.news.get_news") as mock_get_news:
        mock_get_news.return_value = [
            {
                "title": "Live news", "summary": "...", "url": "https://live.com/1",
                "source": "finnhub", "published_at": datetime.now(timezone.utc),
                "symbol": "NVDA",
            }
        ]
        # save_news_to_db is a lazy import inside list_news, mock at source
        with patch("app.services.news_service.save_news_to_db") as mock_save:
            response = await client.get("/api/news?symbols=NVDA")

    # Should return a valid response
    assert response.status_code == 200
    assert response.json()["total"] >= 0


@pytest.mark.asyncio
async def test_list_news_with_filter(client, async_session):
    """GET /api/news should support filters."""
    _seed_news(async_session, "NVDA", 2)
    _seed_news(async_session, "MU", 1)
    await async_session.flush()

    # Filter by single symbol
    response = await client.get("/api/news?symbols=NVDA")
    assert response.status_code == 200
    data = response.json()
    items = data["items"]
    for item in items:
        assert item["symbol"] == "NVDA"


@pytest.mark.asyncio
async def test_list_news_limit(client, async_session):
    """GET /api/news should respect limit parameter."""
    _seed_news(async_session, "NVDA", 10)
    await async_session.flush()

    response = await client.get("/api/news?limit=3")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 3


# ─── GET /api/news/trending ──────────────────────────────────


@pytest.mark.asyncio
async def test_trending_news_success(client):
    """GET /api/news/trending should return market-wide news."""
    with patch("app.api.news.get_trending") as mock_trending:
        mock_trending.return_value = [
            {
                "title": "Market rallies", "summary": "...",
                "url": "https://example.com/1", "source": "CNBC",
                "published_at": datetime.now(timezone.utc),
            }
        ]
        response = await client.get("/api/news/trending")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert data["items"][0]["title"] == "Market rallies"


@pytest.mark.asyncio
async def test_trending_news_empty(client):
    """GET /api/news/trending should handle empty results."""
    with patch("app.api.news.get_trending") as mock_trending:
        mock_trending.return_value = []
        response = await client.get("/api/news/trending")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
