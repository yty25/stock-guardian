"""StockGuardian — FastAPI application entry point."""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("stockguardian")

# --- Lifespan ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown: initialize DB on startup."""
    logger.info("🚀 StockGuardian starting up...")
    try:
        await init_db()
        logger.info("✓ Database tables initialized")
    except Exception as e:
        logger.error(f"✗ Database init failed: {e}")

    # Start background price broadcast task
    broadcast_task = asyncio.create_task(_market_broadcast_loop())
    logger.info("✓ Market broadcast loop started")

    yield  # Application runs here

    # Shutdown
    broadcast_task.cancel()
    try:
        await broadcast_task
    except asyncio.CancelledError:
        pass
    logger.info("🛑 StockGuardian shutting down...")


# --- App ---
app = FastAPI(
    title="StockGuardian",
    description="美股实时监控与AI分析系统 — NVDA / SPCX / MU",
    version="1.0.0",
    lifespan=lifespan,
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- REST API Routes ---
from app.api.portfolio import router as portfolio_router
from app.api.stocks import router as stocks_router
from app.api.news import router as news_router
from app.api.alerts import router as alerts_router
from app.api.reports import router as reports_router

app.include_router(portfolio_router)
app.include_router(stocks_router)
app.include_router(news_router)
app.include_router(alerts_router)
app.include_router(reports_router)

# --- WebSocket ---
# Track connected clients
market_clients: set[WebSocket] = set()
alert_clients: set[WebSocket] = set()


@app.websocket("/ws/market")
async def websocket_market(ws: WebSocket):
    """Real-time market data WebSocket."""
    await ws.accept()
    market_clients.add(ws)
    logger.info(f"Market WS client connected ({len(market_clients)} total)")

    try:
        while True:
            # Keep connection alive; clients receive broadcast from _market_broadcast_loop
            await ws.receive_text()
    except WebSocketDisconnect:
        market_clients.discard(ws)
        logger.info(f"Market WS client disconnected ({len(market_clients)} total)")
    except Exception as e:
        market_clients.discard(ws)
        logger.warning(f"Market WS error: {e}")


@app.websocket("/ws/alerts")
async def websocket_alerts(ws: WebSocket):
    """Real-time alert push WebSocket."""
    await ws.accept()
    alert_clients.add(ws)
    logger.info(f"Alert WS client connected ({len(alert_clients)} total)")

    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        alert_clients.discard(ws)
        logger.info(f"Alert WS client disconnected ({len(alert_clients)} total)")
    except Exception as e:
        alert_clients.discard(ws)
        logger.warning(f"Alert WS error: {e}")


async def _broadcast_to_clients(clients: set[WebSocket], data: dict):
    """Send JSON to all WebSocket clients, cleanup disconnected ones."""
    disconnected = set()
    for client in clients:
        try:
            await client.send_json(data)
        except Exception:
            disconnected.add(client)
    clients.difference_update(disconnected)


async def broadcast_market_update(data: dict):
    """Push market update to all connected WS clients."""
    await _broadcast_to_clients(market_clients, data)


async def broadcast_alert(data: dict):
    """Push alert to all connected WS clients."""
    await _broadcast_to_clients(alert_clients, data)


async def _market_broadcast_loop():
    """Background loop: fetch quotes every 30s and broadcast to WS clients."""
    from app.services.stock_service import get_batch_quotes
    TRACKED = ["NVDA", "SPCX", "MU"]

    while True:
        try:
            if market_clients:
                quotes = await get_batch_quotes(TRACKED)
                payload = {
                    "type": "market_update",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": quotes,
                }
                await broadcast_market_update(payload)
        except Exception as e:
            logger.error(f"Market broadcast error: {e}")

        await asyncio.sleep(30)


# --- Health Check ---
@app.get("/health")
async def health():
    return {"status": "ok", "service": "StockGuardian", "version": "1.0.0"}
