from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.integrations.redis_streams import init_streams

from app.api.v1.auth import router as auth_router
from app.api.v1.robots import router as robots_router
from app.api.v1.sessioni import router as sessioni_router
from app.api.v1.polizze import router as polizze_router
from app.api.v1.sconti import router as sconti_router
from app.api.v1.pagamenti import router as pagamenti_router
from app.api.v1.pazienti import router as pazienti_router
from app.api.v1.token_mobile import router as token_mobile_router
from app.api.v1.manutenzioni import router as manutenzioni_router
from app.api.v1.integrations import router as integrations_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_streams()
    yield


app = FastAPI(
    title="RoboPolicy API",
    version="0.1.0",
    description="Gestione noleggio robot assistivi Unitree Go2",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_PREFIX = "/api/v1"
app.include_router(auth_router, prefix=_PREFIX)
app.include_router(robots_router, prefix=_PREFIX)
app.include_router(sessioni_router, prefix=_PREFIX)
app.include_router(polizze_router, prefix=_PREFIX)
app.include_router(sconti_router, prefix=_PREFIX)
app.include_router(pagamenti_router, prefix=_PREFIX)
app.include_router(pazienti_router, prefix=_PREFIX)
app.include_router(token_mobile_router, prefix=_PREFIX)
app.include_router(manutenzioni_router, prefix=_PREFIX)
app.include_router(integrations_router, prefix=_PREFIX)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
