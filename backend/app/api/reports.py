"""Analysis report API endpoints."""

import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import AnalysisReport, Portfolio, NewsItem
from app.schemas.report import GenerateReportRequest, ReportResponse, ReportListResponse
from app.services.ai_service import generate_daily_report
from app.services.stock_service import get_batch_quotes
from app.services.feishu_service import send_daily_report
from app.services.report_utils import (
    build_portfolio_summary,
    build_quotes_summary,
    build_news_summary,
    detect_sentiment,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/latest", response_model=ReportResponse)
async def get_latest_report(db: AsyncSession = Depends(get_db)):
    """Get the most recent analysis report."""
    stmt = select(AnalysisReport).order_by(desc(AnalysisReport.generated_at)).limit(1)
    result = await db.execute(stmt)
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(status_code=404, detail="No reports found. Try POST /api/reports/generate first.")

    return ReportResponse.model_validate(report)


@router.get("", response_model=ReportListResponse)
async def list_reports(
    limit: int = Query(default=7, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """List recent analysis reports."""
    stmt = select(AnalysisReport).order_by(desc(AnalysisReport.generated_at)).limit(limit)
    result = await db.execute(stmt)
    reports = result.scalars().all()

    return ReportListResponse(
        total=len(reports),
        items=[ReportResponse.model_validate(r) for r in reports],
    )


@router.post("/generate", response_model=ReportResponse, status_code=201)
async def generate_report(
    payload: GenerateReportRequest = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Generate an AI-powered analysis report.
    Aggregates portfolio data, quotes, and news into a comprehensive report.
    """
    # Fetch portfolio
    portfolio_result = await db.execute(select(Portfolio).order_by(Portfolio.symbol))
    positions = portfolio_result.scalars().all()

    if not positions:
        raise HTTPException(status_code=400, detail="Portfolio is empty. Add positions first.")

    symbols = [p.symbol for p in positions]

    # Fetch live quotes
    quotes = await get_batch_quotes(symbols)

    # Fetch recent news from DB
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

    report_type = payload.report_type if payload else "on_demand"

    # Generate report
    report_content = await generate_daily_report(
        portfolio_summary=portfolio_summary,
        quotes_data=quotes_data,
        news_data=news_data,
        report_type=report_type,
    )

    # Detect sentiment
    sentiment = detect_sentiment(report_content)

    # Save report
    report = AnalysisReport(
        report_type=report_type,
        content=report_content,
        symbols=symbols,
        sentiment=sentiment,
        generated_at=datetime.utcnow(),
    )
    db.add(report)
    await db.flush()
    await db.refresh(report)

    return ReportResponse.model_validate(report)
