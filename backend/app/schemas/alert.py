"""Pydantic schemas for alert rules."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AlertCreate(BaseModel):
    """Create an alert rule."""
    symbol: str = Field(..., min_length=1, max_length=10)
    type: str = Field(..., pattern=r"^(price_up|price_down|volume_spike|news)$",
                      description="price_up | price_down | volume_spike | news")
    threshold: Optional[float] = Field(None, description="Trigger threshold value")
    direction: Optional[str] = Field(None, pattern=r"^(above|below)$",
                                     description="above | below")


class AlertResponse(BaseModel):
    """Alert rule response."""
    id: int
    symbol: str
    type: str
    threshold: Optional[float] = None
    direction: Optional[str] = None
    triggered: bool = False
    triggered_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
