"""Tests for ai_service — generate_daily_report, analyze_sentiment."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.ai_service import (
    generate_daily_report,
    analyze_sentiment,
    _build_fallback_report,
)


def _make_response(json_data: dict) -> MagicMock:
    """Create a mock httpx Response with synchronous json()/raise_for_status()."""
    resp = MagicMock()
    resp.json.return_value = json_data
    resp.raise_for_status.return_value = None
    return resp


# ─── generate_daily_report ───────────────────────────────────────


@pytest.mark.asyncio
async def test_generate_daily_report_normal(mock_httpx):
    """generate_daily_report should call DeepSeek API and return content."""
    mock_httpx.post.return_value = _make_response({
        "choices": [
            {"message": {"content": "# 每日分析报告\n\n市场概况..."}}
        ]
    })

    result = await generate_daily_report(
        portfolio_summary="- NVDA: 100 shares",
        quotes_data="- NVDA: $130.50 (+1.5%)",
        news_data="- NVDA beats earnings",
    )

    assert "# 每日分析报告" in result
    mock_httpx.post.assert_called_once()


@pytest.mark.asyncio
async def test_generate_daily_report_weekly_type(mock_httpx):
    """generate_daily_report should handle weekly report type."""
    mock_httpx.post.return_value = _make_response({
        "choices": [{"message": {"content": "周报内容"}}]
    })

    result = await generate_daily_report(
        portfolio_summary="test",
        quotes_data="test",
        news_data="test",
        report_type="weekly",
    )
    assert result == "周报内容"


@pytest.mark.asyncio
async def test_generate_daily_report_no_api_key(mock_httpx):
    """generate_daily_report should return fallback when no API key."""
    with patch("app.services.ai_service.settings.deepseek_api_key", ""):
        result = await generate_daily_report(
            portfolio_summary="test",
            quotes_data="test",
            news_data="test",
        )
    assert "AI分析服务暂时不可用" in result
    assert "持仓概览" in result
    mock_httpx.post.assert_not_called()


@pytest.mark.asyncio
async def test_generate_daily_report_api_timeout(mock_httpx):
    """generate_daily_report should fall back on API timeout."""
    resp = MagicMock()
    resp.raise_for_status.side_effect = Exception("Request timeout")
    mock_httpx.post.return_value = resp

    result = await generate_daily_report(
        portfolio_summary="test",
        quotes_data="test",
        news_data="test",
    )
    assert "AI分析服务暂时不可用" in result
    assert "持仓概览" in result


@pytest.mark.asyncio
async def test_generate_daily_report_on_demand_type(mock_httpx):
    """generate_daily_report should handle on_demand report type."""
    mock_httpx.post.return_value = _make_response({
        "choices": [{"message": {"content": "即时报告"}}]
    })

    result = await generate_daily_report(
        portfolio_summary="test",
        quotes_data="test",
        news_data="test",
        report_type="on_demand",
    )
    assert result == "即时报告"


# ─── analyze_sentiment ───────────────────────────────────────────


@pytest.mark.asyncio
async def test_analyze_sentiment_positive(mock_httpx):
    """analyze_sentiment should return positive for good news."""
    mock_httpx.post.return_value = _make_response({
        "choices": [
            {"message": {"content": '{"sentiment": "positive", "score": 0.8}'}}
        ]
    })

    sentiment, score = await analyze_sentiment("NVIDIA beats earnings by 50%")
    assert sentiment == "positive"
    assert score == 0.8


@pytest.mark.asyncio
async def test_analyze_sentiment_negative(mock_httpx):
    """analyze_sentiment should return negative for bad news."""
    mock_httpx.post.return_value = _make_response({
        "choices": [
            {"message": {"content": '{"sentiment": "negative", "score": -0.7}'}}
        ]
    })

    sentiment, score = await analyze_sentiment("Company faces SEC investigation")
    assert sentiment == "negative"
    assert score == -0.7


@pytest.mark.asyncio
async def test_analyze_sentiment_neutral(mock_httpx):
    """analyze_sentiment should return neutral for mixed news."""
    mock_httpx.post.return_value = _make_response({
        "choices": [
            {"message": {"content": '{"sentiment": "neutral", "score": 0.0}'}}
        ]
    })

    sentiment, score = await analyze_sentiment("Market opens flat")
    assert sentiment == "neutral"
    assert score == 0.0


@pytest.mark.asyncio
async def test_analyze_sentiment_empty_title():
    """analyze_sentiment should return neutral for empty title."""
    sentiment, score = await analyze_sentiment("")
    assert sentiment == "neutral"
    assert score == 0.0


@pytest.mark.asyncio
async def test_analyze_sentiment_no_api_key():
    """analyze_sentiment should return neutral when API key missing."""
    with patch("app.services.ai_service.settings.deepseek_api_key", ""):
        sentiment, score = await analyze_sentiment("Some news title")
    assert sentiment == "neutral"
    assert score == 0.0


@pytest.mark.asyncio
async def test_analyze_sentiment_api_error(mock_httpx):
    """analyze_sentiment should return neutral on API error."""
    resp = MagicMock()
    resp.raise_for_status.side_effect = Exception("API error")
    mock_httpx.post.return_value = resp

    sentiment, score = await analyze_sentiment("Some news title")
    assert sentiment == "neutral"
    assert score == 0.0


@pytest.mark.asyncio
async def test_analyze_sentiment_markdown_wrapped_json(mock_httpx):
    """analyze_sentiment should strip markdown code fences from response."""
    mock_httpx.post.return_value = _make_response({
        "choices": [
            {"message": {"content": '```json\n{"sentiment": "positive", "score": 0.9}\n```'}}
        ]
    })

    sentiment, score = await analyze_sentiment("Great news!")
    assert sentiment == "positive"
    assert score == 0.9


@pytest.mark.asyncio
async def test_analyze_sentiment_clamped_score(mock_httpx):
    """analyze_sentiment should clamp score to [-1.0, 1.0]."""
    mock_httpx.post.return_value = _make_response({
        "choices": [
            {"message": {"content": '{"sentiment": "positive", "score": 2.5}'}}
        ]
    })

    sentiment, score = await analyze_sentiment("Amazing news!")
    assert sentiment == "positive"
    assert score == 1.0


# ─── _build_fallback_report ──────────────────────────────────────


def test_build_fallback_report():
    """_build_fallback_report should generate a markdown report."""
    result = _build_fallback_report(
        portfolio_summary="- NVDA: 100 shares",
        quotes_data="- NVDA: $130.50",
        news_data="- Some news",
        report_type="daily",
    )
    assert "StockGuardian" in result
    assert "每日" in result
    assert "持仓概览" in result
    assert "免责声明" in result


def test_build_fallback_report_weekly():
    """_build_fallback_report should handle weekly type."""
    result = _build_fallback_report("p", "q", "n", "weekly")
    assert "每周" in result


def test_build_fallback_report_on_demand():
    """_build_fallback_report should handle on_demand type."""
    result = _build_fallback_report("p", "q", "n", "on_demand")
    assert "即时" in result
