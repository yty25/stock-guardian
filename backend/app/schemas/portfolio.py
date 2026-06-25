"""Pydantic schemas for portfolio CRUD and responses."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class PortfolioCreate(BaseModel):
    """Create a new portfolio position."""
    symbol: str = Field(..., min_length=1, max_length=10, description="Stock ticker, e.g. NVDA")
    name: Optional[str] = Field(None, max_length=100, description="Company name")
    quantity: float = Field(..., gt=0, description="Number of shares")
    avg_cost: float = Field(..., gt=0, description="Average cost per share")
    currency: str = Field(default="USD", max_length=3)


class PortfolioUpdate(BaseModel):
    """Update an existing portfolio position."""
    name: Optional[str] = Field(None, max_length=100)
    quantity: Optional[float] = Field(None, gt=0)
    avg_cost: Optional[float] = Field(None, gt=0)
    currency: Optional[str] = None


class PortfolioResponse(BaseModel):
    """Full portfolio response with real-time P&L."""
    id: int
    symbol: str
    name: Optional[str] = None
    quantity: float
    avg_cost: float
    currency: str = "USD"
    current_price: Optional[float] = None
    market_value: Optional[float] = None
    total_cost: Optional[float] = None
    pnl: Optional[float] = None          # Profit/Loss in USD
    pnl_pct: Optional[float] = None      # Profit/Loss percentage
    change_pct: Optional[float] = None   # Day change %
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PortfolioSummary(BaseModel):
    """Portfolio summary with totals."""
    total_cost: float = 0.0
    total_market_value: float = 0.0
    total_pnl: float = 0.0
    total_pnl_pct: float = 0.0
    position_count: int = 0
    positions: list[PortfolioResponse] = []
