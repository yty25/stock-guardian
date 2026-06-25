"""Celery task: fetch market quotes every minute and persist to DB."""

import asyncio
import logging
from datetime import datetime

from app.workers.celery_app import celery_app
from app.services.stock_service import get_batch_quotes, TRACKED_SYMBOLS
from app.models import StockPrice
from app.database import async_session

logger = logging.getLogger("stockguardian.worker.market")


async def _persist_quotes(quotes: list[dict]):
    """Save fetched quotes to stock_prices table."""
    async with async_session() as session:
        for q in quotes:
            price = q.get("price")
            if price is None:
                continue

            record = StockPrice(
                symbol=q["symbol"],
                price=price,
                open=q.get("open"),
                high=q.get("high"),
                low=q.get("low"),
                close=q.get("price"),  # current price as close
                volume=q.get("volume"),
                change_pct=q.get("change_pct"),
                recorded_at=datetime.utcnow(),
            )
            session.add(record)
        await session.commit()

    logger.info(f"Persisted {len(quotes)} quotes to DB")


@celery_app.task(name="app.workers.market_monitor.fetch_market_quotes")
def fetch_market_quotes():
    """Fetch quotes for all tracked symbols and persist to DB."""
    async def _run():
        logger.debug("Fetching market quotes...")
        quotes = await get_batch_quotes(TRACKED_SYMBOLS)
        await _persist_quotes(quotes)
        return len(quotes)

    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_run())


@celery_app.task(name="app.workers.market_monitor.check_alert_rules")
def check_alert_rules():
    """Evaluate all active alert rules against current prices."""
    async def _run():
        from app.services.alert_service import check_alerts
        async with async_session() as db:
            triggered = await check_alerts(db)
            if triggered:
                logger.info(f"Triggered {len(triggered)} alerts")
            return len(triggered)

    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_run())
