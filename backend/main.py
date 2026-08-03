import logging
import os
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.core.config import settings

# Configure logging before app modules load so their startup logs are visible
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

from app.core.database import Base, engine, get_db
from app.models import db_models
from app.api import health, ingest, query, knowledge
from ai.utils.vector_store import vector_store

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables ready")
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
    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal Server Error",
            "detail": str(exc),
            "traceback": "".join(traceback.format_tb(exc.__traceback__))
        }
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

# TEMPORARY DEBUG ENDPOINT - DELETE AFTER USE
@app.get("/debug/reset-db")
async def reset_db(db: Session = Depends(get_db)):
    try:
        db.query(db_models.Knowledge).delete()
        db.query(db_models.ChatHistory).delete()
        db.commit()

        try:
            for collection in [vector_store.collection_name, vector_store.audio_collection_name]:
                try:
                    vector_store.client.delete_collection(collection)
                except Exception:
                    pass
            vector_store.refresh_collections()
        except Exception as ve:
            logger.warning(f"Chroma clear warning: {ve}")

        return {"status": "success", "message": "Database and Vector Store have been purged."}
    except Exception as e:
        db.rollback()
        return {"status": "error", "detail": str(e)}

@app.get("/")
async def root():
    return {"message": "Welcome to ForgeMemory API", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
