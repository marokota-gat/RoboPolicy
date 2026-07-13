"""
Tests for JWT auth: login, token validation, role-based access.
Uses FastAPI TestClient with in-memory SQLite for isolation.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.main import app
from app.core.security import hash_password
from app.models.user import Utente, RuoloUtente

# In-memory SQLite for tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="function")
async def db_session():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        # Import all models to ensure they are registered with Base
        from app.models import (  # noqa: F401
            Robot, Sessione, Polizza, Pagamento, Token, Manutenzione,
            Utente, AnomalyLog, EntryLog, NotificaPreferenza, PolizzaHistory, ScontoHistory,
            Struttura,
        )
        await conn.run_sync(Base.metadata.create_all)

    AsyncTestSession = async_sessionmaker(engine, expire_on_commit=False)

    async with AsyncTestSession() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def operatore(db_session: AsyncSession) -> Utente:
    utente = Utente(
        email="op@test.com",
        hashed_password=hash_password("password123"),
        nome="Mario",
        cognome="Rossi",
        ruolo=RuoloUtente.OPERATORE,
    )
    db_session.add(utente)
    await db_session.commit()
    await db_session.refresh(utente)
    return utente


@pytest_asyncio.fixture
async def paziente(db_session: AsyncSession) -> Utente:
    utente = Utente(
        email="paz@test.com",
        hashed_password=hash_password("paziente123"),
        nome="Lucia",
        cognome="Verdi",
        ruolo=RuoloUtente.PAZIENTE,
    )
    db_session.add(utente)
    await db_session.commit()
    await db_session.refresh(utente)
    return utente


class TestAuth:
    async def test_login_operatore(self, client, operatore):
        resp = await client.post(
            "/api/v1/auth/token",
            data={"username": "op@test.com", "password": "password123"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["role"] == "operatore"

    async def test_login_wrong_password(self, client, operatore):
        resp = await client.post(
            "/api/v1/auth/token",
            data={"username": "op@test.com", "password": "wrong"},
        )
        assert resp.status_code == 401

    async def test_login_unknown_email(self, client):
        resp = await client.post(
            "/api/v1/auth/token",
            data={"username": "nobody@test.com", "password": "x"},
        )
        assert resp.status_code == 401

    async def test_protected_endpoint_without_token(self, client):
        resp = await client.get("/api/v1/robots")
        assert resp.status_code == 401

    async def test_protected_endpoint_with_valid_token(self, client, operatore):
        login = await client.post(
            "/api/v1/auth/token",
            data={"username": "op@test.com", "password": "password123"},
        )
        token = login.json()["access_token"]
        resp = await client.get("/api/v1/robots", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200

    async def test_paziente_cannot_access_operatore_endpoint(self, client, paziente):
        login = await client.post(
            "/api/v1/auth/token",
            data={"username": "paz@test.com", "password": "paziente123"},
        )
        token = login.json()["access_token"]
        resp = await client.get("/api/v1/robots", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 403

    async def test_register_new_user(self, client):
        resp = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "nuovo@test.com",
                "password": "secure123",
                "nome": "Paolo",
                "cognome": "Bianchi",
                "ruolo": "paziente",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "nuovo@test.com"
        assert data["ruolo"] == "paziente"

    async def test_register_duplicate_email(self, client, operatore):
        resp = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "op@test.com",
                "password": "another",
                "nome": "Altro",
                "cognome": "Utente",
                "ruolo": "operatore",
            },
        )
        assert resp.status_code == 409
