"""Celery task: fetch news every 15 minutes and persist to DB."""

import asyncio
import logging

from app.workers.celery_app import celery_app
from app.services.news_service import get_news, save_news_to_db
from app.services.stock_service import TRACKED_SYMBOLS

logger = logging.getLogger("stockguardian.worker.news")


@celery_app.task(name="app.workers.news_fetcher.fetch_news")
def fetch_news():
    """Fetch latest news for all tracked symbols and persist to DB."""
    async def _run():
        logger.info("Fetching latest news...")

        # Fetch news for all tracked symbols
        news_items = await get_news(
            symbols=list(TRACKED_SYMBOLS),
            limit=30,
        )

        if news_items:
            await save_news_to_db(news_items)
            logger.info(f"Saved {len(news_items)} news items to DB")
        else:
            logger.warning("No news items fetched")

        return len(news_items)

    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_run())
