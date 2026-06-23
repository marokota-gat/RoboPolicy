from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.integrations.redis_streams import init_streams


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


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
