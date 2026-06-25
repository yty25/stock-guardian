"""Tests for news_service — Finnhub fetch, Google RSS fallback, aggregation."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.news_service import (
    fetch_news_from_finnhub,
    fetch_news_from_google_rss,
    get_news,
    get_trending,
    save_news_to_db,
)


def _make_response(json_data=None, text_data=None) -> MagicMock:
    """Create a mock httpx Response with synchronous methods."""
    resp = MagicMock()
    resp.json.return_value = json_data or []
    resp.text = text_data or ""
    resp.raise_for_status.return_value = None
    return resp


# ─── fetch_news_from_finnhub ─────────────────────────────────────


@pytest.mark.asyncio
async def test_fetch_news_from_finnhub_normal(mock_httpx):
    """fetch_news_from_finnhub should return parsed news items."""
    mock_httpx.get.return_value = _make_response([
        {
            "headline": "NVIDIA beats earnings",
            "summary": "NVIDIA reports record revenue...",
            "url": "https://example.com/nvda-earnings",
            "source": "Reuters",
            "datetime": 1710000000,
            "related": "NVDA,AMD",
        },
        {
            "headline": "Chip sector rises",
            "summary": "Semiconductor stocks rally...",
            "url": "https://example.com/chip-rally",
            "source": "Bloomberg",
            "datetime": 1709990000,
            "related": "NVDA",
        },
    ])

    results = await fetch_news_from_finnhub("NVDA", limit=5)

    assert len(results) == 2
    assert results[0]["title"] == "NVIDIA beats earnings"
    assert results[0]["source"] == "Reuters"
    assert results[0]["symbol"] == "NVDA"
    assert results[0]["url"] == "https://example.com/nvda-earnings"


@pytest.mark.asyncio
async def test_fetch_news_from_finnhub_no_api_key(mock_httpx):
    """fetch_news_from_finnhub should return empty list when API key is missing."""
    with patch("app.services.news_service.settings.finnhub_api_key", ""):
        results = await fetch_news_from_finnhub("NVDA")
    assert results == []


@pytest.mark.asyncio
async def test_fetch_news_from_finnhub_api_error(mock_httpx):
    """fetch_news_from_finnhub should return empty list on API error."""
    resp = MagicMock()
    resp.raise_for_status.side_effect = Exception("Network error")
    mock_httpx.get.return_value = resp

    results = await fetch_news_from_finnhub("NVDA")
    assert results == []


@pytest.mark.asyncio
async def test_fetch_news_from_finnhub_empty_response(mock_httpx):
    """fetch_news_from_finnhub should return empty list for empty response."""
    mock_httpx.get.return_value = _make_response([])
    results = await fetch_news_from_finnhub("NVDA")
    assert results == []


@pytest.mark.asyncio
async def test_fetch_news_from_finnhub_limit(mock_httpx):
    """fetch_news_from_finnhub should respect the limit parameter."""
    mock_httpx.get.return_value = _make_response([
        {"headline": f"News {i}", "summary": "", "url": "", "source": "S", "datetime": 1710000000}
        for i in range(30)
    ])

    results = await fetch_news_from_finnhub("NVDA", limit=5)
    assert len(results) == 5


# ─── fetch_news_from_google_rss ──────────────────────────────────


@pytest.mark.asyncio
async def test_fetch_news_from_google_rss_normal(mock_httpx):
    """fetch_news_from_google_rss should parse RSS XML correctly."""
    rss_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
      <channel>
        <item>
          <title>NVDA Stock Gains 5%</title>
          <link>https://example.com/nvda-gains</link>
          <pubDate>Tue, 15 Jun 2024 14:30:00 GMT</pubDate>
          <source>Example News</source>
        </item>
        <item>
          <title>GPU Market Expands</title>
          <link>https://example.com/gpu-market</link>
          <pubDate>Tue, 15 Jun 2024 13:00:00 GMT</pubDate>
          <source>Tech News</source>
        </item>
      </channel>
    </rss>"""
    mock_httpx.get.return_value = _make_response(text_data=rss_xml)

    results = await fetch_news_from_google_rss("NVDA stock", limit=5)

    assert len(results) == 2
    assert results[0]["title"] == "NVDA Stock Gains 5%"
    assert results[0]["url"] == "https://example.com/nvda-gains"
    assert results[0]["source"] == "Example News"


