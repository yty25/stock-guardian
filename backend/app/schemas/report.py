"""Pydantic schemas for AI analysis reports."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class GenerateReportRequest(BaseModel):
    """Request to generate a new report."""
    report_type: str = Field(default="on_demand",
                             pattern=r"^(daily|weekly|on_demand)$")


class ReportResponse(BaseModel):
    """Analysis report response."""
    id: int
    report_type: str
    content: str
    symbols: list[str]
    sentiment: Optional[str] = None    # bullish / bearish / neutral
    generated_at: datetime

    class Config:
        from_attributes = True


class ReportListResponse(BaseModel):
    """List of reports."""
    total: int
    items: list[ReportResponse]
