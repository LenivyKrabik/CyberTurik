import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

from os import getenv
from dotenv import load_dotenv

from main import app
from dbService import getdb
from models import Base
from test.mock_data import mock_data_sql

@pytest_asyncio.fixture
async def db_session():
    load_dotenv()
    DATABASE_URL = getenv("TEST_DATABASE_URL")

    engine = create_async_engine(DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        # Make db schema
        await conn.run_sync(Base.metadata.create_all)
        # Make some mock data
        for x in mock_data_sql.split(";"):
            request = x.strip()
            if request:
                request = text(request)
                await conn.execute(request) 
        await conn.commit()
    SessionLocal = sessionmaker(
        bind = engine,
        class_ = AsyncSession,
        expire_on_commit=False
    )
    async with SessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()

@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    async def override_getdb():
        yield db_session

    app.dependency_overrides[getdb] = override_getdb

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://localhost:8080",
    ) as client:
        yield client

    # Clean up overrides after the test
    app.dependency_overrides.clear()
