import asyncio
import os

# Set environment variables for testing before importing application modules
os.environ["APP_ENV"] = "test"
os.environ["RATE_LIMIT_MAX_REQUESTS"] = "99999"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.database import Base, get_db
from app.main import app

# Create in-memory SQLite database for testing
test_engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


async def setup_db():
    """Create all tables in the test database."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def override_get_db():
    """Dependency override that yields a fresh test database session."""
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Apply dependency override
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def run_db_setup():
    """Initialize database tables for the test session."""
    asyncio.run(setup_db())


@pytest.fixture
def client():
    """Test client yielding with auto-rollback transactions per test for isolation."""

    # Since we are using an in-memory DB, setup_db creates tables.
    # To isolate tests, we can truncate/clear tables before each test.
    async def clear_tables():
        async with test_engine.begin() as conn:
            # Recreate tables to clean them instantly
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)

    asyncio.run(clear_tables())

    with TestClient(app) as c:
        yield c
