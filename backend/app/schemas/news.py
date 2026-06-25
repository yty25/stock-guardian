"""Pydantic schemas for news items."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class NewsResponse(BaseModel):
    """Single news item."""
    id: int
    symbol: Optional[str] = None
    title: str
    summary: Optional[str] = None
    url: Optional[str] = None
    source: Optional[str] = None
    sentiment: Optional[str] = None        # positive / negative / neutral
    sentiment_score: Optional[float] = None # -1.0 ~ 1.0
    published_at: datetime
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NewsFilter(BaseModel):
    """Filter params for news query."""
    symbols: Optional[str] = Field(None, description="Comma-separated tickers")
    limit: int = Field(default=20, ge=1, le=100)
    source: Optional[str] = None
    sentiment: Optional[str] = None


class NewsListResponse(BaseModel):
    """Paginated news response."""
    total: int
    items: list[NewsResponse]
