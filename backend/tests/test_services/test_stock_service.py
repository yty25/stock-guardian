"""Tests for stock_service — get_quote, get_history, get_indicators, get_batch_quotes."""

from datetime import datetime
from unittest.mock import patch, AsyncMock, MagicMock

import pytest

from app.services.stock_service import (
    get_quote,
    get_history,
    get_indicators,
    get_batch_quotes,
    TRACKED_SYMBOLS,
)


# ─── get_quote ──────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_quote_normal(mock_yfinance_ticker):
    """get_quote should return correct fields when yfinance succeeds."""
    result = await get_quote("NVDA")

    assert result["symbol"] == "NVDA"
    assert result["price"] == 130.50
    assert result["open"] == 129.00
    assert result["high"] == 131.00
    assert result["low"] == 128.50
    assert result["previous_close"] == 128.00
    assert result["volume"] == 45000000
    assert result["change"] == pytest.approx(2.50)
    assert result["change_pct"] == pytest.approx(1.95, abs=0.1)
    assert "recorded_at" in result


@pytest.mark.asyncio
async def test_get_quote_no_fast_info(mock_yfinance_ticker):
    """get_quote should fall back to info dict when fast_info is unavailable."""
    mock_yfinance_ticker.return_value.fast_info = {}

    result = await get_quote("NVDA")

    assert result["price"] == 130.50
    assert result["volume"] == 45000000


@pytest.mark.asyncio
async def test_get_quote_missing_prev_close(mock_yfinance_ticker):
    """get_quote should handle missing previous_close gracefully."""
    mock_yfinance_ticker.return_value.info.pop("previousClose", None)

    result = await get_quote("NVDA")

    assert result["symbol"] == "NVDA"
    assert result["change"] is None
    assert result["change_pct"] is None


@pytest.mark.asyncio
async def test_get_quote_lowercase_symbol(mock_yfinance_ticker):
    """get_quote should uppercase the symbol."""
    await get_quote("nvda")
    args, _ = mock_yfinance_ticker.call_args
    assert args[0] == "NVDA"


@pytest.mark.asyncio
async def test_get_quote_api_error_fallback(async_session):
    """When yfinance fails, get_quote should fall back to DB cache."""
    from app.models import StockPrice

    cached = StockPrice(
        symbol="NVDA",
        price=130.0,
        open=129.0,
        high=131.0,
        low=128.5,
        volume=45000000,
        change_pct=1.5,
        recorded_at=datetime.utcnow(),
    )
    async_session.add(cached)
    await async_session.flush()

    # _get_cached_quote does `from app.database import async_session`
    # so patch at app.database
    with patch("app.database.async_session") as mock_sm:
        mock_sm.return_value.__aenter__ = AsyncMock(return_value=async_session)
        mock_sm.return_value.__aexit__ = AsyncMock()

        with patch("yfinance.Ticker", side_effect=Exception("API down")):
            result = await get_quote("NVDA")

    assert result["symbol"] == "NVDA"
    assert result["price"] == 130.0


@pytest.mark.asyncio
async def test_get_quote_api_error_no_cache(async_session):
    """When both yfinance and cache fail, return placeholder."""
    with patch("app.database.async_session") as mock_sm:
        mock_sm.return_value.__aenter__ = AsyncMock(return_value=async_session)
        mock_sm.return_value.__aexit__ = AsyncMock()

        with patch("yfinance.Ticker", side_effect=Exception("API down")):
            result = await get_quote("NVDA")

    assert result["symbol"] == "NVDA"
    assert result["price"] is None


# ─── get_history ─────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_history_normal(mock_yfinance_ticker):
    """get_history should return OHLCV data list."""
    result = await get_history("NVDA", period="1mo", interval="1d")

    assert isinstance(result, list)
    assert len(result) > 0
    first = result[0]
    assert "date" in first
    assert "open" in first
    assert "high" in first
    assert "low" in first
    assert "close" in first
    assert "volume" in first
    assert isinstance(first["open"], float)
    assert isinstance(first["volume"], int)


@pytest.mark.asyncio
async def test_get_history_empty(mock_yfinance_ticker_empty):
    """get_history should return empty list when yfinance returns no data."""
    result = await get_history("NVDA")
    assert result == []


@pytest.mark.asyncio
async def test_get_history_api_error(mock_yfinance_ticker_error):
    """get_history should return empty list on API error."""
    result = await get_history("NVDA")
    assert result == []


@pytest.mark.asyncio
async def test_get_history_custom_params(mock_yfinance_ticker):
    """get_history should pass period and interval to yfinance."""
    await get_history("NVDA", period="6mo", interval="1wk")
    mock_yfinance_ticker.return_value.history.assert_called_with(
        period="6mo", interval="1wk"
    )


# ─── get_indicators ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_indicators_normal(mock_yfinance_ticker):
    """get_indicators should return MA, MACD, RSI values."""
    result = await get_indicators("NVDA")

    assert result["symbol"] == "NVDA"
    assert "ma5" in result
    assert "ma10" in result
    assert "ma20" in result
    assert "ma60" in result
    assert "macd" in result
    assert "macd_signal" in result
    assert "macd_histogram" in result
    assert "rsi_14" in result
    assert result["ma5"] is not None


@pytest.mark.asyncio
async def test_get_indicators_insufficient_data(mock_yfinance_ticker_empty):
    """get_indicators should return empty dict when not enough data."""
    result = await get_indicators("NVDA")
    assert result["symbol"] == "NVDA"
    assert "updated_at" in result
    assert result.get("ma5") is None


@pytest.mark.asyncio
async def test_get_indicators_api_error(mock_yfinance_ticker_error):
    """get_indicators should return partial on API error."""
    result = await get_indicators("NVDA")
    assert result["symbol"] == "NVDA"


# ─── get_batch_quotes ────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_batch_quotes(mock_yfinance_ticker):
    """get_batch_quotes should return quotes for all symbols."""
    result = await get_batch_quotes(["NVDA", "MU"])

    assert len(result) == 2
    assert result[0]["symbol"] == "NVDA"
    assert result[1]["symbol"] == "MU"


@pytest.mark.asyncio
async def test_get_batch_quotes_empty_list(mock_yfinance_ticker):
    """get_batch_quotes should return empty list for empty input."""
    result = await get_batch_quotes([])
    assert result == []


# ─── TRACKED_SYMBOLS ────────────────────────────────────────────


def test_tracked_symbols():
    """TRACKED_SYMBOLS should contain NVDA, SPCX, MU."""
    assert "NVDA" in TRACKED_SYMBOLS
    assert "SPCX" in TRACKED_SYMBOLS
    assert "MU" in TRACKED_SYMBOLS
