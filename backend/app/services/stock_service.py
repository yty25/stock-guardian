"""Stock data service using yfinance with DB cache fallback."""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional

import yfinance as yf

from app.models import StockPrice

logger = logging.getLogger(__name__)

# Track symbols we support
TRACKED_SYMBOLS = ["NVDA", "SPCX", "MU"]


async def get_quote(symbol: str) -> dict:
    """
    Fetch real-time quote from yfinance.
    Falls back to latest cached DB price on failure.
    """
    symbol = symbol.upper()
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info if ticker.info else {}

        fast_info = {}
        try:
            fast_info = ticker.fast_info if hasattr(ticker, 'fast_info') else {}
        except Exception:
            pass

        price = (
            fast_info.get("lastPrice")
            or fast_info.get("regularMarketPrice")
            or info.get("currentPrice")
            or info.get("regularMarketPrice")
        )
        prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
        change = (price - prev_close) if (price and prev_close) else None
        change_pct = round((change / prev_close) * 100, 2) if (change and prev_close) else None

        return {
            "symbol": symbol,
            "price": round(price, 2) if price else None,
            "open": round(fast_info.get("open"), 2) if fast_info.get("open") else None,
            "high": round(fast_info.get("dayHigh"), 2) if fast_info.get("dayHigh") else None,
            "low": round(fast_info.get("dayLow"), 2) if fast_info.get("dayLow") else None,
            "previous_close": round(prev_close, 2) if prev_close else None,
            "volume": info.get("volume"),
            "change": round(change, 2) if change else None,
            "change_pct": change_pct,
            "recorded_at": datetime.utcnow(),
        }
    except Exception as e:
        logger.warning(f"yfinance quote failed for {symbol}: {e}, falling back to DB cache")
        return await _get_cached_quote(symbol)


async def get_history(
    symbol: str,
    period: str = "1mo",
    interval: str = "1d",
) -> list[dict]:
    """Fetch K-line history from yfinance."""
    symbol = symbol.upper()
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)

        if df.empty:
            logger.warning(f"No history data for {symbol} (period={period}, interval={interval})")
            return []

        result = []
        for idx, row in df.iterrows():
            result.append({
                "date": idx.strftime("%Y-%m-%d") if hasattr(idx, "strftime") else str(idx),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "close": round(float(row["Close"]), 2),
                "volume": int(row["Volume"]),
            })
        return result
    except Exception as e:
        logger.error(f"yfinance history failed for {symbol}: {e}")
        return []


async def get_indicators(symbol: str) -> dict:
    """Calculate technical indicators: MA, MACD, RSI."""
    symbol = symbol.upper()
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="3mo")

        if df.empty or len(df) < 20:
            return {"symbol": symbol, "updated_at": datetime.utcnow()}

        close = df["Close"]

        def sma(series, window):
            return round(float(series.rolling(window=window).mean().iloc[-1]), 2)

        # Moving Averages
        ma5 = sma(close, 5) if len(close) >= 5 else None
        ma10 = sma(close, 10) if len(close) >= 10 else None
        ma20 = sma(close, 20) if len(close) >= 20 else None
        ma60 = sma(close, 60) if len(close) >= 60 else None

        # MACD
        macd_val, macd_signal, macd_hist = None, None, None
        if len(close) >= 26:
            ema12 = close.ewm(span=12, adjust=False).mean()
            ema26 = close.ewm(span=26, adjust=False).mean()
            macd_line = ema12 - ema26
            signal_line = macd_line.ewm(span=9, adjust=False).mean()
            macd_val = round(float(macd_line.iloc[-1]), 4)
            macd_signal = round(float(signal_line.iloc[-1]), 4)
            macd_hist = round(float(macd_line.iloc[-1] - signal_line.iloc[-1]), 4)

        # RSI-14
        rsi = None
        if len(close) >= 14:
            delta = close.diff()
            gain = delta.where(delta > 0, 0.0)
            loss = -delta.where(delta < 0, 0.0)
            avg_gain = gain.rolling(window=14).mean().iloc[-1]
            avg_loss = loss.rolling(window=14).mean().iloc[-1]
            if avg_loss != 0:
                rs = avg_gain / avg_loss
                rsi = round(float(100 - (100 / (1 + rs))), 2)

        return {
            "symbol": symbol,
            "ma5": ma5,
            "ma10": ma10,
            "ma20": ma20,
            "ma60": ma60,
            "macd": macd_val,
            "macd_signal": macd_signal,
            "macd_histogram": macd_hist,
            "rsi_14": rsi,
            "updated_at": datetime.utcnow(),
        }
    except Exception as e:
        logger.error(f"Indicators calculation failed for {symbol}: {e}")
        return {"symbol": symbol, "updated_at": datetime.utcnow()}


async def get_batch_quotes(symbols: list[str]) -> list[dict]:
    """Fetch quotes for multiple symbols in parallel."""
    results = await asyncio.gather(*[get_quote(s) for s in symbols])
    return list(results)


async def _get_cached_quote(symbol: str) -> dict:
    """
    Fallback: return the most recent StockPrice record from DB.
    Called by get_quote when yfinance fails.
    """
    from app.database import async_session
    from sqlalchemy import select, desc

    async with async_session() as session:
        stmt = (
            select(StockPrice)
            .where(StockPrice.symbol == symbol.upper())
            .order_by(desc(StockPrice.recorded_at))
            .limit(1)
        )
        result = await session.execute(stmt)
        row = result.scalar_one_or_none()

    if row:
        return {
            "symbol": row.symbol,
            "price": float(row.price),
            "open": float(row.open) if row.open else None,
            "high": float(row.high) if row.high else None,
            "low": float(row.low) if row.low else None,
            "previous_close": None,
            "volume": row.volume,
            "change_pct": float(row.change_pct) if row.change_pct else None,
            "recorded_at": row.recorded_at,
        }

    return {
        "symbol": symbol.upper(),
        "price": None,
        "recorded_at": datetime.utcnow(),
    }
