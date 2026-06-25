"""Feishu (Lark) webhook push service for reports, alerts, and briefs."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def _markdown_card(title: str, content: str, color: str = "blue") -> dict:
    """Build a Feishu interactive card with markdown."""
    return {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {"tag": "plain_text", "content": title},
                "template": color,
            },
            "elements": [
                {
                    "tag": "markdown",
                    "content": content,
                }
            ],
        },
    }


def _text_message(content: str) -> dict:
    """Build a simple Feishu text message."""
    return {
        "msg_type": "text",
        "content": {"text": content},
    }


async def _send(payload: dict) -> bool:
    """Send payload to Feishu webhook."""
    if not settings.feishu_webhook_url:
        logger.debug("Feishu webhook not configured, skip sending")
        return False

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(
                settings.feishu_webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
            )
            data = resp.json()
            if data.get("code") == 0:
                logger.info("Feishu message sent successfully")
                return True
            else:
                logger.error(f"Feishu send failed: {data}")
                return False
    except Exception as e:
        logger.error(f"Feishu send error: {e}")
        return False


async def send_markdown(title: str, content: str, color: str = "blue") -> bool:
    """Send a markdown card message to Feishu."""
    payload = _markdown_card(title, content, color)
    return await _send(payload)


async def send_text(content: str) -> bool:
    """Send a plain text message to Feishu."""
    payload = _text_message(content)
    return await _send(payload)


async def send_pre_market_brief(quotes: list[dict]) -> bool:
    """Send pre-market briefing (called ~21:00 CST before US open)."""
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"## 📋 今日盘前简报",
        f"",
        f"**时间**：{now}",
        f"**市场状态**：美股盘前",
        f"",
        f"### 持仓预报价",
        f"",
        "| 股票 | 盘前价 | 昨收 | 涨跌 |",
        "|------|--------|------|------|",
    ]

    for q in quotes:
        sym = q.get("symbol", "?")
        price = q.get("price") or "N/A"
        prev = q.get("previous_close") or "N/A"
        change = q.get("change_pct")
        chg_str = f"{change:+.2f}%" if change is not None else "-"
        lines.append(f"| {sym} | ${price} | ${prev} | {chg_str} |")

    lines.extend([
        "",
        "---",
        "> 💡 美股即将开盘，请关注市场动态。",
    ])

    return await send_markdown("📋 盘前简报", "\n".join(lines), "blue")


async def send_daily_report(report_content: str) -> bool:
    """Send daily closing report (called ~04:15 CST after US close)."""
    return await send_markdown(
        "📊 今日持仓日报",
        report_content,
        "green" if "bullish" in report_content.lower() else "blue",
    )


async def send_alert_message(symbol: str, message: str, alert_type: str) -> bool:
    """Send an alert notification to Feishu."""
    emoji = {"price_up": "🚀", "price_down": "📉", "volume_spike": "📊", "news": "🔴"}.get(
        alert_type, "⚠️"
    )
    title = f"{emoji} 告警：{symbol}"
    return await send_markdown(title, message, "red")
