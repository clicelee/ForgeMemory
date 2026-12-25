import logging
import os
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings

# Configure logging before app modules load so their startup logs are visible
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

from app.core.database import Base, engine
from app.models import db_models
from app.api import health, ingest, query, knowledge
from app.services.sample_data import fill_empty_library

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables ready")
        if settings.LIGHT_SERVER:
            # In the background, so that the server can answer while recordings are analyzed.
            threading.Thread(target=fill_empty_library, daemon=True).start()
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Ensure static/audio exists and mount it
os.makedirs("static/audio", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled request error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please retry."}
    )

if settings.CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(health.router, prefix=settings.API_V1_STR, tags=["health"])
app.include_router(ingest.router, prefix=settings.API_V1_STR, tags=["ingest"])
app.include_router(query.router, prefix=settings.API_V1_STR, tags=["query"])
app.include_router(knowledge.router, prefix=settings.API_V1_STR, tags=["knowledge"])

@app.get("/")
async def root():
    return {"message": "Welcome to ForgeMemory API", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
