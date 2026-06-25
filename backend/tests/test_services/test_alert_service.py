"""Tests for alert_service — check_alerts, check_price_spikes."""

from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.models import Alert
from app.services.alert_service import check_alerts, check_price_spikes


# ─── Helpers ───────────────────────────────────────────────────


def _make_alert(symbol="NVDA", alert_type="price_up", threshold=150.0,
                direction="above", triggered=False):
    """Create an Alert model instance for testing."""
    return Alert(
        id=1,
        symbol=symbol,
        type=alert_type,
        threshold=threshold,
        direction=direction,
        triggered=triggered,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )


# ─── check_alerts ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_check_alerts_triggers_price_up(async_session):
    """Alert should trigger when price rises above threshold."""
    alert = _make_alert(threshold=150.0)
    async_session.add(alert)
    await async_session.flush()

    with patch("app.services.alert_service.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{"symbol": "NVDA", "price": 155.00}]
        with patch("app.services.alert_service.send_alert_message") as mock_send:
            mock_send.return_value = True
            triggered = await check_alerts(async_session)

    assert len(triggered) == 1
    assert triggered[0]["symbol"] == "NVDA"
    assert triggered[0]["type"] == "price_up"
    assert triggered[0]["price"] == 155.00


@pytest.mark.asyncio
async def test_check_alerts_does_not_trigger_below(async_session):
    """Alert should NOT trigger when price below threshold."""
    alert = _make_alert(threshold=150.0)
    async_session.add(alert)
    await async_session.flush()

    with patch("app.services.alert_service.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{"symbol": "NVDA", "price": 140.00}]
        triggered = await check_alerts(async_session)

    assert len(triggered) == 0


@pytest.mark.asyncio
async def test_check_alerts_price_down_triggers(async_session):
    """price_down alert should trigger when price falls below threshold."""
    alert = _make_alert(alert_type="price_down", threshold=100.0, direction="below")
    async_session.add(alert)
    await async_session.flush()

    with patch("app.services.alert_service.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{"symbol": "NVDA", "price": 95.00}]
        with patch("app.services.alert_service.send_alert_message") as mock_send:
            mock_send.return_value = True
            triggered = await check_alerts(async_session)

    assert len(triggered) == 1


@pytest.mark.asyncio
async def test_check_alerts_volume_spike_triggers(async_session):
    """volume_spike alert should trigger when volume exceeds threshold."""
    alert = _make_alert(alert_type="volume_spike", threshold=50000000, direction=None)
    async_session.add(alert)
    await async_session.flush()

    with patch("app.services.alert_service.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{"symbol": "NVDA", "price": 130.0, "volume": 60000000}]
        with patch("app.services.alert_service.send_alert_message") as mock_send:
            mock_send.return_value = True
            triggered = await check_alerts(async_session)

    assert len(triggered) == 1


@pytest.mark.asyncio
async def test_check_alerts_no_price_skip(async_session):
    """Alert should be skipped when yfinance returns no price."""
    alert = _make_alert()
    async_session.add(alert)
    await async_session.flush()

    with patch("app.services.alert_service.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{"symbol": "NVDA", "price": None}]
        triggered = await check_alerts(async_session)

    assert len(triggered) == 0


@pytest.mark.asyncio
async def test_check_alerts_already_triggered_skip(async_session):
    """Already-triggered alerts should be skipped."""
    alert = _make_alert(triggered=True)
    async_session.add(alert)
    await async_session.flush()

    with patch("app.services.alert_service.get_batch_quotes") as mock_quote:
        mock_quote.return_value = [{"symbol": "NVDA", "price": 200.0}]
        triggered = await check_alerts(async_session)

    assert len(triggered) == 0


@pytest.mark.asyncio
async def test_check_alerts_multiple_alerts(async_session):
    """Check_alerts should evaluate multiple alerts independently."""
    a1 = _make_alert(threshold=150.0)
    a1.id = 1
    a2 = Alert(id=2, symbol="MU", type="price_down", threshold=80.0,
               direction="below", triggered=False,
               created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    async_session.add_all([a1, a2])
    await async_session.flush()

    with patch("app.services.alert_service.get_batch_quotes") as mock_quote:
        async def q(symbols):
            data = {"NVDA": {"symbol": "NVDA", "price": 155.0},
                    "MU": {"symbol": "MU", "price": 75.0}}
            return [data[s] for s in symbols]
        mock_quote.side_effect = q
        with patch("app.services.alert_service.send_alert_message") as mock_send:
            mock_send.return_value = True
            triggered = await check_alerts(async_session)

    assert len(triggered) == 2


# ─── check_price_spikes ───────────────────────────────────────


@pytest.mark.asyncio
async def test_check_price_spikes_positive():
    """Should detect when price jumps +5%."""
    result = await check_price_spikes("NVDA", 105.0, 100.0)
    assert result is not None
    assert "大涨" in result
    assert "NVDA" in result
    assert "+5.00%" in result


@pytest.mark.asyncio
async def test_check_price_spikes_negative():
    """Should detect when price drops -5%."""
    result = await check_price_spikes("NVDA", 95.0, 100.0)
    assert result is not None
    assert "大跌" in result


@pytest.mark.asyncio
async def test_check_price_spikes_no_prev_price():
    """Should return None when no previous price."""
    result = await check_price_spikes("NVDA", 105.0, None)
    assert result is None


@pytest.mark.asyncio
async def test_check_price_spikes_zero_prev_price():
    """Should return None when previous price is zero."""
    result = await check_price_spikes("NVDA", 105.0, 0)
    assert result is None


@pytest.mark.asyncio
async def test_check_price_spikes_below_threshold():
    """Should return None when change is less than 5%."""
    result = await check_price_spikes("NVDA", 103.0, 100.0)
    assert result is None


@pytest.mark.asyncio
async def test_check_price_spikes_exactly_five_percent():
    """Should detect exactly 5% change."""
    result = await check_price_spikes("NVDA", 105.0, 100.0)
    assert result is not None
