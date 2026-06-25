"""Alert checking service — evaluates alert rules against live prices."""

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alert
from app.services.stock_service import get_batch_quotes
from app.services.feishu_service import send_alert_message

logger = logging.getLogger(__name__)


async def check_alerts(db: AsyncSession) -> list[dict]:
    """
    Evaluate all active (non-triggered) alerts against current prices.
    Returns list of triggered alert dicts.
    """
    stmt = select(Alert).where(Alert.triggered == False)
    result = await db.execute(stmt)
    alerts = result.scalars().all()

    # Batch-fetch all unique symbols at once
    unique_symbols = list({a.symbol for a in alerts})
    quotes_map = {}
    if unique_symbols:
        batch_quotes = await get_batch_quotes(unique_symbols)
        quotes_map = {q["symbol"]: q for q in batch_quotes}

    triggered = []
    for alert in alerts:
        quote = quotes_map.get(alert.symbol, {})
        price = quote.get("price")
        if price is None:
            continue

        should_trigger = False
        trigger_msg = ""

        if alert.type == "price_up" and alert.direction == "above" and alert.threshold:
            if price >= alert.threshold:
                should_trigger = True
                trigger_msg = f"🚀 **{alert.symbol}** 价格突破 ${alert.threshold:,.2f}！当前: ${price:,.2f}"

        elif alert.type == "price_down" and alert.direction == "below" and alert.threshold:
            if price <= alert.threshold:
                should_trigger = True
                trigger_msg = f"📉 **{alert.symbol}** 价格跌破 ${alert.threshold:,.2f}！当前: ${price:,.2f}"

        elif alert.type == "volume_spike" and alert.threshold:
            volume = quote.get("volume", 0)
            if volume and volume >= alert.threshold:
                should_trigger = True
                trigger_msg = f"📊 **{alert.symbol}** 成交量异常放大: {volume:,}"

        if should_trigger:
            await db.execute(
                update(Alert)
                .where(Alert.id == alert.id)
                .values(triggered=True, triggered_at=datetime.utcnow())
            )
            await db.commit()

            # Push to Feishu
            try:
                await send_alert_message(alert.symbol, trigger_msg, alert.type)
            except Exception as e:
                logger.error(f"Failed to send alert to Feishu: {e}")

            triggered.append({
                "id": alert.id,
                "symbol": alert.symbol,
                "type": alert.type,
                "message": trigger_msg,
                "price": price,
            })

    return triggered


async def check_price_spikes(
    symbol: str,
    current_price: float,
    prev_price: Optional[float] = None,
) -> Optional[str]:
    """Check if a stock has an unusual price movement (±5%). Return alert message or None."""
    if prev_price is None or prev_price == 0:
        return None

    change_pct = ((current_price - prev_price) / prev_price) * 100

    if abs(change_pct) >= 5:
        direction = "📈 大涨" if change_pct > 0 else "📉 大跌"
        return (
            f"⚠️ **异常波动告警**\n\n"
            f"{direction}：**{symbol}**\n"
            f"当前价格：${current_price:,.2f}\n"
            f"日内涨跌：{change_pct:+.2f}%\n"
            f"上一价格：${prev_price:,.2f}"
        )

    return None
