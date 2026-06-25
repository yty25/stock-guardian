"""Pydantic schemas for stock quotes, history, and indicators."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class StockQuote(BaseModel):
    """Real-time stock quote."""
    symbol: str
    price: float
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    previous_close: Optional[float] = None
    volume: Optional[int] = None
    change: Optional[float] = None          # Price change
    change_pct: Optional[float] = None      # Change percentage
    recorded_at: Optional[datetime] = None


class KlinePoint(BaseModel):
    """Single K-line (candlestick) data point."""
    date: str                               # ISO date string
    open: float
    high: float
    low: float
    close: float
    volume: int


class TechnicalIndicators(BaseModel):
    """Technical indicators for a stock."""
    symbol: str
    ma5: Optional[float] = None
    ma10: Optional[float] = None
    ma20: Optional[float] = None
    ma60: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    rsi_14: Optional[float] = None
    updated_at: Optional[datetime] = None


class StockHistoryResponse(BaseModel):
    """K-line history response."""
    symbol: str
    interval: str                          # 1d, 1wk, 1mo
    data: list[KlinePoint]
    indicators: Optional[TechnicalIndicators] = None


class BatchStockResponse(BaseModel):
    """Batch stock quote response."""
    quotes: list[StockQuote]
    updated_at: datetime
