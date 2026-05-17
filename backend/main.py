from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.api import health, ingest, query, knowledge
import traceback
import os

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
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

@app.on_event("startup")
async def startup_event():
    from app.core.database import SessionLocal, engine, Base
    
    # 1. Create database tables
    try:
        print("🛠 Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables ready!")
    except Exception as db_e:
        print(f"❌ Database connection failed: {db_e}")

# Set up CORS
if settings.CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include routers
app.include_router(health.router, prefix=settings.API_V1_STR, tags=["health"])
app.include_router(ingest.router, prefix=settings.API_V1_STR, tags=["ingest"])
app.include_router(query.router, prefix=settings.API_V1_STR, tags=["query"])
app.include_router(knowledge.router, prefix=settings.API_V1_STR, tags=["knowledge"])

# TEMPORARY DEBUG ENDPOINT - DELETE AFTER USE
@app.get("/debug/reset-db")
async def reset_db():
    from app.core.database import SessionLocal, engine
    from app.models import db_models
    from ai.utils.vector_store import vector_store
    
    db = SessionLocal()
    try:
        # 1. Clear PostgreSQL
        db.query(db_models.Knowledge).delete()
        db.query(db_models.ChatHistory).delete() # Corrected from QAHistory
        db.commit()
        
        # 2. Clear ChromaDB
        try:
            # Check if collections exist before deleting, or just try/except
            for collection in [vector_store.collection_name, vector_store.audio_collection_name]:
                try:
                    vector_store.client.delete_collection(collection)
                except:
                    pass
            # Re-create collections
            vector_store.client.get_or_create_collection(name=vector_store.collection_name, metadata={"hnsw:space": "cosine"})
            vector_store.client.get_or_create_collection(name=vector_store.audio_collection_name, metadata={"hnsw:space": "cosine"})
        except Exception as ve:
            print(f"Chroma clear warning: {ve}")
            
        return {"status": "success", "message": "Database and Vector Store have been purged."}
    except Exception as e:
        db.rollback()
        return {"status": "error", "detail": str(e)}
    finally:
        db.close()

@app.get("/")
async def root():
    return {"message": "Welcome to ForgeMemory API", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
