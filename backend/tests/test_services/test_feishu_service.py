"""Tests for feishu_service — send_markdown, send_text, send_pre_market_brief, etc."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.feishu_service import (
    send_markdown,
    send_text,
    send_pre_market_brief,
    send_daily_report,
    send_alert_message,
    _send,
    _markdown_card,
    _text_message,
)


def _make_response(json_data: dict) -> MagicMock:
    """Create a mock httpx Response with synchronous methods."""
    resp = MagicMock()
    resp.json.return_value = json_data
    resp.raise_for_status.return_value = None
    return resp


# ─── _markdown_card / _text_message ────────────────────────────


def test_markdown_card():
    """_markdown_card should build correct Feishu interactive card."""
    card = _markdown_card("Test Title", "Hello World", "green")
    assert card["msg_type"] == "interactive"
    assert card["card"]["header"]["title"]["content"] == "Test Title"
    assert card["card"]["header"]["template"] == "green"
    assert card["card"]["elements"][0]["tag"] == "markdown"
    assert card["card"]["elements"][0]["content"] == "Hello World"


def test_text_message():
    """_text_message should build correct Feishu text message."""
    msg = _text_message("Simple text")
    assert msg["msg_type"] == "text"
    assert msg["content"]["text"] == "Simple text"


# ─── _send ────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_send_success(mock_httpx):
    """_send should return True on Feishu success response."""
    mock_httpx.post.return_value = _make_response({"code": 0})
    result = await _send({"msg_type": "text", "content": {"text": "hi"}})
    assert result is True


@pytest.mark.asyncio
async def test_send_failure_code(mock_httpx):
    """_send should return False on Feishu error code."""
    mock_httpx.post.return_value = _make_response({"code": 10001, "msg": "Invalid token"})
    result = await _send({"msg_type": "text", "content": {"text": "hi"}})
    assert result is False


@pytest.mark.asyncio
async def test_send_network_error(mock_httpx):
    """_send should return False on network error."""
    resp = MagicMock()
    resp.raise_for_status.side_effect = Exception("Connection refused")
    mock_httpx.post.return_value = resp

    result = await _send({"msg_type": "text", "content": {"text": "hi"}})
    assert result is False


@pytest.mark.asyncio
async def test_send_no_webhook_url(mock_httpx):
    """_send should return False when webhook URL not configured."""
    with patch("app.services.feishu_service.settings.feishu_webhook_url", ""):
        result = await _send({"msg_type": "text", "content": {"text": "hi"}})
    assert result is False
    mock_httpx.post.assert_not_called()


# ─── send_markdown ────────────────────────────────────────────


@pytest.mark.asyncio
async def test_send_markdown_success(mock_httpx):
    """send_markdown should serialize and send properly."""
    mock_httpx.post.return_value = _make_response({"code": 0})
    result = await send_markdown("My Title", "content here", "red")
    assert result is True


# ─── send_text ────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_send_text_success(mock_httpx):
    """send_text should send a plain text message."""
    mock_httpx.post.return_value = _make_response({"code": 0})
    result = await send_text("Hello from test")
    assert result is True


# ─── send_pre_market_brief ────────────────────────────────────


@pytest.mark.asyncio
async def test_send_pre_market_brief(mock_httpx):
    """send_pre_market_brief should format a pre-market briefing table."""
    mock_httpx.post.return_value = _make_response({"code": 0})

    quotes = [
        {"symbol": "NVDA", "price": 130.50, "previous_close": 128.00, "change_pct": 1.95},
        {"symbol": "MU", "price": 85.00, "previous_close": 84.00, "change_pct": 1.19},
    ]
    result = await send_pre_market_brief(quotes)
    assert result is True

    # Verify the payload has the right shape
    call_args = mock_httpx.post.call_args
    sent_payload = call_args.kwargs.get("json") or call_args[0][1]
    card_content = sent_payload["card"]["elements"][0]["content"]
    assert "盘前简报" in card_content
    assert "NVDA" in card_content
    assert "MU" in card_content


@pytest.mark.asyncio
async def test_send_pre_market_brief_missing_data(mock_httpx):
    """send_pre_market_brief should handle missing fields gracefully."""
    mock_httpx.post.return_value = _make_response({"code": 0})

    quotes = [{"symbol": "NVDA"}]  # minimal data
    result = await send_pre_market_brief(quotes)
    assert result is True


# ─── send_daily_report ────────────────────────────────────────


@pytest.mark.asyncio
async def test_send_daily_report_bullish(mock_httpx):
    """send_daily_report should use green color for bullish content."""
    mock_httpx.post.return_value = _make_response({"code": 0})

    result = await send_daily_report("Market is bullish today!")
    assert result is True

    call_args = mock_httpx.post.call_args
    sent_payload = call_args.kwargs.get("json") or call_args[0][1]
    assert sent_payload["card"]["header"]["template"] == "green"


@pytest.mark.asyncio
async def test_send_daily_report_default_color(mock_httpx):
    """send_daily_report should use blue for non-bullish content."""
    mock_httpx.post.return_value = _make_response({"code": 0})

    result = await send_daily_report("Market outlook: cautious")
    assert result is True

    call_args = mock_httpx.post.call_args
    sent_payload = call_args.kwargs.get("json") or call_args[0][1]
    assert sent_payload["card"]["header"]["template"] == "blue"


# ─── send_alert_message ───────────────────────────────────────


@pytest.mark.asyncio
async def test_send_alert_message_price_up(mock_httpx):
    """send_alert_message should format price_up alerts correctly."""
    mock_httpx.post.return_value = _make_response({"code": 0})

    result = await send_alert_message("NVDA", "Price hit $150!", "price_up")
    assert result is True

    call_args = mock_httpx.post.call_args
    sent_payload = call_args.kwargs.get("json") or call_args[0][1]
    assert "🚀" in sent_payload["card"]["header"]["title"]["content"]
    assert sent_payload["card"]["header"]["template"] == "red"


@pytest.mark.asyncio
async def test_send_alert_message_price_down(mock_httpx):
    """send_alert_message should format price_down alerts correctly."""
    mock_httpx.post.return_value = _make_response({"code": 0})

    await send_alert_message("MU", "Falling!", "price_down")
    call_args = mock_httpx.post.call_args
    sent_payload = call_args.kwargs.get("json") or call_args[0][1]
    assert "📉" in sent_payload["card"]["header"]["title"]["content"]


@pytest.mark.asyncio
async def test_send_alert_message_unknown_type(mock_httpx):
    """send_alert_message should use default emoji for unknown types."""
    mock_httpx.post.return_value = _make_response({"code": 0})

    await send_alert_message("NVDA", "Test", "unknown")
    call_args = mock_httpx.post.call_args
    sent_payload = call_args.kwargs.get("json") or call_args[0][1]
    assert "⚠️" in sent_payload["card"]["header"]["title"]["content"]