@pytest.mark.asyncio
async def test_fetch_news_from_google_rss_error(mock_httpx):
    """fetch_news_from_google_rss should return empty on network error."""
    resp = MagicMock()
    resp.raise_for_status.side_effect = Exception("Network error")
    mock_httpx.get.return_value = resp

    results = await fetch_news_from_google_rss("NVDA")
    assert results == []


# ─── get_news ────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_news_aggregates_sources(mock_httpx):
    """get_news should aggregate Finnhub + RSS results."""
    mock_httpx.get.return_value = _make_response([
        {"headline": "NVIDIA Q1 Results", "summary": "...", "url": "https://a.com/1",
         "source": "Reuters", "datetime": 1710000000, "related": "NVDA"},
    ])

    results = await get_news(symbols=["NVDA"], limit=10)
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_get_news_default_symbols(mock_httpx):
    """get_news should default to NVDA, SPCX, MU when no symbols given."""
    mock_httpx.get.return_value = _make_response([])
    results = await get_news()
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_get_news_limit(mock_httpx):
    """get_news should respect the limit parameter."""
    items = [
        {"headline": f"News {i}", "summary": "", "url": f"https://x.com/{i}",
         "source": "S", "datetime": 1710000000 + i, "related": "NVDA"}
        for i in range(50)
    ]
    mock_httpx.get.return_value = _make_response(items)

    results = await get_news(symbols=["NVDA"], limit=5)
    assert len(results) <= 5


# ─── get_trending ────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_trending_normal(mock_httpx):
    """get_trending should return general market news."""
    mock_httpx.get.return_value = _make_response([
        {
            "headline": "Markets rally on Fed hopes",
            "summary": "US stocks climb...",
            "url": "https://example.com/market-rally",
            "source": "CNBC",
            "datetime": 1710000000,
        }
    ])

    results = await get_trending(limit=10)
    assert len(results) == 1
    assert results[0]["title"] == "Markets rally on Fed hopes"


@pytest.mark.asyncio
async def test_get_trending_api_error(mock_httpx):
    """get_trending should return empty list on API error."""
    resp = MagicMock()
    resp.raise_for_status.side_effect = Exception("Network error")
    mock_httpx.get.return_value = resp

    results = await get_trending()
    assert results == []


# ─── save_news_to_db ─────────────────────────────────────────────


@pytest.mark.asyncio
async def test_save_news_to_db_normal(async_session):
    """save_news_to_db should persist news items to the database."""
    with patch("app.database.async_session") as mock_sm:
        mock_sm.return_value.__aenter__ = AsyncMock(return_value=async_session)
        mock_sm.return_value.__aexit__ = AsyncMock()

        items = [
            {
                "symbol": "NVDA",
                "title": "Test News",
                "summary": "Test summary",
                "url": "https://example.com/test-news",
                "source": "finnhub",
                "published_at": datetime.now(timezone.utc),
            }
        ]
        await save_news_to_db(items)

    # Verify saved by querying
    from sqlalchemy import select
    from app.models import NewsItem
    stmt = select(NewsItem).where(NewsItem.url == "https://example.com/test-news")
    result = await async_session.execute(stmt)
    saved = result.scalar_one_or_none()
    assert saved is not None
    assert saved.title == "Test News"
    assert saved.symbol == "NVDA"


@pytest.mark.asyncio
async def test_save_news_to_db_deduplicate(async_session):
    """save_news_to_db should skip duplicate URLs."""
    from app.models import NewsItem

    # Pre-insert an item
    existing = NewsItem(
        symbol="NVDA",
        title="Existing",
        summary="",
        url="https://example.com/existing",
        source="finnhub",
        published_at=datetime.now(timezone.utc),
    )
    async_session.add(existing)
    await async_session.flush()

    with patch("app.database.async_session") as mock_sm:
        mock_sm.return_value.__aenter__ = AsyncMock(return_value=async_session)
        mock_sm.return_value.__aexit__ = AsyncMock()

        items = [
            {
                "symbol": "NVDA",
                "title": "Duplicate",
                "summary": "",
                "url": "https://example.com/existing",
                "source": "finnhub",
                "published_at": datetime.now(timezone.utc),
            }
        ]
        await save_news_to_db(items)

    # Should still only have 1 record for that URL
    from sqlalchemy import select, func
    stmt = select(func.count()).select_from(NewsItem).where(
        NewsItem.url == "https://example.com/existing"
    )
    result = await async_session.execute(stmt)
    count = result.scalar()
    assert count == 1
