"""News API endpoints."""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import NewsItem
from app.schemas.news import NewsResponse, NewsFilter, NewsListResponse
from app.services.news_service import get_news, get_trending

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/news", tags=["News"])


@router.get("", response_model=NewsListResponse)
async def list_news(
    symbols: Optional[str] = Query(None, description="Comma-separated tickers"),
    limit: int = Query(default=20, ge=1, le=100),
    source: Optional[str] = Query(None),
    sentiment: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Fetch news items with optional filters.
    First checks DB cache, then falls back to live fetch from Finnhub/RSS.
    """
    symbol_list = [s.strip().upper() for s in symbols.split(",")] if symbols else None

    # Try DB first
    query = select(NewsItem)
    if symbol_list:
        from sqlalchemy import or_
        query = query.where(or_(*[NewsItem.symbol == s for s in symbol_list]))
    if source:
        query = query.where(NewsItem.source == source)
    if sentiment:
        query = query.where(NewsItem.sentiment == sentiment)

    query = query.order_by(desc(NewsItem.published_at)).limit(limit)
    result = await db.execute(query)
    items = result.scalars().all()

    if items:
        return NewsListResponse(
            total=len(items),
            items=[NewsResponse.model_validate(item) for item in items],
        )

    # Fallback: live fetch
    live_news = await get_news(symbols=symbol_list, limit=limit)

    # Save to DB for caching
    from app.services.news_service import save_news_to_db
    await save_news_to_db(live_news)

    # Re-query after saving
    query2 = select(NewsItem).order_by(desc(NewsItem.published_at)).limit(limit)
    if symbol_list:
        from sqlalchemy import or_
        query2 = query2.where(or_(*[NewsItem.symbol == s for s in symbol_list]))

    result2 = await db.execute(query2)
    items2 = result2.scalars().all()

    return NewsListResponse(
        total=len(items2),
        items=[NewsResponse.model_validate(item) for item in items2],
    )


@router.get("/trending", response_model=NewsListResponse)
async def trending_news(limit: int = Query(default=10, ge=1, le=50)):
    """Get trending/market-wide news."""
    items = await get_trending(limit=limit)

    # Convert to NewsResponse-like format
    news_responses = []
    for item in items:
        from app.schemas.news import NewsResponse
        # Use a generated id since these aren't persisted
        news_responses.append({
            "id": hash(item.get("url", item.get("title", ""))) % 10**9,
            "title": item.get("title", ""),
            "summary": item.get("summary", ""),
            "url": item.get("url", ""),
            "source": item.get("source", ""),
            "published_at": item.get("published_at", datetime.utcnow()),
        })

    return NewsListResponse(
        total=len(news_responses),
        items=news_responses,
    )
