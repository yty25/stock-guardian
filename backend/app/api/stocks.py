"""Stock quotes & history API endpoints."""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import StockPrice
from app.schemas.stock import (
    StockQuote,
    StockHistoryResponse,
    BatchStockResponse,
    KlinePoint,
    TechnicalIndicators,
)
from app.services.stock_service import get_quote, get_history, get_indicators, get_batch_quotes

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/stocks", tags=["Stocks"])


@router.get("/batch", response_model=BatchStockResponse)
async def get_batch_stock_quotes(symbols: str = Query(..., description="Comma-separated tickers, e.g. NVDA,MU,SPCX")):
    """Get quotes for multiple stocks at once."""
    symbol_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    if not symbol_list:
        raise HTTPException(status_code=400, detail="At least one symbol required")

    quotes_data = await get_batch_quotes(symbol_list)
    quotes = [StockQuote(**q) for q in quotes_data]

    return BatchStockResponse(quotes=quotes, updated_at=datetime.utcnow())


@router.get("/{symbol}", response_model=StockQuote)
async def get_stock_quote(symbol: str):
    """Get real-time quote for a single stock."""
    quote_data = await get_quote(symbol)

    if quote_data.get("price") is None:
        raise HTTPException(status_code=503, detail=f"Unable to fetch quote for {symbol.upper()}")

    return StockQuote(**quote_data)


@router.get("/{symbol}/history", response_model=StockHistoryResponse)
async def get_stock_history(
    symbol: str,
    period: str = Query(default="1mo", description="1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y"),
    interval: str = Query(default="1d", description="1m, 5m, 15m, 1h, 1d, 1wk, 1mo"),
):
    """Get K-line history for a stock."""
    history_data = await get_history(symbol, period=period, interval=interval)

    kline_points = [KlinePoint(**p) for p in history_data]

    # Also fetch indicators
    indicators_dict = await get_indicators(symbol)
    indicators = TechnicalIndicators(**indicators_dict) if indicators_dict else None

    return StockHistoryResponse(
        symbol=symbol.upper(),
        interval=interval,
        data=kline_points,
        indicators=indicators,
    )


@router.get("/{symbol}/indicators", response_model=TechnicalIndicators)
async def get_stock_indicators(symbol: str):
    """Get technical indicators (MA, MACD, RSI) for a stock."""
    indicators_dict = await get_indicators(symbol)
    return TechnicalIndicators(**indicators_dict)



