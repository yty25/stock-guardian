"""Pytest configuration, fixtures and mocks for StockGuardian tests."""

import os
import sys
import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text, ARRAY
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.ext.compiler import compiles

# Ensure backend/app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# ─── SQLite ARRAY compatibility ─────────────────────────────────
# SQLite doesn't support PostgreSQL ARRAY — compile to JSON instead.


@compiles(ARRAY, "sqlite")
def _compile_array_sqlite(element, compiler, **kw):
    """Compile ARRAY type to JSON for SQLite compatibility."""
    return "JSON"


# Override DATABASE_URL for tests BEFORE importing app modules
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["DATABASE_URL_SYNC"] = "sqlite:///:memory:"
os.environ["DEEPSEEK_API_KEY"] = "test-deepseek-key"
os.environ["FINNHUB_API_KEY"] = "test-finnhub-key"
os.environ["FEISHU_WEBHOOK_URL"] = "https://hooks.feishu.cn/test-webhook"


@pytest.fixture(scope="session")
def event_loop():
    """Create a session-scoped event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def async_engine():
    """Create an async SQLite in-memory engine for testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    from app.database import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Enable foreign keys for SQLite
        await conn.execute(text("PRAGMA foreign_keys=ON"))

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def async_session(async_engine):
    """Create a new async DB session for each test."""
    session_factory = async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def db_session(async_session):
    """Alias for async_session — used by API tests via dependency override."""
    yield async_session


@pytest_asyncio.fixture(scope="function")
async def client(async_session, async_engine):
    """Create an async httpx client pointed at the FastAPI app with test DB."""
    from app.main import app
    from app.database import get_db

    async def override_get_db():
        yield async_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


# ─── Sample Data Fixtures ──────────────────────────────────────


@pytest.fixture
def sample_portfolio_create_payload():
    """Sample Create payload for a portfolio position."""
    return {
        "symbol": "NVDA",
        "name": "NVIDIA Corp",
        "quantity": 100,
        "avg_cost": 120.50,
        "currency": "USD",
    }


@pytest.fixture
def sample_portfolio_update_payload():
    """Sample Update payload."""
    return {"quantity": 200, "avg_cost": 125.00}


@pytest.fixture
def sample_alert_create_payload():
    """Sample alert creation payload."""
    return {
        "symbol": "NVDA",
        "type": "price_up",
        "threshold": 150.0,
        "direction": "above",
    }


# ─── Mock Fixtures ─────────────────────────────────────────────


@pytest.fixture
def mock_yfinance_ticker():
    """Mock yfinance.Ticker with realistic return data."""
    with patch("yfinance.Ticker") as mock_ticker:
        ticker_instance = MagicMock()
        ticker_instance.info = {
            "symbol": "NVDA",
            "currentPrice": 130.50,
            "regularMarketPrice": 130.50,
            "previousClose": 128.00,
            "open": 129.00,
            "dayHigh": 131.00,
            "dayLow": 128.50,
            "volume": 45000000,
        }
        ticker_instance.fast_info = {
            "lastPrice": 130.50,
            "regularMarketPrice": 130.50,
            "open": 129.00,
            "dayHigh": 131.00,
            "dayLow": 128.50,
        }

        # Mock history (DataFrame)
        import pandas as pd
        idx = pd.date_range("2024-01-01", periods=60, freq="B")
        df = pd.DataFrame({
            "Open": [100 + i * 0.5 for i in range(60)],
            "High": [102 + i * 0.5 for i in range(60)],
            "Low": [98 + i * 0.5 for i in range(60)],
            "Close": [101 + i * 0.5 for i in range(60)],
            "Volume": [10000000 for _ in range(60)],
        }, index=idx)
        ticker_instance.history.return_value = df
        mock_ticker.return_value = ticker_instance
        yield mock_ticker


@pytest.fixture
def mock_yfinance_ticker_empty():
    """Mock yfinance.Ticker that returns empty/no data."""
    with patch("yfinance.Ticker") as mock_ticker:
        ticker_instance = MagicMock()
        ticker_instance.info = {}
        ticker_instance.fast_info = {}
        import pandas as pd
        ticker_instance.history.return_value = pd.DataFrame()
        mock_ticker.return_value = ticker_instance
        yield mock_ticker


@pytest.fixture
def mock_yfinance_ticker_error():
    """Mock yfinance.Ticker that raises an exception."""
    with patch("yfinance.Ticker") as mock_ticker:
        mock_ticker.side_effect = Exception("yfinance API error")
        yield mock_ticker


@pytest.fixture
def mock_httpx():
    """
    Mock httpx.AsyncClient for external API calls.

    The mock client.get/post methods are AsyncMock (awaitable),
    but the returned response objects use MagicMock for sync
    methods like .json() and .raise_for_status().
    """
    with patch("httpx.AsyncClient") as mock_client_class:
        client_instance = AsyncMock()
        # __aenter__ is called as a method (with self), so use AsyncMock
        # __aexit__ must return False so exceptions propagate (not suppressed)
        mock_client_class.return_value.__aenter__ = AsyncMock(return_value=client_instance)
        mock_client_class.return_value.__aexit__ = AsyncMock(return_value=False)
        yield client_instance


@pytest.fixture
def mock_response():
    """Create a mock httpx response with sync json/raise_for_status.

    Returns a factory function so each test can configure its own.
    """
    def _make_response(json_data, status_code=200):
        response = MagicMock()
        response.json.return_value = json_data
        response.raise_for_status.return_value = None
        response.status_code = status_code
        response.text = str(json_data) if not isinstance(json_data, str) else json_data
        return response
    return _make_response


@pytest.fixture
def mock_stock_price_db():
    """Mock database cached quote for stock_service._get_cached_quote."""
    with patch("app.database.async_session") as mock_session_maker:
        mock_session = AsyncMock()
        mock_session_maker.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_maker.return_value.__aexit__ = AsyncMock()

        # Mock a cached StockPrice row
        from app.models import StockPrice
        cached = StockPrice(
            symbol="NVDA",
            price=130.0,
            open=129.0,
            high=131.0,
            low=128.5,
            volume=45000000,
            change_pct=1.5,
            recorded_at=datetime.utcnow(),
        )

        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = cached
        mock_session.execute.return_value = mock_result

        yield mock_session
