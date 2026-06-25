"""Celery task: generate daily AI report after US market close and push to Feishu."""

import asyncio
import logging
from datetime import datetime

from sqlalchemy import select, desc

from app.workers.celery_app import celery_app
from app.database import async_session
from app.models import Portfolio, NewsItem, AnalysisReport
from app.services.ai_service import generate_daily_report
from app.services.stock_service import get_batch_quotes
from app.services.feishu_service import send_daily_report
from app.services.report_utils import (
    build_portfolio_summary,
    build_quotes_summary,
    build_news_summary,
    detect_sentiment,
)

logger = logging.getLogger("stockguardian.worker.reporter")


@celery_app.task(name="app.workers.daily_reporter.generate_daily_report")
def generate_daily_report():
    """
    Generate daily AI analysis report after US market close.
    Scheduled at 20:15 UTC (04:15 CST next day).
    """
    async def _run():
        logger.info("Generating daily AI report...")

        async with async_session() as db:
            # Fetch portfolio
            result = await db.execute(select(Portfolio).order_by(Portfolio.symbol))
            positions = result.scalars().all()

            if not positions:
                logger.warning("No portfolio positions, skipping report")
                return None

            symbols = [p.symbol for p in positions]

            # Fetch latest quotes
            quotes = await get_batch_quotes(symbols)

            # Fetch today's news
            news_result = await db.execute(
                select(NewsItem)
                .where(NewsItem.symbol.in_(symbols))
                .order_by(desc(NewsItem.published_at))
                .limit(15)
            )
            news_items = news_result.scalars().all()

            # Build report data
            portfolio_summary = build_portfolio_summary(positions)
            quotes_data = build_quotes_summary(quotes)
            news_data = build_news_summary(news_items)

            # Generate AI report
            report_content = await generate_daily_report(
                portfolio_summary=portfolio_summary,
                quotes_data=quotes_data,
                news_data=news_data,
                report_type="daily",
            )

            if not report_content:
                logger.error("Failed to generate report content")
                return None

            # Detect sentiment
            sentiment = detect_sentiment(report_content)

            # Save to DB
            report = AnalysisReport(
                report_type="daily",
                content=report_content,
                symbols=symbols,
                sentiment=sentiment,
                generated_at=datetime.utcnow(),
            )
            db.add(report)
            await db.commit()

            # Push to Feishu
            try:
                success = await send_daily_report(report_content)
                if success:
                    logger.info("Daily report pushed to Feishu")
                else:
                    logger.warning("Feishu push failed (webhook not configured?)")
            except Exception as e:
                logger.error(f"Feishu push error: {e}")

            logger.info(f"Daily report generated ({len(report_content)} chars)")
            return report.id

    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_run())
