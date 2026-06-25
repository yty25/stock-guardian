"""News aggregation service using Finnhub API with Google News RSS fallback."""

import logging
import re
from datetime import datetime, timezone
from typing import Optional

import httpx
from bs4 import BeautifulSoup

from app.config import settings

logger = logging.getLogger(__name__)

FINNHUB_BASE = "https://finnhub.io/api/v1"
GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"

# Rate-limit awareness: Finnhub free tier = 60 req/min
LAST_FINNHUB_CALL = 0


async def fetch_news_from_finnhub(
    symbol: Optional[str] = None,
    limit: int = 20,
) -> list[dict]:
    """
    Fetch company news from Finnhub.
    Returns list of dicts with title, summary, url, source, published_at.
    """
    if not settings.finnhub_api_key:
        logger.warning("Finnhub API key not configured, skipping")
        return []

    params = {"token": settings.finnhub_api_key}
    endpoint = f"{FINNHUB_BASE}/company-news"

    if symbol:
        params["symbol"] = symbol.upper()

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(endpoint, params=params)
            resp.raise_for_status()
            # Finnhub returns news for the last week
            items = resp.json()[:limit]
    except Exception as e:
        logger.error(f"Finnhub fetch failed: {e}")
        return []

    results = []
    for item in items:
        published_at = None
        if item.get("datetime"):
            try:
                published_at = datetime.fromtimestamp(item["datetime"], tz=timezone.utc)
            except Exception as e:
                logger.warning(f"Failed to parse published_at timestamp: {e}")

        results.append({
            "title": item.get("headline", ""),
            "summary": item.get("summary", ""),
            "url": item.get("url", ""),
            "source": item.get("source", "finnhub"),
            "published_at": published_at or datetime.utcnow(),
            # Finnhub returns related symbols
            "symbol": item.get("related", "").split(",")[0].strip() if item.get("related") else symbol,
        })

    return results


async def fetch_news_from_google_rss(
    query: str,
    limit: int = 20,
) -> list[dict]:
    """
    Fallback: fetch from Google News RSS.
    Parses the RSS feed for structured news data.
    """
    params = {
        "q": query,
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
    }
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(GOOGLE_NEWS_RSS, params=params)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "xml")
    except Exception as e:
        logger.error(f"Google News RSS fetch failed: {e}")
        return []

    items = soup.find_all("item")[:limit]
    results = []
    for item in items:
        title = item.find("title")
        link = item.find("link")
        pub_date = item.find("pubDate")
        source = item.find("source")

        published_at = datetime.utcnow()
        if pub_date and pub_date.text:
            try:
                from email.utils import parsedate_to_datetime
                published_at = parsedate_to_datetime(pub_date.text)
            except Exception as e:
                logger.warning(f"Failed to parse pubDate: {e}")

        results.append({
            "title": title.text if title else "",
            "summary": "",
            "url": link.text if link else "",
            "source": source.text if source else "googlenews",
            "published_at": published_at,
            "symbol": None,
        })

    return results


async def get_news(
    symbols: Optional[list[str]] = None,
    limit: int = 20,
    source: Optional[str] = None,
) -> list[dict]:
    """Aggregate news from multiple sources for given symbols."""
    all_news: list[dict] = []

    if not symbols:
        symbols = ["NVDA", "SPCX", "MU"]

    for sym in symbols:
        # Try Finnhub first
        if not source or source == "finnhub":
            finnhub_news = await fetch_news_from_finnhub(sym, limit=max(5, limit // len(symbols)))
            for n in finnhub_news:
                n["symbol"] = n.get("symbol") or sym
            all_news.extend(finnhub_news)

        # RSS fallback if Finnhub gave nothing
        if len(all_news) < 3 and (not source or source in ("googlenews", "rss")):
            query = f"{sym} stock"
            rss_news = await fetch_news_from_google_rss(query, limit=5)
            for n in rss_news:
                n["symbol"] = sym
            all_news.extend(rss_news)

    # Deduplicate by URL
    seen_urls = set()
    unique = []
    for n in all_news:
        url = n.get("url", n.get("title", ""))
        if url not in seen_urls:
            seen_urls.add(url)
            unique.append(n)

    # Sort by published_at descending
    unique.sort(key=lambda x: x.get("published_at", datetime.min), reverse=True)
    return unique[:limit]


async def get_trending(limit: int = 10) -> list[dict]:
    """Get trending market news (general, not stock-specific)."""
    # Fetch general market news
    params = {"token": settings.finnhub_api_key, "category": "general"}
    endpoint = f"{FINNHUB_BASE}/news"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(endpoint, params=params)
            resp.raise_for_status()
            items = resp.json()[:limit]
    except Exception as e:
        logger.error(f"Trending news fetch failed: {e}")
        return []

    results = []
    for item in items:
        published_at = datetime.fromtimestamp(item.get("datetime", 0), tz=timezone.utc) \
            if item.get("datetime") else datetime.utcnow()
        results.append({
            "title": item.get("headline", ""),
            "summary": item.get("summary", ""),
            "url": item.get("url", ""),
            "source": item.get("source", "finnhub"),
            "published_at": published_at,
            "symbol": None,
        })
    return results


async def save_news_to_db(news_items: list[dict]):
    """Persist fetched news items to database."""
    from app.database import async_session
    from app.models import NewsItem
    from sqlalchemy import select

    async with async_session() as session:
        # Batch dedup: collect all URLs and check in one query
        urls = [item.get("url") for item in news_items if item.get("url")]
        existing_urls: set[str] = set()
        if urls:
            stmt = select(NewsItem.url).where(NewsItem.url.in_(urls))
            result = await session.execute(stmt)
            existing_urls = {row[0] for row in result.fetchall()}

        for item in news_items:
            # Skip if URL already exists
            if item.get("url") and item["url"] in existing_urls:
                continue

            news = NewsItem(
                symbol=item.get("symbol"),
                title=item["title"],
                summary=item.get("summary") or "",
                url=item.get("url"),
                source=item.get("source"),
                published_at=item["published_at"] or datetime.utcnow(),
            )
            session.add(news)
        await session.commit()
