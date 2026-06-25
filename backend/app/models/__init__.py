import datetime
from sqlalchemy import String, Numeric, Boolean, DateTime, Text, BigInteger, Index, ARRAY
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional
from app.database import Base

class Portfolio(Base):
    __tablename__ = "portfolios"

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(100))
    quantity: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    avg_cost: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)


class StockPrice(Base):
    __tablename__ = "stock_prices"
    __table_args__ = (Index("idx_symbol_time", "symbol", "recorded_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(10), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False)
    open: Mapped[Optional[float]] = mapped_column(Numeric(12, 4))
    high: Mapped[Optional[float]] = mapped_column(Numeric(12, 4))
    low: Mapped[Optional[float]] = mapped_column(Numeric(12, 4))
    close: Mapped[Optional[float]] = mapped_column(Numeric(12, 4))
    volume: Mapped[Optional[int]] = mapped_column(BigInteger)
    change_pct: Mapped[Optional[float]] = mapped_column(Numeric(8, 4))
    recorded_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)


class NewsItem(Base):
    __tablename__ = "news_items"
    __table_args__ = (
        Index("idx_news_symbol_time", "symbol", "published_at"),
        Index("idx_news_url", "url"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[Optional[str]] = mapped_column(String(10))
    title: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    url: Mapped[Optional[str]] = mapped_column(String(500))
    source: Mapped[Optional[str]] = mapped_column(String(100))
    sentiment: Mapped[Optional[str]] = mapped_column(String(10))
    sentiment_score: Mapped[Optional[float]] = mapped_column(Numeric(5, 4))
    published_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)


class Alert(Base):
    __tablename__ = "alerts"
    __table_args__ = (Index("idx_alert_active", "triggered", "symbol"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(10), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    threshold: Mapped[Optional[float]] = mapped_column(Numeric(12, 4))
    direction: Mapped[Optional[str]] = mapped_column(String(10))
    triggered: Mapped[bool] = mapped_column(Boolean, default=False)
    triggered_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)


class AnalysisReport(Base):
    __tablename__ = "analysis_reports"
    __table_args__ = (Index("idx_report_time", "generated_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    report_type: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    symbols: Mapped[list] = mapped_column(ARRAY(String(50)), nullable=False)
    sentiment: Mapped[Optional[str]] = mapped_column(String(20))
    generated_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
