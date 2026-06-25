import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import CORS_ORIGINS
from database.seed import seed_if_empty
from database.session import AsyncSessionLocal, init_db
from routers import analytics, analyze, ask, health, reviews

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database...")
    await init_db()
    async with AsyncSessionLocal() as session:
        await seed_if_empty(session)
    logger.info("Database ready. NLP models load on first request.")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="Multilingual Feedback Analyzer",
    description="Local NLP-powered customer feedback analysis API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(analyze.router)
app.include_router(reviews.router)
app.include_router(analytics.router)
app.include_router(ask.router)
