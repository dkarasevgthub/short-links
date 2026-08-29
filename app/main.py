from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401
from app.api.routes import analytics, auth, links, redirect
from app.db.base import Base
from app.db.session import engine
from app.services.kafka_producer import start_producer, stop_producer


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    await start_producer()
    yield
    await stop_producer()


app = FastAPI(title="URL Shortener", lifespan=lifespan)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(links.router)
app.include_router(analytics.router)
app.include_router(redirect.router)
