"""Portfolio management API endpoints."""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Portfolio, StockPrice
from app.schemas.portfolio import (
    PortfolioCreate,
    PortfolioUpdate,
    PortfolioResponse,
    PortfolioSummary,
)
from app.services.stock_service import get_quote, get_batch_quotes

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/portfolio", tags=["Portfolio"])


@router.get("", response_model=list[PortfolioResponse])
async def list_portfolio(db: AsyncSession = Depends(get_db)):
    """Get all portfolio positions with real-time P&L."""
    stmt = select(Portfolio).order_by(Portfolio.symbol)
    result = await db.execute(stmt)
    positions = result.scalars().all()

    return await _enrich_positions(positions)


@router.post("", response_model=PortfolioResponse, status_code=201)
async def create_portfolio(payload: PortfolioCreate, db: AsyncSession = Depends(get_db)):
    """Add a new position to portfolio."""
    # Check duplicate
    existing = await db.execute(
        select(Portfolio).where(Portfolio.symbol == payload.symbol.upper())
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail=f"{payload.symbol.upper()} already in portfolio")

    position = Portfolio(
        symbol=payload.symbol.upper(),
        name=payload.name,
        quantity=payload.quantity,
        avg_cost=payload.avg_cost,
        currency=payload.currency or "USD",
    )
    db.add(position)
    await db.flush()
    await db.refresh(position)

    enriched = await _enrich_positions([position])
    return enriched[0]


@router.put("/{position_id}", response_model=PortfolioResponse)
async def update_portfolio(
    position_id: int,
    payload: PortfolioUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a portfolio position."""
    result = await db.execute(select(Portfolio).where(Portfolio.id == position_id))
    position = result.scalar_one_or_none()
    if not position:
        raise HTTPException(status_code=404, detail="Position not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if key == "symbol" and value:
            value = value.upper()
        setattr(position, key, value)

    position.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(position)

    enriched = await _enrich_positions([position])
    return enriched[0]


@router.delete("/{position_id}", status_code=204)
async def delete_portfolio(position_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a position from portfolio."""
    result = await db.execute(select(Portfolio).where(Portfolio.id == position_id))
    position = result.scalar_one_or_none()
    if not position:
        raise HTTPException(status_code=404, detail="Position not found")

    await db.delete(position)
    return None


@router.get("/summary", response_model=PortfolioSummary)
async def portfolio_summary(db: AsyncSession = Depends(get_db)):
    """Get portfolio summary with totals, P&L, and concentration."""
    stmt = select(Portfolio).order_by(Portfolio.symbol)
    result = await db.execute(stmt)
    positions = result.scalars().all()

    enriched = await _enrich_positions(positions)

    total_cost = sum(p.total_cost or 0 for p in enriched)
    total_market = sum(p.market_value or 0 for p in enriched)
    total_pnl = total_market - total_cost
    total_pnl_pct = round((total_pnl / total_cost) * 100, 2) if total_cost > 0 else 0.0

    return PortfolioSummary(
        total_cost=round(total_cost, 2),
        total_market_value=round(total_market, 2),
        total_pnl=round(total_pnl, 2),
        total_pnl_pct=total_pnl_pct,
        position_count=len(enriched),
        positions=enriched,
    )


async def _enrich_positions(positions: list[Portfolio]) -> list[PortfolioResponse]:
    """Attach real-time price and P&L to portfolio positions."""
    symbols = [pos.symbol for pos in positions]
    quotes_map = {}
    if symbols:
        batch_quotes = await get_batch_quotes(symbols)
        quotes_map = {q["symbol"]: q for q in batch_quotes}

    results = []
    for pos in positions:
        quote = quotes_map.get(pos.symbol, {})
        current_price = quote.get("price")
        change_pct = quote.get("change_pct")
        total_cost = round(float(pos.quantity) * float(pos.avg_cost), 2)

        market_value = None
        pnl = None
        pnl_pct = None

        if current_price:
            market_value = round(float(pos.quantity) * current_price, 2)
            pnl = round(market_value - total_cost, 2)
            pnl_pct = round((pnl / total_cost) * 100, 2) if total_cost > 0 else None

        results.append(PortfolioResponse(
            id=pos.id,
            symbol=pos.symbol,
            name=pos.name,
            quantity=float(pos.quantity),
            avg_cost=float(pos.avg_cost),
            currency=pos.currency or "USD",
            current_price=current_price,
            market_value=market_value,
            total_cost=total_cost,
            pnl=pnl,
            pnl_pct=pnl_pct,
            change_pct=change_pct,
            created_at=pos.created_at,
            updated_at=pos.updated_at,
        ))
    return results
