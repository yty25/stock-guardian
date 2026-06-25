"""Celery app configuration with Redis broker.

Beat schedule:
- Every 1 min: fetch market quotes for all tracked symbols
- Every 15 min: fetch latest news
- Market close (~04:15 CST / 20:15 UTC): generate & push daily report
"""

from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "stockguardian",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.workers.market_monitor",
        "app.workers.news_fetcher",
        "app.workers.daily_reporter",
    ],
)

# Celery config
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_annotations={
        "app.workers.market_monitor.fetch_market_quotes": {"rate_limit": "60/m"},
    },
)

# Periodic beat schedule
celery_app.conf.beat_schedule = {
    "fetch-market-quotes-every-minute": {
        "task": "app.workers.market_monitor.fetch_market_quotes",
        "schedule": 60.0,  # Every 60 seconds
        "options": {"expires": 55},
    },
    "fetch-news-every-15min": {
        "task": "app.workers.news_fetcher.fetch_news",
        "schedule": 900.0,  # Every 15 minutes
        "options": {"expires": 840},
    },
    "generate-daily-report": {
        "task": "app.workers.daily_reporter.generate_daily_report",
        "schedule": crontab(hour=20, minute=15),  # 20:15 UTC = 04:15 CST (next day)
    },
    "check-alerts-every-2min": {
        "task": "app.workers.market_monitor.check_alert_rules",
        "schedule": 120.0,  # Every 2 minutes
        "options": {"expires": 110},
    },
}
