import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, companies, third_parties, documents, export
from app.config import get_settings
from app.database import engine
from app.models import *  # noqa: F401, F403 — importar modelos para que Alembic los detecte

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("DocuContable iniciando...")
    yield
    await engine.dispose()
    logger.info("DocuContable detenido.")


app = FastAPI(
    title="DocuContable API",
    description="Digitalización inteligente de facturas para contadores colombianos",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(auth.router)
app.include_router(companies.router)
app.include_router(third_parties.router)
app.include_router(documents.router)
app.include_router(export.router)


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok"}


@app.get("/", tags=["health"])
async def root():
    return {"message": "DocuContable API v1.0.0 — /docs para ver la documentación"}
